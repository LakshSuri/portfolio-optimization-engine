import pandas as pd
from estimation import NAMES


def study(model, points=31):
    """Export frontier statistics with individual weights."""
    rows = []

    for w in model.frontier(points):
        stats = model.metrics(w)
        stats.pop("risk_share")

        rows.append({
            **stats,
            **dict(zip(NAMES, w, strict=True))
        })

    return pd.DataFrame(rows)
