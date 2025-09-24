import numpy as np
import plotly.express as px
from plotly.graph_objects import Figure
from pandas import DataFrame


def hr_diagram(df: DataFrame) -> Figure:
    # Absolute magnitude Mg ~ G + 5*log10(parallax/1000) + 5  (parallax in mas -> kpc conversion)
    # Simple approximation; for small distances parallax (mas) → distance (pc) ~ 1000/parallax
    dist_pc = 1000.0 / df["parallax"]
    Mg = df["phot_g_mean_mag"] - 5 * np.log10(dist_pc) + 5
    fig = px.scatter(
        df,
        x="bp_rp",
        y=Mg,
        opacity=0.6,
        labels={"bp_rp": "BP−RP (color)", "y": "M_G (abs mag)"},
        title="Hertzsprung–Russell Diagram (approx. extinction-free)",
    )
    fig.update_yaxes(autorange="reversed")
    return fig


def sky_scatter(df: DataFrame) -> Figure:
    # RA/Dec scatter; could convert to Galactic for Aitoff later
    fig = px.scatter(
        df,
        x="ra",
        y="dec",
        opacity=0.5,
        labels={"ra": "RA (deg)", "dec": "Dec (deg)"},
        title="Sky Distribution (ICRS)",
    )
    return fig


def pm_quiver(df: DataFrame, n: int = 3000) -> Figure:
    d = df.sample(min(len(df), n), random_state=42)
    fig = px.scatter(
        d,
        x="pmra",
        y="pmdec",
        opacity=0.6,
        labels={"pmra": "pmRA (mas/yr)", "pmdec": "pmDec (mas/yr)"},
        title="Proper Motion Scatter",
    )
    return fig
