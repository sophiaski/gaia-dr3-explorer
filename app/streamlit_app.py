import os
import io
import pandas as pd
import streamlit as st
from astroquery.gaia import Gaia
from app import queries
from app.plots import hr_diagram, sky_scatter, pm_quiver
from app.ml import quality_filter, cluster_dbscan

DATA_DIR = os.getenv("DATA_DIR", "/data")

st.set_page_config(page_title="Gaia DR3 Explorer", layout="wide")
st.title("🌌 Gaia DR3 Explorer")

with st.sidebar:
    st.header("Query")
    preset = st.selectbox(
        "Preset ADQL",
        ["Nearby Solar Neighborhood", "HR Field", "High Proper Motion", "Custom ADQL"],
    )
    adql = ""
    if preset == "Nearby Solar Neighborhood":
        adql = queries.NEARBY_SOLAR_NEIGHBORHOOD
    elif preset == "HR Field":
        adql = queries.HR_FIELD
    elif preset == "High Proper Motion":
        adql = queries.HIGH_PROPER_MOTION
    else:
        adql = st.text_area(
            "Write ADQL",
            height=200,
            placeholder="SELECT TOP 100 ... FROM gaiadr3.gaia_source WHERE ...",
        )

    row_limit = st.number_input(
        "Row limit (TOP)", min_value=1000, max_value=200000, value=50000, step=1000
    )
    adql = adql.replace("TOP 50000", f"TOP {row_limit}")

    run = st.button("Run query")


@st.cache_data(show_spinner=True)
def run_adql(query: str) -> pd.DataFrame:
    # ESA Gaia TAP mirror (astroquery handles URL)
    job = Gaia.launch_job_async(query)
    return job.get_results().to_pandas()


df = None
if run:
    try:
        df = run_adql(adql)
        st.success(f"Fetched {len(df):,} rows")
        # Save to Parquet
        os.makedirs(DATA_DIR, exist_ok=True)
        fname = os.path.join(DATA_DIR, "gaia_result.parquet")
        df.to_parquet(fname, index=False)
        st.caption(f"Cached to {fname}")
    except Exception as e:
        st.error(str(e))

if df is None:
    # Load last cached if exists
    fp = os.path.join(DATA_DIR, "gaia_result.parquet")
    if os.path.exists(fp):
        df = pd.read_parquet(fp)
        st.info(f"Loaded cached dataset: {len(df):,} rows")

if df is not None and not df.empty:
    st.subheader("Quick filters")
    ruwe_max = st.slider("RUWE ≤", 1.0, 2.5, 1.4, 0.05)
    parallax_over_err_min = st.slider("Parallax_over_error ≥", 2, 50, 10, 1)
    dfq = quality_filter(
        df, ruwe_max=ruwe_max, parallax_over_error_min=parallax_over_err_min
    )
    st.write(f"Post-filter: {len(dfq):,} rows")

    st.subheader("Visualizations")
    tabs = st.tabs(["HR Diagram", "Sky", "Proper Motion", "Clusters"])

    with tabs[0]:
        st.plotly_chart(hr_diagram(dfq), use_container_width=True)

    with tabs[1]:
        st.plotly_chart(sky_scatter(dfq), use_container_width=True)

    with tabs[2]:
        st.plotly_chart(pm_quiver(dfq), use_container_width=True)

    with tabs[3]:
        eps = st.slider("DBSCAN eps", 0.2, 5.0, 1.2, 0.1)
        min_samples = st.slider("min_samples", 5, 200, 20, 5)
        dfc = cluster_dbscan(dfq, eps=eps, min_samples=min_samples)
        st.dataframe(
            dfc["cluster"].value_counts().rename_axis("cluster").to_frame("count")
        )
