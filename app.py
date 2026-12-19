"""Bodytwin validation dashboard (Streamlit).

Read-only view of the validation reports and tables in reports/.
It does not run the pipeline and does not use patient data.
"""
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent
REPORTS = ROOT / "reports"

PAGES = [
    ("Phase 0: Overview", "phase0_hypertension_control.md"),
    ("Phase 2: Leakage & point-in-time checks", "phase2_checks.md"),
    ("Phase 3: Internal & temporal validation", "phase3_validation.md"),
    ("Phase 4: External validation (California)", "phase4_external.md"),
    ("Phase 4: Bootstrap confidence intervals", "phase4_ci.md"),
    ("Phase 5: BP forecasting", "phase5_forecast.md"),
    ("Diabetes: HbA1c loss-of-control validation (15k)", "t2d_validation.md"),
    ("Diabetes: feature drift", "t2d_feature_drift.md"),
    ("Data quality", "data_quality.md"),
]

TABLES = [
    ("Child inventory", "child_inventory.csv"),
    ("Panels with no values", "no_value_panels.csv"),
    ("Unit review queue", "unit_review_queue.csv"),
]

DISCLAIMER = (
    "**Synthetic data only.** All results come from Synthea-simulated FHIR records. "
    "This validates the pipeline, not clinical performance. "
    "Thresholds (ECE <= 0.05, coverage 0.85-0.95) are proposed and pending clinical sign-off."
)

st.set_page_config(page_title="Bodytwin validation", layout="wide")
st.warning(DISCLAIMER)
st.title("Bodytwin: hypertension control prediction")
st.caption("Validation reports for the Bodytwin clinical informatics pipeline.")


def read_text(name: str) -> str:
    path = REPORTS / name
    if not path.exists():
        return f"Report not found: `reports/{name}`"
    return path.read_text(encoding="utf-8-sig")


@st.cache_data
def read_table(name: str, nrows: int) -> tuple[pd.DataFrame, int]:
    path = REPORTS / name
    total = sum(1 for _ in path.open("rb")) - 1
    return pd.read_csv(path, nrows=nrows), total


tab_reports, tab_tables = st.tabs(["Reports", "Tables"])

with tab_reports:
    titles = [title for title, _ in PAGES]
    choice = st.selectbox("Report", titles)
    file_name = dict(PAGES)[choice]
    st.markdown(read_text(file_name))
    st.download_button("Download this report (.md)", read_text(file_name),
                       file_name=file_name, mime="text/markdown")

with tab_tables:
    table_choice = st.selectbox("Table", [title for title, _ in TABLES])
    file_name = dict(TABLES)[table_choice]
    path = REPORTS / file_name
    if not path.exists():
        st.error(f"Table not found: reports/{file_name}")
    else:
        preview_rows = st.slider("Rows to preview", 10, 500, 100, step=10)
        df, total = read_table(file_name, preview_rows)
        st.write(f"Showing {len(df):,} of {total:,} rows.")
        st.dataframe(df, width="stretch")
        st.download_button("Download full table (.csv)", path.read_bytes(),
                           file_name=file_name, mime="text/csv")

st.divider()
st.caption("Reproducibility: see the README in the repository. The pipeline outputs under data/ are not included.")
