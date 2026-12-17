import json, glob, collections
from fhir_components import iter_observations, has_value

kinds = collections.Counter()
rows = collections.Counter()
vals = collections.Counter()
total = 0

for path in glob.glob("data/bronze/fhir/*.json"):
    with open(path, encoding="utf-8") as fh:
        b = json.load(fh)
    for r in iter_observations(b):
        total += 1
        code = ((r.get("code") or {}).get("coding") or [{}])[0].get("code", "?")
        if r.get("_from_component"):
            rows[code] += 1
            if has_value(r):
                vals[code] += 1
        elif r.get("_is_panel"):
            kinds["panel_container"] += 1
        elif has_value(r):
            kinds["measured"] += 1
        else:
            kinds["no_value"] += 1

print("total rows (parents + children):", total)
print("parent classification:", dict(kinds))
print("children:", sum(rows.values()), " with a value:", sum(vals.values()))
print("\ntop recovered codes:")
for code, n in rows.most_common(15):
    print(f"{n:8d}  values={vals[code]:8d}  {code}")