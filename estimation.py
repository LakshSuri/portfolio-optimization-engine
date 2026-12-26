import numpy as np
import pandas as pd


NAMES = ["Aster", "Birch", "Cedar", "Dune", "Elm"]


def synthetic(seed=42, months=240):
    """Generate monthly observations with two common factors."""
    if (
        isinstance(seed, bool)
        or not isinstance(seed, int)
        or seed < 0
        or not isinstance(months, int)
        or months < 12
    ):
        raise ValueError("Invalid seed or observation count")

    rng = np.random.default_rng(seed)

    load = np.array([
        [0.17, 0.02],
        [0.13, -0.07],
        [0.04, 0.07],
        [-0.02, 0.08],
        [0.09, 0.11],
    ])

    noise = rng.normal(size=(months, 5)) * [
        0.13, 0.12, 0.08, 0.07, 0.16
    ]

    shocks = rng.normal(size=(months, 2)) @ load.T + noise

    drift = np.array([
        0.115, 0.09, 0.055, 0.038, 0.085
    ])

    return pd.DataFrame(
        drift / 12 + shocks / np.sqrt(12),
        columns=NAMES,
        index=pd.RangeIndex(1, months + 1, name="month"),
    )


def estimate(data, shrink=0.2):
    """Estimate annualized arithmetic means and covariance."""
    x = np.asarray(data, float)

    if (
        x.ndim != 2
        or min(x.shape) < 2
        or not np.isfinite(x).all()
        or not 0 <= shrink <= 1
    ):
        raise ValueError("Invalid observations or shrinkage")

    covariance = np.cov(x, rowvar=False) * 12

    adjusted = (
        (1 - shrink) * covariance
        + shrink * np.diag(covariance.diagonal())
    )

    return x.mean(axis=0) * 12, adjusted
