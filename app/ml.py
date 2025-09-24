import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN
from pandas import DataFrame


def quality_filter(
    df: DataFrame, ruwe_max: float = 1.4, parallax_over_error_min: int = 10
) -> DataFrame:
    # astroquery returns masked arrays sometimes; coerce
    df = df.copy()
    if "parallax_error" in df and "parallax" in df:
        df["parallax_over_error"] = df["parallax"] / df["parallax_error"].replace(
            0, np.nan
        )
    mask = (df.get("ruwe", 1.0) <= ruwe_max) & (
        df.get("parallax_over_error", np.inf) >= parallax_over_error_min
    )
    return df[mask].dropna(subset=["parallax"])


def cluster_dbscan(df: DataFrame, eps: float = 1.2, min_samples: int = 20) -> DataFrame:
    cols = [c for c in ["pmra", "pmdec", "parallax"] if c in df.columns]
    X = df[cols].to_numpy()
    cl = DBSCAN(eps=eps, min_samples=min_samples).fit(X)
    out = df.copy()
    out["cluster"] = cl.labels_
    return out
