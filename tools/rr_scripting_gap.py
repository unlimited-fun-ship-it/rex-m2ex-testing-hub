#!/usr/bin/env python3
"""Compare a REX branch against Feral's RR scripting documentation.

Usage:
  python3 rr_scripting_gap.py --branch <checkout> --docs <documentation/feature_guides/scripts> \
      --out <report-dir> [--engine rtw|m2|both] [--json]

The docs are the source of truth. Source extraction is intentionally conservative:
DEFINE_*_DOCUMENTATION_DEMON Identifier strings are the primary evidence, with
s_token() and the dev-console constructor as fallbacks. Every missing row links
back to the documentation line so it can be reviewed manually.
"""
from __future__ import annotations
import argparse, json, re, subprocess, sys
from collections import Counter, defaultdict
from pathlib import Path

DOC_FILES = {
    'command': 'docudemon_commands.txt',
    'condition': 'docudemon_conditions.txt',
    'event': 'docudemon_events.txt',
}
MD_FILES = {
    'command': 'Scripts_commands.md',
    'condition': 'Scripts_conditions.md',
    'event': 'Scripts_events.md',
}
STUB_COMMANDS = set('''advance_completed_tasks block_unit_selection box_drag_selection clear_restrict_battle_movement clear_restrict_strat_movement clear_strat_selection_unblocker close_news_panel control_feral_anim disable_agent_hub disable_agent_hub_all disable_diplomacy_ui disable_move_retinue disable_move_retinue_all disable_pause_shortcut_in_campaign disable_popups disable_specific_shortcut e_select_unit enable_agent_hub enable_agent_hub_all enable_diplomacy_voices enable_move_retinue enable_move_retinue_all enable_unit_voices end_benchmark force_deselect_trigger force_diplomacy force_settlement_tab open_siege_scroll open_stop_tutorial_confirmation_dialog point_at_agent_hub point_at_diplomacy_offer point_at_move_retinue point_at_strat_position_alt restrict_battle_movement restrict_strat_movement set_advice_page set_all_ao_visible set_ao_visible set_marriage_allowed show_annotations show_building_info start_benchmark strat_selection_unblocker toggle_minimap trigger_marriage_proposal ui_card_selection_lock ui_indicator ui_indicator_remove'''.split())

GITHUB = 'https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/'

def read_lines(p: Path):
    try: return p.read_text(encoding='utf-8', errors='replace').splitlines()
    except OSError: return []

def parse_doc_blocks(path: Path):
    lines = read_lines(path)
    blocks=[]; cur=[]; first_line=0
    for i,l in enumerate(lines,1):
        if l.startswith('---'):
            if cur:
                text='\n'.join(cur)
                if 'Identifier:' in text: blocks.append((text,first_line))
                cur=[]; first_line=0
            continue
        if not cur: first_line=i
        cur.append(l)
    if cur:
        text='\n'.join(cur)
        if 'Identifier:' in text: blocks.append((text,first_line))
    out=[]
    for text,line in blocks:
        d={}
        for l in text.splitlines():
            m=re.match(r'^(Identifier|Parameters|Description|Event|Implemented|Class|Sample use|Trigger requirements|Battle or Strat):\s*(.*)$',l.strip())
            if m: d[m.group(1).lower()]=m.group(2).strip()
        if d.get('identifier'):
            d['line']=line; d['file']=path.name
            d['url']=GITHUB+path.name+f'#L{line}'
            out.append(d)
    return out

def parse_console(path: Path):
    lines=read_lines(path); out=[]; cur=None
    for i,l in enumerate(lines,1):
        m=re.match(r'^(Command|\s*)([a-z][a-z0-9_]+)\s*$',l.strip())
        # docudemon_romeshell uses "Command: name"
        m2=re.match(r'^Command:\s*([A-Za-z0-9_]+)',l.strip())
        if m2:
            cur={'name':m2.group(1),'line':i,'url':GITHUB+path.name+f'#L{i}','description':''}; out.append(cur); continue
        # console_commands.txt uses bare command names under heading
        if l.strip() and not l.startswith((' ', '\t', '#')) and re.fullmatch(r'[a-z][a-z0-9_]+',l.strip()) and '##' not in l:
            out.append({'name':l.strip(),'line':i,'url':GITHUB+path.name+f'#L{i}','description':''})
    # de-dupe by name, retain first
    seen=set(); res=[]
    for x in out:
        k=x['name'].lower()
        if k not in seen: seen.add(k); res.append(x)
    return res

def parse_md_sections(path: Path, category: str):
    """Return identifier -> {section,new,modified,removed,line,url}."""
    lines=read_lines(path); section=''; res={}
    in_fence=False; block=[]; block_line=0
    for i,l in enumerate(lines,1):
        if l.startswith('## '): section=l[3:].strip()
        if l.strip().startswith('```'):
            if not in_fence: in_fence=True; block=[]; block_line=i
            else:
                in_fence=False
                text='\n'.join(block)
                m=re.search(r'(?m)^Identifier:\s*(\S+)',text)
                if m:
                    ident=m.group(1).strip()
                    s=section.lower()
                    res[ident.lower()]={'section':section,'new':s.startswith('new'),
                        'modified':s.startswith('modified'),'removed':s.startswith('removed'),
                        'line':block_line,'url':GITHUB+path.name+f'#L{block_line}'}
                continue
        if in_fence: block.append(l)
    return res

def extract_source(branch: Path, engine: str):
    roots=[]
    if engine in ('rtw','both'): roots.append(branch/'src'/'game_rtw')
    if engine in ('m2','both'): roots.append(branch/'src'/'game')
    cats=defaultdict(dict); extra=defaultdict(list)
    macro_re=re.compile(r'DEFINE_(COMMAND|CONDITION|EVENT)_DOCUMENTATION_DEMON\s*\([^,]*,\s*(?:/\*[^*]*\*/\s*)?"([^"]+)"',re.S)
    token_re=re.compile(r'(?:\b(?:TOKEN|EVENT_TRIGGER_TOKEN|CONDITION_TOKEN)\s+[\w:]+|\bs_token\w*)\s*\(\s*\"([^\"]+)\"')
    dev_re=re.compile(r'DEVCON_COMMAND\(\s*[^,]+,\s*"([^"]+)"',re.S)
    edb_re=re.compile(r'\{\s*"([a-z][a-z0-9_]+)"\s*,\s*CondKw::')
    for root in roots:
        if not root.exists(): continue
        for p in root.rglob('*.cpp'):
            try: text=p.read_text(encoding='utf-8',errors='replace')
            except OSError: continue
            rel=str(p.relative_to(branch)); line=1
            for m in macro_re.finditer(text):
                kind=m.group(1).lower(); name=m.group(2)
                cats[kind].setdefault(name.lower(),{'name':name,'file':rel,'line':text[:m.start()].count('\n')+1})
            for m in token_re.finditer(text):
                name=m.group(1)
                # classify fallback tokens by filename/content heuristics
                kind=None
                if 'condition' in rel.lower() or 'state_inspection' in rel.lower(): kind='condition'
                elif 'trigger' in rel.lower(): kind='event'
                else: kind='command'
                cats[kind].setdefault(name.lower(),{'name':name,'file':rel,'line':text[:m.start()].count('\n')+1})
            if p.name=='dev_console.cpp':
                for m in dev_re.finditer(text):
                    name=m.group(1)
                    cats['console'].setdefault(name.lower(),{'name':name,'file':rel,'line':text[:m.start()].count('\n')+1})
            if p.name=='building_db.cpp':
                for m in edb_re.finditer(text):
                    name=m.group(1)
                    cats['edb_condition'].setdefault(name.lower(),{'name':name,'file':rel,'line':text[:m.start()].count('\n')+1})
    cats={k:dict(sorted(v.items())) for k,v in cats.items()}
    return cats

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--branch',required=True)
    ap.add_argument('--docs',required=True)
    ap.add_argument('--out',required=True)
    ap.add_argument('--engine',choices=['rtw','m2','both'],default='rtw')
    ap.add_argument('--json',action='store_true')
    a=ap.parse_args()
    branch=Path(a.branch); docs=Path(a.docs); out=Path(a.out); out.mkdir(parents=True,exist_ok=True)
    source=extract_source(branch,a.engine)
    doc={}; newmap={}
    for kind,fn in DOC_FILES.items():
        doc[kind]={d['identifier'].lower():d for d in parse_doc_blocks(docs/fn)}
        newmap[kind]=parse_md_sections(docs/MD_FILES[kind],kind)
    console_doc={}
    for console_file in ('docudemon_romeshell.txt','console_commands.txt'):
        for x in parse_console(docs/console_file):
            console_doc.setdefault(x['name'].lower(), x)
    try:
        commit=subprocess.check_output(['git','-C',str(branch),'rev-parse','--short=12','HEAD'],text=True,stderr=subprocess.DEVNULL).strip()
    except Exception:
        commit='unknown'
    report={'branch':str(branch),'branch_commit':commit,'engine':a.engine,'docs':str(docs),'categories':{},'new_missing':{},'source_extra':{}}
    for kind in ('command','condition','event'):
        impl={x.lower() for x in source.get(kind,{})}
        documented={k:v for k,v in doc[kind].items()}
        missing=[]
        for k,v in sorted(documented.items()):
            if k in impl: continue
            new=newmap[kind].get(k,{})
            missing.append({**v,'new':new.get('new',False),'version':new.get('section',''),'md_url':new.get('url','')})
        extra=[v for k,v in sorted(source.get(kind,{}).items()) if k not in documented]
        report['categories'][kind]={'documented':len(documented),'source':len(impl),'missing_count':len(missing),'missing':missing,'source_extra_count':len(extra),'source_extra':extra[:80],'stub_count':sum(1 for x in impl if x in STUB_COMMANDS),'stubs':sorted(x for x in impl if x in STUB_COMMANDS)}
        report['new_missing'][kind]=[m for m in missing if m.get('new')]
    # console docs/source
    src_console={k.lower():v for k,v in source.get('console',{}).items()}
    cmiss=[v for k,v in sorted(console_doc.items()) if k not in src_console]
    report['categories']['console']={'documented':len(console_doc),'source':len(src_console),'missing_count':len(cmiss),'missing':cmiss}
    report['categories']['edb_condition']={'source_count':len(source.get('edb_condition',{})),'names':sorted(source.get('edb_condition',{}).values(),key=lambda x:x['name'])}
    (out/'rr_scripting_gap.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    # Markdown
    md=['# RR scripting gap report\n',f'Branch: `{branch}`  \nCommit: `{commit}`  \nEngine: {a.engine}  \nDocs: `{docs}`\n','## Summary\n','| Surface | Documented | Found in source | Missing |\n|---|---:|---:|---:|']
    for kind,label in [('command','Commands'),('condition','Conditions'),('event','Events'),('console','Console commands')]:
        c=report['categories'][kind]; md.append(f'| {label} | {c["documented"]} | {c["source"]} | {c["missing_count"]} |')
    md.append('')
    for kind,label in [('command','Commands'),('condition','Conditions'),('event','Events')]:
        c=report['categories'][kind]
        md.append(f'## {label}\n'); md.append(f'- Documented: {c["documented"]}\n- Found in source: {c["source"]}\n- Missing: {c["missing_count"]}\n- Source-only: {c["source_extra_count"]}\n')
        if c.get('stub_count'):
            md.append(f'**{c["stub_count"]} parser-compatible no-op compatibility stubs are included in source; they parse but do not implement the underlying UI behaviour yet.**\n')
        md.append('### Missing\n'); md.append('| Identifier | New | Section | Doc link |'); md.append('|---|---|---|---|')
        for m in c['missing']:
            md.append(f"| `{m['identifier']}` | {'yes' if m.get('new') else ''} | {m.get('version','')} | [doc]({m['url']}) |")
        if c['source_extra']:
            md.append('\n<details><summary>Source-only identifiers</summary>\n')
            for x in c['source_extra'][:80]: md.append(f"- `{x['name']}` — {x['file']}:{x['line']}")
            md.append('\n</details>\n')
        md.append('')
    c=report['categories']['console']
    md.append('## RomeShell / dev-console commands\n'); md.append(f'- Documented: {c["documented"]}\n- Found: {c["source"]}\n- Missing: {c["missing_count"]}\n')
    md.append('| Command | Doc link |'); md.append('|---|---|')
    for m in c['missing']: md.append(f"| `{m['name']}` | [doc]({m['url']}) |")
    md.append('')
    md.append('## EDB conditions found in source\n');
    for x in report['categories']['edb_condition']['names']: md.append(f"- `{x['name']}` — {x['file']}:{x['line']}")
    (out/'rr_scripting_gap.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
    print(f"wrote {out/'rr_scripting_gap.md'} and .json")
    for k,c in report['categories'].items():
        if k in ('command','condition','event','console'): print(f"{k}: documented={c['documented']} source={c['source']} missing={c['missing_count']}")
    return 0
if __name__=='__main__': sys.exit(main())
