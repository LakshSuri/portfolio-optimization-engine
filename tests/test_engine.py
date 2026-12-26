import numpy as np
import pytest

from scipy.optimize import linprog

from engine import (
    Model,
    estimate,
    holdout,
    resample,
    synthetic
)


def test_inverse_variance():
    d = np.array([1, 2, 3, 4])

    np.testing.assert_allclose(
        Model(d, np.diag(d)).solve(),
        (1 / d) / (1 / d).sum(),
        atol=2e-6,
    )


def test_two_asset_closed_form():
    model = Model(
        [0.02, 0.12],
        [[0.01, 0.002], [0.002, 0.04]]
    )

    np.testing.assert_allclose(
        model.solve(),
        [38 / 46, 8 / 46],
        atol=1e-7,
    )

    np.testing.assert_allclose(
        model.solve(0.09),
        [0.3, 0.7],
        atol=1e-7,
    )


@pytest.mark.parametrize("seed", [0, 42, 101, 17])
@pytest.mark.parametrize("cap", [0.2, 0.25, 0.4, 1])
@pytest.mark.parametrize("shrink", [0, 0.2, 1])
def test_global_optimality(seed, cap, shrink):
    m = Model(
        *estimate(synthetic(seed), shrink),
        cap
    )

    grid = m.frontier(9)

    assert np.all(
        np.diff(grid @ m.mu) >= -1e-7
    )

    assert np.isclose(
        grid[-1] @ m.mu,
        m.ceiling
    )

    risks = []

    for i, w in enumerate(grid):
        s = m.metrics(w)

        risks.append(s["volatility"])

        assert np.isclose(
            s["risk_share"].sum(),
            1
        )

        g = 2 * m.cov @ w

        lp = linprog(
            g,
            A_eq=[np.ones(5)],
            b_eq=[1],
            bounds=(0, cap),
            A_ub=[-m.mu] if i else None,
            b_ub=[-s["mean"]] if i else None,
        )

        assert lp.success
        assert g @ w - lp.fun < 2e-6

    assert min(
        np.diff(risks),
        default=0
    ) >= -1e-7


@pytest.mark.parametrize(
    "bad",
    [
        [[1, 1], [1, 1]],
        [[1, 2], [2, 1]],
        [[1, 0], [1, 1]],
        [[1]],
        [[1, 0], [0, np.nan]],
    ]
)
def test_bad_matrix(bad):
    with pytest.raises(ValueError):
        Model([1, 2], bad)


def test_tied_ceiling():
    m = Model(
        [1, 2, 2],
        np.eye(3)
    )

    np.testing.assert_allclose(
        m.solve(2),
        [0, 0.5, 0.5],
        atol=1e-6
    )


def test_constant_means():
    assert Model(
        [1, 1],
        np.eye(2)
    ).frontier().shape == (1, 2)


@pytest.mark.parametrize(
    "cap",
    [0, 0.19, 1.01, np.nan, True]
)
def test_cap(cap):
    with pytest.raises(ValueError):
        Model(*estimate(synthetic()), cap)


def test_estimation():
    x = synthetic()
    m, c = estimate(x, 0)

    np.testing.assert_allclose(
        m,
        x.mean() * 12
    )

    np.testing.assert_allclose(
        c,
        x.cov() * 12
    )

    np.testing.assert_allclose(
        estimate(x, 1)[1],
        np.diag(c.diagonal())
    )


def test_no_future_data():
    x = synthetic(months=75)

    a = holdout(x, 0.4, 0.2)

    x.iloc[65:] += 1

    b = holdout(x, 0.4, 0.2)

    np.testing.assert_allclose(
        a.iloc[:5],
        b.iloc[:5]
    )

    np.testing.assert_allclose(
        a.iloc[5, 3:],
        b.iloc[5, 3:]
    )


def test_repeatable():
    x = synthetic()

    assert resample(
        x, 0.4, 0.2, repeats=10
    ).equals(
        resample(x, 0.4, 0.2, repeats=10)
    )
