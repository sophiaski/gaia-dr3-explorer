import os
import time
from typing import Dict

import pandas as pd
from astroquery.gaia import Gaia

# Import your presets
try:
    from app.queries import PRESETS
except Exception as e:  # scripts/download_subsets.py
    raise SystemExit(f"Failed to import presets: {e}")

DATA_DIR = os.environ.get("DATA_DIR", "data")
os.makedirs(DATA_DIR, exist_ok=True)


def run_adql(query: str) -> pd.DataFrame:
    """
    Run an ADQL query using the Gaia TAP service and return a pandas DataFrame.
    Uses async job; waits until finished.
    """
    # Launch async; astroquery handles TAP URL and default Gaia archive
    job = Gaia.launch_job_async(query, dump_to_file=False)
    job_phase = job.get_phase()
    if job_phase != "COMPLETED":
        raise RuntimeError(f"Gaia job failed with phase={job_phase}")
    return job.get_results().to_pandas()


def save_outputs(df: pd.DataFrame, base: str, include_sample_csv: bool = True) -> None:
    """
    Save full result to Parquet and (optionally) a small CSV sample for quick inspection.
    """
    parquet_fp = os.path.join(DATA_DIR, f"{base}.parquet")
    df.to_parquet(parquet_fp, index=False)
    print(f"✅ Saved {len(df):,} rows → {parquet_fp}")

    if include_sample_csv:
        sample_fp = os.path.join(DATA_DIR, f"{base}.sample.csv")
        df.head(1000).to_csv(sample_fp, index=False)
        print(f"📝 Saved sample (1k rows) → {sample_fp}")


def main(presets: Dict[str, str]) -> None:
    print(f"Target data directory: {os.path.abspath(DATA_DIR)}")
    for name, query in presets.items():
        print(f"\n▶ Running preset: {name}")
        try:
            df = run_adql(query)
            save_outputs(df, name)
        except Exception as e:
            print(f"❌ Failed preset '{name}': {e}")


if __name__ == "__main__":
    main(PRESETS)
