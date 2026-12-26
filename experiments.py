from pathlib import Path

import pandas as pd

from engine import (
    NAMES,
    Model,
    estimate,
    holdout,
    resample,
    study,
    synthetic,
)

from sensitivity import sensitivity
from research_figures import make_figures


ROOT = Path(__file__).resolve().parent / "results"


def generate(root=ROOT):
    data = root / "data"
    figures = root / "figures"

    for folder in [data, figures]:
        folder.mkdir(exist_ok=True, parents=True)

    x = synthetic()
    model = Model(*estimate(x), 0.4)

    f = study(model)
    s = sensitivity(x, 0.2)
    b = resample(x, 0.4, 0.2)
    h = holdout(x, 0.4, 0.2)

    w = model.solve()

    a = pd.DataFrame({
        "asset": NAMES,
        "weight": w,
        "risk_share": model.metrics(w)["risk_share"]
    })

    tables = {
        "monthly": x.reset_index(),
        "frontier": f,
        "caps": s,
        "bootstrap": b,
        "rolling": h,
        "attribution": a,
    }

    for name, table in tables.items():
        table.to_csv(
            data / f"{name}.csv",
            index=False,
            float_format="%.12g"
        )

    make_figures(figures, f, s, b, h, a)
    return tables


if __name__ == "__main__":
    for name, table in generate().items():
        print(f"{name}: {len(table)} observations")
