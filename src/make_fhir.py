"""Generate synthetic FHIR R4 Observation bundles for pipeline testing."""
import json, random, uuid
from datetime import datetime, timedelta
from pathlib import Path

OUT = Path.home() / "body-twin" / "data" / "bronze" / "fhir"
OUT.mkdir(parents=True, exist_ok=True)

# (LOINC code, display, UCUM unit, low, high)
ANALYTES = [
    ("8867-4", "Heart rate", "/min", 55, 110),
    ("8480-6", "Systolic blood pressure", "mm[Hg]", 100, 160),
    ("2339-0", "Glucose [Mass/volume] in Blood", "mg/dL", 70, 180),
    ("2160-0", "Creatinine [Mass/volume] in Serum", "mg/dL", 0.6, 1.8),
    ("2708-6", "Oxygen saturation in Arterial blood", "%", 90, 100),
]

random.seed(42)
for p in range(100):
    pid = f"patient-{p:03d}"
    start = datetime(2026, 1, 1)
    entries = []
    for day in range(30):
        for loinc, disp, unit, lo, hi in ANALYTES:
            t = start + timedelta(days=day, hours=random.randint(0, 23))
            entries.append({"resource": {
                "resourceType": "Observation",
                "id": str(uuid.uuid4()),
                "status": "final",
                "code": {"coding": [{"system": "http://loinc.org",
                                     "code": loinc, "display": disp}]},
                "subject": {"reference": f"Patient/{pid}"},
                "effectiveDateTime": t.isoformat() + "Z",
                "valueQuantity": {"value": round(random.uniform(lo, hi), 1),
                                  "unit": unit, "system": "http://unitsofmeasure.org",
                                  "code": unit},
            }})
    bundle = {"resourceType": "Bundle", "type": "collection", "entry": entries}
    (OUT / f"{pid}.json").write_text(json.dumps(bundle), encoding="utf-8")

print(f"Wrote 100 bundles to {OUT}")