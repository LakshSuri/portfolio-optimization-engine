import pandas as pd
from estimation import NAMES, estimate
from optimization import Model


def sensitivity(x, shrink):
    rows = []

    for cap in [
        0.2, 0.25, 0.3, 0.35, 0.4,
        0.5, 0.6, 0.8, 1.0
    ]:
        model = Model(*estimate(x, shrink), cap)
        w = model.solve()

        stats = model.metrics(w)
        stats.pop("risk_share")

        rows.append({
            "cap": cap,
            **stats,
            **dict(zip(NAMES, w)),
        })

    return pd.DataFrame(rows)
