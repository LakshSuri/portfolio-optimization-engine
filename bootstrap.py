import numpy as np
import pandas as pd
from estimation import NAMES, estimate
from optimization import Model


def resample(data, cap, shrink, seed=73, repeats=100):
    """Bootstrap entire monthly observations."""
    rng = np.random.default_rng(seed)
    x = np.asarray(data)

    return pd.DataFrame(
        [
            Model(
                *estimate(
                    x[rng.integers(len(x), size=len(x))],
                    shrink
                ),
                cap
            ).solve()
            for _ in range(repeats)
        ],
        columns=NAMES
    )
