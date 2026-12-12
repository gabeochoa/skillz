#!/usr/bin/env python3
"""Fail if manifest.json, MANIFEST.md, README.md or the skills tree disagree.
One owner: manifest.json skills[] + files on disk. Hand-updating counts in
three places drifted repeatedly (see CORRECT.md). Run: python3 bin/check_manifest_sync.py"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
def main(root=ROOT):
    root=pathlib.Path(root); m=json.loads((root/"manifest.json").read_text()); skills=m["skills"]; errs=[]
    if m["counts"]["tracked_skills"]!=len(skills): errs.append(f"counts.tracked_skills={m['counts']['tracked_skills']} != {len(skills)} skills -- fix: recount from skills[]")
    from collections import Counter
    for g,n in Counter(s["group"] for s in skills).items():
        if m["counts"]["by_group"].get(g)!=n: errs.append(f"by_group[{g}]={m['counts']['by_group'].get(g)} != {n} -- fix: recount from skills[]")
    slugs=[s["slug"] for s in skills]
    if len(slugs)!=len(set(slugs)): errs.append("duplicate slug in manifest.json")
    for s in skills:
        d=root/s["source_path"]
        if not (d/"SKILL.md").is_file(): errs.append(f"{s['slug']}: {s['source_path']}/SKILL.md missing -- fix: add skill or fix source_path")
    man=(root/"MANIFEST.md").read_text()
    mt=re.search(r"\|\s*\*\*total\*\*\s*\|\s*\*\*(\d+)\*\*", man)
    if not mt or int(mt.group(1))!=len(skills): errs.append(f"MANIFEST.md total={mt.group(1) if mt else '?'} != {len(skills)} -- fix: update MANIFEST.md total from manifest.json")
    readme=(root/"README.md").read_text()
    rt=re.search(r"contains (\d+) skills", readme)
    if not rt or int(rt.group(1))!=len(skills): errs.append(f"README.md count={rt.group(1) if rt else '?'} != {len(skills)} -- fix: update README collection count from manifest.json")
    for s in skills:
        if s["slug"] not in man: errs.append(f"{s['slug']}: missing from MANIFEST.md -- fix: add its row")
    print("\n".join(errs) if errs else f"manifest sync ok: {len(skills)} skills agree in manifest.json/MANIFEST.md/README/tree")
    return 1 if errs else 0
if __name__=="__main__": sys.exit(main(sys.argv[1] if len(sys.argv)>1 else ROOT))
