import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from estimation import NAMES
from sensitivity import sensitivity

from dashboard import (
    COLORS,
    TEAL,
    GOLD,
    rolling,
    bootstrap,
    chart,
    table,
    metrics,
    line,
)


def show(i, x, seed, cap, shrink):
    if i == 5:
        s = sensitivity(x, shrink)

        fig = go.Figure(
            line(
                s.cap,
                s.volatility,
                "Minimum volatility",
                mode="lines+markers"
            )
        )

        chart(
            fig,
            "Weight cap",
            "Annual volatility",
            "xy"
        )

        table(s, "caps_live")

        st.subheader("Weight stability")

        st.caption(
            "100 resamples of 240 monthly rows with replacement "
            "· Current cap · Resampling seed 73"
        )

        b = bootstrap(seed, cap, shrink)

        fig = go.Figure([
            go.Box(
                y=b[n],
                name=n,
                marker_color=c,
            )
            for n, c in zip(NAMES, COLORS)
        ])

        chart(
            fig,
            "Series",
            "Weight",
            "y"
        )

        table(b, "resamples")

    elif i == 6:
        window = st.select_slider(
            "Training months",
            options=[36, 60, 120],
            value=60
        )

        h = rolling(
            seed,
            cap,
            shrink,
            window
        )

        fig = go.Figure()

        for key, label, color in [
            ("minimum", "Minimum variance", TEAL),
            ("equal", "Equal weights", GOLD),
        ]:
            fig.add_trace(
                line(
                    [window, *h.month],
                    [1.0, *(1 + h[key]).cumprod()],
                    label,
                    color,
                )
            )

        chart(
            fig,
            "Month",
            "Growth of one unit"
        )

        metrics({
            "Evaluation months": len(h),
            "Minimum portfolio risk":
                f"{h.minimum.std() * np.sqrt(12):.2%}",
            "Equal portfolio risk":
                f"{h.equal.std() * np.sqrt(12):.2%}",
        })

        st.caption(
            "Risk is realized annualized standard deviation. "
            "The exported table includes monthly returns "
            "and weights applied that month."
        )

        table(h, "holdout")
