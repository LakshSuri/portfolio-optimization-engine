import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from estimation import NAMES

from dashboard import (
    COLORS,
    TEAL,
    GOLD,
    summary,
    frontier,
    chart,
    table,
    line,
    allocation,
)


def show(i, x, m, w, f, cap):
    if i == 0:
        st.subheader("Minimum-variance allocation")

        summary(m, w)

        frontier(m, f)

        st.markdown(
            "**Start here** · Change the cap in the sidebar, "
            "then open Allocation Studio to explore a different "
            "point on the curve."
        )

        st.caption(
            "240 synthetic months · Five hypothetical series "
            "· Long only · Fully invested"
        )

    elif i == 1:
        mode = st.radio(
            "Matrix",
            ["Correlation", "Covariance"],
            horizontal=True
        )

        sd = np.sqrt(m.cov.diagonal())

        z = (
            m.cov / np.outer(sd, sd)
            if mode == "Correlation"
            else m.cov
        )

        fig = go.Figure(
            go.Heatmap(
                x=NAMES,
                y=NAMES,
                z=z,
                texttemplate="%{z:.3f}",
                colorscale=[GOLD, "#242620", TEAL],
                zmid=0
            )
        )

        chart(fig, "", "")

        table(
            pd.DataFrame({
                "Series": NAMES,
                "Mean": m.mu,
                "Volatility": sd,
            }),
            "moments"
        )

        table(
            pd.DataFrame(
                z,
                index=NAMES,
                columns=NAMES
            ).rename_axis("Series").reset_index(),
            "matrix"
        )

        table(x.reset_index(), "panel")

    elif i in [2, 4]:
        pct = st.slider(
            "Position along feasible mean range (%)",
            0, 100,
            0 if i == 4 else 50
        )

        floor = (
            w @ m.mu
            + (m.ceiling - w @ m.mu) * pct / 100
        )

        w = m.solve(floor)

        summary(m, w)

        st.caption(
            f"Return floor {floor:.3%} · "
            f"Maximum feasible mean {m.ceiling:.3%} · "
            f"Weights sum to {sum(w):.4%}"
        )

        a = allocation(m, w)

        fig = go.Figure(
            go.Bar(
                x=NAMES,
                y=w,
                name="Capital",
                marker_color=TEAL,
            )
        )

        if i == 4:
            fig.add_bar(
                x=NAMES,
                y=a["Variance share"],
                name="Variance share",
                marker_color=GOLD,
            )
        else:
            fig.add_hline(
                y=cap,
                line_dash="dot",
                line_color=GOLD,
                annotation_text="Cap",
            )

        chart(
            fig,
            "Synthetic series",
            "Share",
            "y"
        )

        table(a, "allocation")

        st.caption(
            "Effective holdings is the reciprocal of the sum "
            "of squared weights. CSV returns and shares use "
            "decimal units."
        )

    elif i == 3:
        frontier(m, f)

        if len(f) > 1:
            st.subheader("Allocation along the curve")

            fig = go.Figure([
                line(
                    f["mean"],
                    f[n],
                    n,
                    c,
                    stackgroup="one"
                )
                for n, c in zip(NAMES, COLORS)
            ])

            chart(
                fig,
                "Annualized mean",
                "Weight",
                "xy"
            )

        table(f, "frontier_live")
