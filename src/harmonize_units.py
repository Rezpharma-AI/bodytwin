import pandas as pd
import numpy as np
from pathlib import Path

# 1. Define Target Units and Conversion Factors
CONVERSIONS = {
    ("8480-6", "mmHg"): ("mm[Hg]", 1.0),
    ("8462-4", "mmHg"): ("mm[Hg]", 1.0),
    ("29463-7", "g"): ("kg", 0.001),
    ("29463-7", "[lb_av]"): ("kg", 0.453592),
    ("8302-2", "m"): ("cm", 100.0),
    ("8302-2", "[in_i]"): ("cm", 2.54),
    ("2339-0", "mmol/L"): ("mg/dL", 18.018),
    ("2345-7", "mmol/L"): ("mg/dL", 18.018),
}

TARGET_UNITS = {
    "8480-6": "mm[Hg]", "8462-4": "mm[Hg]", "39156-5": "kg/m2",
    "29463-7": "kg", "8302-2": "cm", "33914-3": "mL/min/{1.73_m2}",
    "2339-0": "mg/dL", "2345-7": "mg/dL"
}

REJECT_RULES = {
    ("33914-3", "mL/min"): "unindexed_egfr_rejected"
}

def harmonize_units(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = df.copy()
    df["qc_flags"] = df["qc_flags"].fillna("")
    
    # Step A: Handle Rejections
    for (loinc, unit), flag in REJECT_RULES.items():
        mask = (df["loinc_code"] == loinc) & (df["unit_ucum"] == unit)
        df.loc[mask, "value_num"] = np.nan
        df.loc[mask, "qc_flags"] = df.loc[mask, "qc_flags"].apply(
            lambda x: f"{x};{flag}" if x else flag
        )
        
    # Step B: Apply Conversions
    df["_loinc_unit"] = list(zip(df["loinc_code"], df["unit_ucum"].fillna("MISSING")))
    
    factors = {k: v[1] for k, v in CONVERSIONS.items()}
    targets = {k: v[0] for k, v in CONVERSIONS.items()}
    
    df["_factor"] = df["_loinc_unit"].map(factors)
    df["_target"] = df["_loinc_unit"].map(targets)
    
    mask_convert = df["_factor"].notna()
    df.loc[mask_convert, "value_num"] = df.loc[mask_convert, "value_num"] * df.loc[mask_convert, "_factor"]
    df.loc[mask_convert, "unit_ucum"] = df.loc[mask_convert, "_target"]
    
    # Step C: Flag Unknown/Missing Units
    for loinc, target in TARGET_UNITS.items():
        mask_review = (df["loinc_code"] == loinc) & (df["unit_ucum"] != target) & df["unit_ucum"].notna()
        df.loc[mask_review, "qc_flags"] = df.loc[mask_review, "qc_flags"].apply(
            lambda x: f"{x};unharmonized_unit" if x else "unharmonized_unit"
        )
        
        mask_missing = (df["loinc_code"] == loinc) & df["unit_ucum"].isna() & df["value_num"].notna()
        df.loc[mask_missing, "qc_flags"] = df.loc[mask_missing, "qc_flags"].apply(
            lambda x: f"{x};missing_ucum_unit" if x else "missing_ucum_unit"
        )

    # Clean up temp columns (Fixed Pandas 4 Warning)
    df = df.drop(columns=["_loinc_unit", "_factor", "_target"], errors="ignore")
    
    review_mask = df["qc_flags"].str.contains("unharmonized_unit|missing_ucum_unit|unindexed_egfr_rejected", na=False)
    review_df = df[review_mask]
    
    return df, review_df

def main():
    input_path = Path("data/silver/observations.parquet")
    output_path = Path("data/silver/observations_harmonized.parquet")
    review_path = Path("reports/unit_review_queue.csv")
    
    print(f"Reading {input_path}...")
    df = pd.read_parquet(input_path)
    
    print("Applying unit harmonization rules...")
    df_harmonized, review_df = harmonize_units(df)
    
    n_rejected = df_harmonized["qc_flags"].str.contains("unindexed_egfr_rejected", na=False).sum()
    n_review = len(review_df)
    
    print(f"Rows rejected (e.g., unindexed eGFR): {n_rejected}")
    print(f"Rows flagged for review (unknown/missing units): {n_review}")
    
    df_harmonized.to_parquet(output_path, index=False)
    print(f"Written: {output_path}")
    
    if not review_df.empty:
        review_df.to_csv(review_path, index=False)
        print(f"Written: {review_path} (Clinician/Data Manager review required)")
    else:
        print("No units sent to review queue.")

if __name__ == "__main__":
    main()