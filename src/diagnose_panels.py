import json, glob, os
import pandas as pd

os.makedirs("reports", exist_ok=True)
rows = []
for path in glob.glob("data/bronze/fhir/*.json"):
    with open(path, encoding="utf-8") as fh:
        b = json.load(fh)
    for e in b.get("entry", []):
        r = e.get("resource", {})
        if r.get("resourceType") != "Observation":
            continue
        if any(k.startswith("value") for k in r):
            continue                      # has a value, not our problem
        coding = (r.get("code", {}).get("coding") or [{}])[0]
        rows.append({
            "code": coding.get("code", "?"),
            "display": r.get("code", {}).get("text", ""),
            "n_component": len(r.get("component", [])),
            "n_hasMember": len(r.get("hasMember", [])),
        })

df = pd.DataFrame(rows)
print("no-value observations:", len(df))
g = (df.groupby(["code", "display"])
       .agg(n=("code", "size"),
            comp=("n_component", "max"),
            memb=("n_hasMember", "max"))
       .sort_values("n", ascending=False))
print(g.head(25).to_string())
g.to_csv("reports/no_value_panels.csv")
print("\nwith components :", int((df.n_component > 0).sum()))
print("with hasMember  :", int((df.n_hasMember > 0).sum()))
print("neither         :", int(((df.n_component == 0) & (df.n_hasMember == 0)).sum()))