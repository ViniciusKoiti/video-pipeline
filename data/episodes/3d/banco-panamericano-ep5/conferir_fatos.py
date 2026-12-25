import json
import re
import sys
from pathlib import Path

ep = Path(sys.argv[1])
fix = len(sys.argv) > 2 and sys.argv[2] == "fix"
par = {}
for f in sorted((ep / "fontes").glob("source-*.md")):
    for m in re.finditer(r"^\[(source-\d+#E\d+)\] (.*)$", f.read_text(encoding="utf-8"), flags=re.M):
        par[m.group(1)] = re.sub(r"\s+", " ", m.group(2))


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


data = json.loads((ep / "facts.json").read_text(encoding="utf-8"))
bad = 0
changed = False
for fa in data["facts"]:
    for ev in fa["evidence"]:
        parts = [p.strip() for p in re.split(r"\.\.\.|…", ev["quote"]) if p.strip()]
        ok = all(norm(p) in par.get(ev["excerpt_id"], "") for p in parts)
        if ok:
            continue
        # procura em outros parágrafos
        cand = [k for k, v in par.items() if all(norm(p) in v for p in parts)]
        print(f"{fa['id']} {ev['excerpt_id']} NÃO CONFERE -> candidatos: {cand}")
        if cand and fix and len(cand) == 1:
            ev["excerpt_id"] = cand[0]
            changed = True
        elif not cand:
            bad += 1
if changed:
    (ep / "facts.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("sem candidato:", bad)
