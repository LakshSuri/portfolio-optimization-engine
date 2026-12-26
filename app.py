import pandas as pd
import streamlit as st

from engine import Model, estimate

from dashboard import (
    ROOT,
    PAGES,
    DESCRIPTIONS,
    sidebar,
    hero,
    calculate,
    table,
)

import optimization_workspaces
import analysis_workspaces


st.set_page_config(
    page_title="Portfolio Optimization Engine",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.html(ROOT / "static" / "laboratory.css")


def render():
    page, seed, cap, shrink = sidebar()

    i = PAGES.index(page)

    hero(
        f"{i + 1:02}",
        page,
        page if i else "Portfolio Optimization Engine",
        DESCRIPTIONS[i],
    )

    if i == 7:
        key = st.selectbox(
            "Recorded experiment",
            [
                "frontier",
                "attribution",
                "caps",
                "bootstrap",
                "rolling",
                "monthly",
            ],
        )

        images = (
            ["frontier", "weights"]
            if key == "frontier"
            else []
            if key == "monthly"
            else [key]
        )

        for image in images:
            path = (
                ROOT / "results" / "figures" / f"{image}.png"
            )

            st.image(
                str(path),
                width="stretch"
            )

            st.download_button(
                "Download " + image + " figure",
                path.read_bytes(),
                path.name,
                "image/png",
            )

        table(
            pd.read_csv(
                ROOT / "results" / "data" / f"{key}.csv"
            ),
            key
        )

        st.download_button(
            "Download technical report",
            (
                ROOT / "research/technical_report.md"
            ).read_bytes(),
            "technical_report.md",
            "text/markdown",
        )

        return

    x, f = calculate(seed, cap, shrink)

    m = Model(*estimate(x, shrink), cap)

    w = m.solve()

    if i < 5:
        optimization_workspaces.show(i, x, m, w, f, cap)
    else:
        analysis_workspaces.show(i, x, seed, cap, shrink)

    st.divider()

    st.caption(
        "Synthetic observations only · Educational research "
        "· No trading or market connection"
    )


try:
    render()
except (ValueError, RuntimeError) as exc:
    st.error(str(exc))
