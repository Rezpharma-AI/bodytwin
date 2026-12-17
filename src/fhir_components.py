"""Expand FHIR Observation.component[] into child Observations.

A panel (e.g. LOINC 85354-9) has no top-level value; its measurements live in
component[]. Flagging the parent as 'missing' is a parser artefact.
Children inherit effective time / subject / encounter from the parent and carry
_parent_id + _component_index so every value traces to its source record.
"""

VALUE_KEYS = (
    "valueQuantity", "valueCodeableConcept", "valueString", "valueBoolean",
    "valueInteger", "valueRange", "valueRatio", "valueSampledData",
    "valueTime", "valueDateTime", "valuePeriod",
)

INHERIT = ("status", "subject", "encounter", "effectiveDateTime",
           "effectivePeriod", "issued", "category")


def has_value(res):
    return any(k in res for k in VALUE_KEYS)


def iter_observations(bundle):
    """Yield Observation dicts: parents first, then synthetic children."""
    for entry in bundle.get("entry", []):
        res = entry.get("resource") or {}
        if res.get("resourceType") != "Observation":
            continue

        comps = res.get("component") or []
        parent = {k: v for k, v in res.items() if k != "component"}
        parent["_n_components"] = len(comps)
        parent["_is_panel"] = bool(comps) and not has_value(res)
        yield parent

        for i, comp in enumerate(comps):
            child = {"resourceType": "Observation",
                     "id": f'{res.get("id")}#c{i}',
                     "code": comp.get("code"),
                     "_parent_id": res.get("id"),
                     "_component_index": i,
                     "_from_component": True}
            for k in INHERIT:
                if k in res:
                    child[k] = res[k]
            for k in VALUE_KEYS:
                if k in comp:
                    child[k] = comp[k]
            for k in ("dataAbsentReason", "interpretation", "referenceRange"):
                if k in comp:
                    child[k] = comp[k]
            yield child