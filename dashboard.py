"""Shared dashboard components."""


from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from engine import (
    NAMES,
    Model,
    estimate,
    holdout,
    resample,
    study,
    synthetic,
)




ROOT = Path(__file__).resolve().parent

REPOSITORY = (
    "https://github.com/LakshSuri/portfolio-optimization-engine"
)

PORTFOLIO = (
    "https://lakshsuri.github.io/coding-journey/#projects"
)

REPORT = (
    REPOSITORY + "/blob/main/research/technical_report.md"
)

PAGES = [
    "Overview",
    "Return & Covariance",
    "Allocation Studio",
    "Efficient Frontier",
    "Risk Attribution",
    "Sensitivity",
    "Rolling Evaluation",
    "Research Library",
]

TEAL = "#A5D5BD"
GOLD = "#FF925F"
BLUE = "#99BCE8"

COLORS = [
    TEAL,
    GOLD,
    BLUE,
    "#C8B2FF",
    "#F0C477",
]

DESCRIPTIONS = [
    "Explore how allocation limits and covariance estimates "
    "reshape the trade-off between expected return and volatility.",

    "Compare five synthetic series. Shrinkage reduces estimated "
    "cross-covariances while keeping each variance fixed.",

    "Move the return floor from the lowest-risk allocation to "
    "the highest feasible mean. Each step solves a constrained "
    "quadratic problem.",

    "Read the curve from left to right. Each point is the least "
    "volatile allocation meeting its return floor.",

    "Compare capital weights against shares of total variance. "
    "Negative contributions indicate an offset to other exposures.",

    "Separate the effect of allocation limits from uncertainty "
    "in the data. The cap experiment varies the limit independently "
    "of the sidebar.",

    "Fit on prior months only, then measure the next synthetic "
    "observation. Both allocations reset monthly without costs.",

    "Browse the recorded baseline. These files use seed 42, a "
    "40% cap and 20% diagonal shrinkage, independently of "
    "sidebar settings.",
]


def sidebar():
    with st.sidebar:
        logo = (
            ROOT / "assets" / "logo.svg"
        ).read_text(encoding="utf-8")

        logo = logo.replace(
            'width="512" height="512"',
            'width="40" height="40"'
        )

        logo = " ".join(
            line.strip() for line in logo.splitlines()
        )

        st.markdown(
            f"""
            <div style="display:flex;align-items:center;gap:12px;">
                {logo}
                <div>
                    <div class="laboratory-wordmark">
                        OPTIMIZATION LAB
                    </div>
                    <div class="laboratory-subtitle">
                        Computational Research
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.divider()

        page = st.radio(
            "Research workspace",
            PAGES
        )

        st.divider()
        st.caption("RESOURCES")

        st.markdown(
            f"[Coding Journey — Portfolio Hub]({PORTFOLIO})"
        )

        st.markdown(
            f"[GitHub Repository]({REPOSITORY})"
        )

        st.markdown(
            f"[Technical Report]({REPORT})"
        )

        st.markdown(
            f"[Release History]({REPOSITORY}/releases)"
        )

        st.divider()

        st.caption("Laksh Suri · Established 2026")

        st.divider()
        st.caption("SYNTHETIC PANEL")

        seed = st.number_input(
            "Random seed",
            0, 999999, 42
        )

        cap = st.slider(
            "Weight cap (%)",
            20, 100, 40, 5
        )

        shrink = st.slider(
            "Diagonal shrinkage (%)",
            0, 100, 20, 5
        )

    return page, seed, cap / 100, shrink / 100


def hero(number, page, title, description):
    st.caption(
        f"PORTFOLIO OPTIMIZATION ENGINE / "
        f"{number} / {page.upper()}"
    )

    st.title(title)
    st.markdown(description)
    st.divider()


def table(df, name):
    st.dataframe(
        df,
        width="stretch",
        hide_index=True
    )

    st.download_button(
        "Download CSV",
        df.to_csv(index=False).encode(),
        name + ".csv",
        "text/csv",
        key=name,
    )


def chart(fig, x, y, percent=""):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#191A17",
        plot_bgcolor="#191A17",
        font={
            "family": "Arial, sans-serif",
            "size": 12,
            "color": "#F1EFE7",
        },
        margin={
            "l": 55,
            "r": 25,
            "t": 35,
            "b": 50,
        },
        height=400,
        hovermode="closest",
        legend={
            "orientation": "h",
            "y": 1.08,
            "x": 0,
        },
        xaxis_title=x,
        yaxis_title=y,
    )

    fig.update_xaxes(
        gridcolor="#44473D",
        linecolor="#44473D",
        zerolinecolor="#44473D"
    )

    fig.update_yaxes(
        gridcolor="#44473D",
        linecolor="#44473D",
        zerolinecolor="#44473D"
    )

    if "x" in percent:
        fig.update_xaxes(tickformat=".1%")

    if "y" in percent:
        fig.update_yaxes(tickformat=".1%")

    st.plotly_chart(
        fig,
        width="stretch",
        theme=None,
        config={
            "displaylogo": False,
            "scrollZoom": False,
        }
    )


def metrics(items):
    for col, (label, value) in zip(
        st.columns(len(items)),
        items.items()
    ):
        col.metric(label, value)


def line(x, y, name, color=TEAL, **kwargs):
    return go.Scatter(
        x=x,
        y=y,
        name=name,
        line={
            "color": color,
            "width": 3
        },
        **kwargs
    )


def summary(model, weights):
    s = model.metrics(weights)

    metrics({
        "Annual mean": f"{s['mean']:.2%}",
        "Annual volatility": f"{s['volatility']:.2%}",
        "Effective holdings": f"{s['effective']:.2f}",
        "Largest weight": f"{max(weights):.1%}",
    })


def allocation(model, weights):
    return pd.DataFrame({
        "Series": NAMES,
        "Weight": weights,
        "Variance share": model.metrics(weights)["risk_share"],
        "Mean contribution": model.mu * weights,
    })


@st.cache_data(max_entries=24)
def calculate(seed, cap, shrink):
    x = synthetic(seed)

    return x, study(
        Model(*estimate(x, shrink), cap)
    )


@st.cache_data(max_entries=12)
def rolling(seed, cap, shrink, window):
    return holdout(
        synthetic(seed), cap, shrink, window
    )


@st.cache_data(max_entries=12)
def bootstrap(seed, cap, shrink):
    return resample(
        synthetic(seed), cap, shrink
    )


def frontier(model, frame):
    fig = go.Figure(
        line(
            frame.volatility,
            frame["mean"],
            "Efficient set",
            mode="lines+markers",
            hovertemplate=(
                "Risk %{x:.2%}<br>"
                "Mean %{y:.2%}<extra></extra>"
            ),
        )
    )

    for label, weights, color in [
        ("Equal weights", model.equal, BLUE),
        ("Minimum variance", model.solve(), GOLD),
    ]:
        stats = model.metrics(weights)

        fig.add_scatter(
            x=[stats["volatility"]],
            y=[stats["mean"]],
            name=label,
            mode="markers",
            marker={
                "size": 12,
                "color": color,
            },
        )

    chart(
        fig,
        "Annualized volatility",
        "Annualized arithmetic mean",
        "xy"
    )

    if len(frame) == 1:
        st.info(
            "Only one efficient allocation at these settings. "
            "At a 20% cap each series must hold exactly 20%."
        )
