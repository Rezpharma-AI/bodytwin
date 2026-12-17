import json, glob, os
import pandas as pd
from fhir_components import iter_observations, VALUE_KEYS

os.makedirs("reports", exist_ok=True)
rows, missing_parent = [], 0

for path in glob.glob("data/bronze/fhir/*.json"):
    with open(path, encoding="utf-8") as fh:
        b = json.load(fh)
    for r in iter_observations(b):
        if not r.get("_from_component"):
            continue
        if not r.get("_parent_id"):
            missing_parent += 1
        c = ((r.get("code") or {}).get("coding") or [{}])[0]
        vt = next((k for k in VALUE_KEYS if k in r), None)
        v = r.get(vt) if vt else None
        if vt == "valueQuantity":
            ex = f'{v.get("value")} {v.get("unit", "")}'
        elif vt == "valueCodeableConcept":
            ex = v.get("text") or ((v.get("coding") or [{}])[0].get("display", ""))
        else:
            ex = str(v)
        rows.append({"code": c.get("code"), "system": c.get("system"),
                     "display": (r.get("code") or {}).get("text") or c.get("display"),
                     "value_type": vt, "example": str(ex)[:60]})

df = pd.DataFrame(rows)
print("children:", len(df), "| missing _parent_id:", missing_parent)
print("\nvalue types:\n", df.value_type.value_counts(dropna=False).to_string())
print("\ncode systems:\n", df.system.value_counts(dropna=False).to_string())

inv = (df.groupby(["code", "value_type"], dropna=False)
         .agg(n=("code", "size"), display=("display", "first"),
              system=("system", "first"), example=("example", "first"))
         .reset_index().sort_values("n", ascending=False))
inv.to_csv("reports/child_inventory.csv", index=False)
print("\ntop 15:\n", inv.head(15)[["code","value_type","n","display","example"]].to_string(index=False))