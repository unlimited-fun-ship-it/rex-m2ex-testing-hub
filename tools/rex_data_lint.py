#!/usr/bin/env python3
"""rex_data_lint - reference and consistency checks for RTW/REX data files.

Usage:
  rex_data_lint.py --mod <modfolder> [--base <game/data>] [--json]

The tool is deliberately conservative: errors are structural/reference failures;
warnings are usually missing optional assets or entries that may be intentional.
"""
from __future__ import annotations
import argparse, json, os, re, sys
from collections import Counter, defaultdict
from pathlib import Path

SEVERITIES = ("error", "warning", "info")

class Lint:
    def __init__(self, mod: Path, base: Path | None):
        self.mod = mod
        self.base = base
        self.issues: list[dict] = []
        self.factions: dict[str, dict] = {}
        self.faction_order: list[str] = []
        self.regions: set[str] = set()
        self.cultures: set[str] = set()
        self.region_claims: dict[str, list[str]] = defaultdict(list)
        self.data = mod / "data"
        self.base_data = (base / "data") if base and (base / "data").is_dir() else base
    def add(self, sev: str, code: str, msg: str, path: Path | None = None, line: int | None = None):
        rec = {"severity": sev, "code": code, "message": msg}
        if path is not None:
            try: rec["file"] = str(path.relative_to(self.mod))
            except ValueError: rec["file"] = str(path)
        if line is not None: rec["line"] = line
        self.issues.append(rec)
    def err(self, code, msg, path=None, line=None): self.add("error", code, msg, path, line)
    def warn(self, code, msg, path=None, line=None): self.add("warning", code, msg, path, line)
    def read(self, rel: str, required=False) -> tuple[Path | None, list[str]]:
        for base in (self.data, self.base_data):
            if not base: continue
            p = base / rel
            if p.is_file():
                try: return p, p.read_text(encoding="utf-8", errors="replace").splitlines()
                except OSError as e:
                    self.err("io", f"cannot read {rel}: {e}", p)
                    return p, []
        if required: self.err("missing-file", f"missing data file: data/{rel}")
        return None, []
    def resolve_asset(self, rel: str) -> bool:
        rel = rel.replace("\\", "/").lstrip("/")
        candidates = [rel]
        if rel.lower().startswith("data/"): candidates.append(rel[5:])
        for base in (self.data, self.base_data):
            if not base: continue
            for c in candidates:
                if (base / c).is_file(): return True
                if (base / (c + ".dds")).is_file(): return True
        return False

def squash(line: str) -> str:
    return re.sub(r"//.*$", "", line).split(";", 1)[0].strip()

def parse_factions(l: Lint):
    p, lines = l.read("descr_sm_factions.txt", required=True)
    if not p: return
    cur = None
    for i, raw in enumerate(lines, 1):
        s = squash(raw)
        if not s: continue
        m = re.match(r"faction\s+(\S+)", s, re.I)
        if m:
            cur = m.group(1).lower(); l.faction_order.append(cur); l.factions[cur] = {}
            continue
        m = re.match(r"(\w+)\s+(.+)", s)
        if cur and m:
            l.factions[cur][m.group(1).lower()] = m.group(2).strip()
    if not l.factions: l.err("sm-factions-empty", "descr_sm_factions.txt has no faction blocks", p)
    required = ("culture", "symbol", "rebel_symbol", "loading_logo", "standard_index")
    for name in l.faction_order:
        d = l.factions[name]
        for k in required:
            if k not in d: l.err("sm-faction-field", f"faction '{name}' is missing required field '{k}'", p)
        if "culture" in d: pass
        for k in ("symbol", "rebel_symbol", "loading_logo"):
            if d.get(k) and not l.resolve_asset(d[k]): l.warn("sm-asset", f"faction '{name}': referenced {k} asset not found: {d[k]}", p)
    seen = Counter(d.get("standard_index") for d in l.factions.values() if d.get("standard_index"))
    for idx, n in seen.items():
        if n > 1: l.warn("sm-standard-index", f"standard_index {idx} is used by {n} factions", p)
def parse_cultures(l: Lint):
    p, lines = l.read("descr_cultures.txt")
    if not p: return
    cultures=set()
    for raw in lines:
        s=squash(raw)
        m=re.match(r"culture\s+(\S+)",s,re.I)
        if m: cultures.add(m.group(1).lower())
    l.cultures = cultures
    if cultures:
        for name,d in l.factions.items():
            c=d.get("culture","").lower()
            if c and c not in cultures: l.err("sm-culture", f"faction '{name}' uses unknown culture '{c}'", p)
def parse_regions(l: Lint):
    p, lines = l.read("world/maps/base/descr_regions.txt")
    if not p: return
    for i,raw in enumerate(lines,1):
        s=squash(raw)
        if not s: continue
        if re.fullmatch(r"[A-Za-z_][\w\-]*", s) and not s.lower().startswith(("resource","hidden_resource")):
            # region name is a bare identifier; skip obvious keywords
            if s.lower() not in {"resources","hidden_resources"}:
                l.regions.add(s.lower())
def parse_strat(l: Lint):
    p, lines = l.read("world/maps/campaign/imperial_campaign/descr_strat.txt")
    if not p: return
    header={}
    section=None; blocks=[]; cur=None
    for i,raw in enumerate(lines,1):
        s=squash(raw)
        if not s: continue
        if s in ("playable","unlockable","nonplayable"):
            section=s; header[section]=[]; continue
        if section and s=="end": section=None; continue
        if section and re.fullmatch(r"[a-z_][\w]*",s,re.I):
            header[section].append(s.lower()); continue
        m=re.match(r"faction\s+([a-z_][\w]*)",s,re.I)
        if m:
            cur={"name":m.group(1).lower(),"line":i,"settlements":[],"characters":0,"setup":[]}
            blocks.append(cur); continue
        if cur is not None:
            m=re.match(r"settlement\s*$",s,re.I)
            if m: cur["settlements"].append({"line":i,"region":None})
            m=re.match(r"region\s+([A-Za-z_][\w\-]*)",s,re.I)
            if m:
                reg=m.group(1).lower(); l.region_claims[reg].append(cur["name"])
                if cur["settlements"]:
                    if cur["settlements"][-1]["region"] is None: cur["settlements"][-1]["region"]=reg
                    else: cur["settlements"].append({"line":i,"region":reg})
                if l.regions and reg not in l.regions: l.err("strat-region", f"settlement region '{reg}' is not in descr_regions.txt",p,i)
            if re.match(r"character\b",s,re.I): cur["characters"]+=1
            if re.match(r"superfaction_setup\b",s,re.I): cur["setup"].append(s)
    for section in ("playable", "unlockable", "nonplayable"):
        if section not in header: l.err("strat-section", f"campaign header is missing mandatory '{section}' section (it must exist even if empty)",p)
    listed=Counter(x for xs in header.values() for x in xs)
    for f in l.faction_order:
        if listed[f]==0: l.err("strat-header", f"faction '{f}' is not listed in playable/unlockable/nonplayable",p)
        if listed[f]>1: l.err("strat-header-dup", f"faction '{f}' is listed {listed[f]} times in the campaign header",p)
    for f in listed:
        if f not in l.factions: l.err("strat-unknown-faction", f"campaign header lists unknown faction '{f}'",p)
    for b in blocks:
        if b["name"] not in l.factions: l.err("strat-unknown-faction", f"faction block '{b['name']}' is not in descr_sm_factions.txt",p,b["line"])
        if not b["settlements"]: l.warn("strat-no-settlement", f"faction '{b['name']}' has no starting settlement",p,b["line"])
        if b["characters"]==0: l.warn("strat-no-character", f"faction '{b['name']}' has no starting character",p,b["line"])
    text="\n".join(lines)
    for f in l.faction_order:
        if ("clone" in f):
            # The clone's leader must appear in a relative line (family tree), not just a character block.
            if not re.search(r"(?mi)^relative\s*\w*\s*"+re.escape(""), text): pass
    for reg, owners in l.region_claims.items():
        if len(owners)>1: l.err("strat-region-dup", f"region '{reg}' is claimed by multiple faction blocks: {', '.join(owners)}",p)
    # clone-specific implied checks
    slave_line=next((b["line"] for b in blocks if b["name"]=="slave"),None)
    for f in l.faction_order:
        if f.endswith("_clone") or "clone" in f:
            b=next((x for x in blocks if x["name"]==f),None)
            if b:
                if not b["settlements"]: l.err("clone-no-settlement", f"clone faction '{f}' has no starting settlement",p,b["line"])
                if b["characters"]==0: l.err("clone-no-leader", f"clone faction '{f}' has no starting character/leader",p,b["line"])
                has_family=any(re.search(r"^relative\s+"+re.escape(f), x, re.I) for x in ())
    relatives=[x for x in lines if re.match(r"^relative\s+",x.strip(),re.I)]
    for f in l.faction_order:
        if "clone" in f:
            b=next((x for x in blocks if x["name"]==f),None)
            leader_line=None
            if b:
                for j in range(b["line"], min(b["line"]+120,len(lines))):
                    if lines[j].strip().startswith("character") and "leader" in lines[j]:
                        leader_line=j+1; leader=lines[j].split()[1].rstrip(','); break
                if leader and not any(leader in rel for rel in relatives):
                    l.err("clone-no-family", f"clone faction '{f}' has no family-tree relative line for leader '{leader}'",p,leader_line)
    for b in blocks:
        if slave_line and b["line"]>slave_line and b["name"]!="slave":
            l.warn("strat-order", f"faction '{b['name']}' is defined after slave; move non-slave factions before slave",p,b["line"])
def parse_character(l: Lint):
    p, lines=l.read("descr_character.txt")
    if not p: return
    found=set()
    for raw in lines:
        s=squash(raw)
        m=re.match(r"faction\s+([a-z_][\w]*)",s,re.I)
        if m: found.add(m.group(1).lower())
    for f in l.faction_order:
        if f not in found: l.warn("character-faction", f"faction '{f}' has no descr_character entry",p)
def parse_simple_faction_file(l: Lint, rel: str, prefix: str):
    p, lines=l.read(rel)
    if not p: return set()
    found=set()
    for raw in lines:
        s=squash(raw)
        m=re.match(prefix+r"\s+([a-z_][\w]*)",s,re.I)
        if m: found.add(m.group(1).lower())
    for f in l.faction_order:
        if f not in found: l.warn(rel+"-faction", f"faction '{f}' has no {rel} entry",p)
    return found
def parse_names(l: Lint):
    p, lines=l.read("descr_names.txt")
    if not p: return
    found={}
    cur=None
    for i,raw in enumerate(lines,1):
        s=squash(raw)
        m=re.match(r"faction:\s*([a-z_][\w]*)",s,re.I)
        if m: cur=m.group(1).lower(); found[cur]=i
    for f in l.faction_order:
        if f not in found: l.warn("names-faction", f"faction '{f}' has no descr_names block",p)
def parse_senate(l: Lint):
    p, lines=l.read("descr_senate_ex.txt")
    if not p: return
    cur=None
    for i,raw in enumerate(lines,1):
        s=squash(raw)
        m=re.match(r"senate\s+([A-Za-z_][\w]*)",s,re.I)
        if m: cur=m.group(1); continue
        m=re.match(r"superfactions?\s+(.+)",s,re.I)
        if m and cur:
            for f in re.split(r"[\s,]+",m.group(1)):
                if f.lower() not in l.factions: l.err("senate-superfaction", f"senate '{cur}' names unknown superfaction '{f}'",p,i)
def parse_edu(l: Lint):
    p, lines=l.read("export_descr_unit.txt")
    if not p: return
    units=[]; cur=None
    for i,raw in enumerate(lines,1):
        s=squash(raw)
        m=re.match(r"type\s+(.+)$",s,re.I)
        if m: cur={"name":m.group(1).strip(),"line":i,"ownership":[]}; units.append(cur); continue
        if cur is not None:
            m=re.match(r"ownership\s+(.+)",s,re.I)
            if m: cur["ownership"].extend(x.lower() for x in re.split(r"[\s,]+",m.group(1)) if x)
    c=Counter(u["name"] for u in units)
    for n,k in c.items():
        if k>1: l.err("edu-duplicate", f"unit type '{n}' is defined {k} times",p)
    for u in units:
        for f in u["ownership"]:
            if f not in l.factions and f not in l.cultures and f not in ("all",":all:"): l.err("edu-ownership", f"unit '{u['name']}' owns invalid faction/culture '{f}'",p,u["line"])
def parse_edb(l: Lint):
    p, lines=l.read("export_descr_buildings.txt")
    if not p: return
    buildings=Counter(); cur=None
    for i,raw in enumerate(lines,1):
        s=squash(raw)
        m=re.match(r"building\s+([a-z_][\w]*)",s,re.I)
        if m: cur=m.group(1).lower(); buildings[cur]+=1
        elif s.startswith("}"):
            pass
        m=re.match(r"settlement_order_level\s+(\S+)\s+(\S+)\s+(-?\d+)",s,re.I)
        if m:
            cats={"garrison","law","fun","buildings_fun","influence","governor_influence","governor","tax_bonus","triumph","wonder","boom","entertained","entertainment","health","squalour","squalor","distance_to_capital","culture_penalty","no_governance","tax_penalty","turmoil","underpopulation","besieged","blockaded","recession","governor_religion_unrest","leader_religion_unrest","faction_leader_religion_unrest","public_order","total","order","public_order_percent"}
            if m.group(1).lower() not in cats: l.err("edb-order-category", f"unknown settlement_order_level category '{m.group(1)}'",p,i)
    for b,n in buildings.items():
        if n>1: l.warn("edb-duplicate", f"building '{b}' header appears {n} times",p)
def parse_dmb(l: Lint):
    p, lines=l.read("descr_model_battle.txt")
    if not p: return
    models=Counter(); cur=None
    for i,raw in enumerate(lines,1):
        s=squash(raw)
        m=re.match(r"type\s+(.+)$",s,re.I)
        if m: models[m.group(1).strip().lower()]+=1
        m=re.match(r"texture\s+([^,]+),?\s*(\S+)",s,re.I)
        if m and m.group(2).endswith(('.tga','.tga.dds','.dds')):
            if not l.resolve_asset(m.group(2)): l.warn("dmb-texture", f"texture file not found: {m.group(2)}",p,i)
    for n,k in models.items():
        if k>1: l.err("dmb-duplicate", f"model type '{n}' is defined {k} times",p)
def parse_dms(l: Lint):
    p, lines=l.read("descr_model_strat.txt")
    if not p: return
    models=Counter()
    for raw in lines:
        s=squash(raw)
        m=re.match(r"type\s+(.+)$",s,re.I)
        if m: models[m.group(1).strip().lower()]+=1
    for n,k in models.items():
        if k>1: l.warn("dms-duplicate", f"strat model type '{n}' is defined {k} times",p)
def parse_ex(l: Lint):
    p, lines=l.read("descr_ex.txt")
    if not p: return
    for i,raw in enumerate(lines,1):
        s=squash(raw)
        m=re.match(r"max_factions\s+(\d+)",s,re.I)
        if m and len(l.factions)>int(m.group(1)):
            l.err("ex-max-factions", f"descr_ex max_factions={m.group(1)} but {len(l.factions)} factions are defined",p,i)
def main():
    ap=argparse.ArgumentParser(description="RTW/REX data reference linter")
    ap.add_argument("--mod", required=True, help="modfolder (the directory containing data/)")
    ap.add_argument("--base", help="vanilla game or data directory, used for fallback asset resolution")
    ap.add_argument("--json", action="store_true")
    a=ap.parse_args()
    mod=Path(a.mod).resolve(); base=Path(a.base).resolve() if a.base else None
    if not (mod/"data").is_dir():
        print(f"error: {mod} does not contain data/", file=sys.stderr); return 2
    l=Lint(mod,base)
    parse_factions(l); parse_cultures(l); parse_regions(l); parse_strat(l)
    parse_character(l); parse_simple_faction_file(l,"descr_banners.txt",r"faction")
    parse_simple_faction_file(l,"descr_lbc_db.txt",r"faction"); parse_names(l); parse_senate(l)
    parse_edu(l); parse_edb(l); parse_dmb(l); parse_dms(l); parse_ex(l)
    errs=[x for x in l.issues if x["severity"]=="error"]
    warns=[x for x in l.issues if x["severity"]=="warning"]
    if a.json:
        print(json.dumps({"mod":str(mod),"errors":len(errs),"warnings":len(warns),"issues":l.issues},indent=2))
    else:
        print(f"Mod: {mod}")
        print(f"Factions: {len(l.factions)}; regions: {len(l.regions)}; issues: {len(errs)} errors, {len(warns)} warnings\n")
        for ev in ("error","warning"):
            xs=[x for x in l.issues if x["severity"]==ev]
            if not xs: continue
            print(ev.upper()+"S")
            for x in xs:
                loc=f" [{x.get('file')}:{x.get('line')}]" if x.get("file") else ""
                print(f"  {x['code']}: {x['message']}{loc}")
            print()
    return 1 if errs else 0

if __name__=="__main__":
    raise SystemExit(main())
