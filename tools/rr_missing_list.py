#!/usr/bin/env python3
"""Render a flat missing-feature list from rr_scripting_gap.json."""
import argparse, json
from pathlib import Path

def main():
    ap=argparse.ArgumentParser(description="Render a readable RR scripting missing list from a gap JSON report")
    ap.add_argument('--report', required=True, help='rr_scripting_gap.json')
    ap.add_argument('--out', required=True, help='output Markdown path')
    ap.add_argument('--title', default='Missing from REX branch')
    a=ap.parse_args()
    r=json.loads(Path(a.report).read_text(encoding='utf-8'))
    lines=[f'# {a.title}\n']
    if r.get('branch_commit'): lines.append(f"Source commit: `{r['branch_commit']}`  ")
    if r.get('branch'): lines.append(f"Branch path: `{r['branch']}`  ")
    lines.append('')
    lines.append('This list contains documented identifiers with no matching source registration. It is a static source comparison; a missing name may still be an alias, and a full build does not add anything below.')
    lines.append('')
    lines.append('| Surface | Documented | Found | Missing |')
    lines.append('|---|---:|---:|---:|')
    for k,label in [('command','Commands'),('condition','Conditions'),('event','Events'),('console','Console commands')]:
        c=r['categories'][k]; lines.append(f"| {label} | {c['documented']} | {c['source']} | {c['missing_count']} |")
    lines.append('')
    for k,label,desc in [('command','Commands','description'),('condition','Conditions','description'),('event','Events','event'),('console','Console commands','description')]:
        c=r['categories'][k]; lines.append(f"## {label} — {c['missing_count']} missing\n")
        for m in c['missing']:
            ident=m.get('identifier') or m.get('name') or '?'
            d=(m.get(desc) or '').strip()
            lines.append(f'- **`{ident}`**' + (f' — {d}' if d else ''))
        lines.append('')
    Path(a.out).write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(f'wrote {a.out}')

if __name__=='__main__': main()
