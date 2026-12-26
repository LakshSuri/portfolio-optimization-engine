import numpy as np
import pandas as pd
from estimation import NAMES, estimate
from optimization import Model


def holdout(data, cap, shrink, window=60):
    """Evaluate each month using strictly prior observations."""
    x = np.asarray(data)

    if not isinstance(window, int) or not 2 <= window < len(x):
        raise ValueError("Invalid training window")

    rows = []

    for t in range(window, len(x)):
        w = Model(
            *estimate(x[t-window:t], shrink),
            cap
        ).solve()

        rows.append({
            "month": t + 1,
            "minimum": x[t] @ w,
            "equal": x[t].mean(),
            **dict(zip(NAMES, w)),
        })

    return pd.DataFrame(rows)
