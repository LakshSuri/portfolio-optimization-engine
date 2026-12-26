import re
import tomllib

from pathlib import Path
from xml.etree import ElementTree

import numpy as np
import pandas as pd
import pytest

from matplotlib.image import imread

from experiments import generate
from engine import (
    Model,
    NAMES,
    estimate,
    synthetic,
    holdout,
)


ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "results" / "data"


@pytest.fixture(scope="module")
def generated(tmp_path_factory):
    root = tmp_path_factory.mktemp("study")
    generate(root)
    return root


@pytest.mark.parametrize(
    "name,count",
    [
        ("monthly", 240),
        ("frontier", 31),
        ("rolling", 180),
        ("caps", 9),
        ("bootstrap", 100),
        ("attribution", 5),
    ]
)
def test_reproduce(generated, name, count):
    expected = pd.read_csv(
        DATA / f"{name}.csv"
    )

    actual = pd.read_csv(
        generated / "data" / f"{name}.csv"
    )

    assert len(actual) == count

    pd.testing.assert_frame_equal(
        actual,
        expected,
        check_dtype=False,
        check_exact=False,
        atol=2e-6,
        rtol=1e-5,
    )


@pytest.mark.parametrize(
    "name",
    [
        "weights",
        "frontier",
        "rolling",
        "caps",
        "bootstrap",
        "attribution",
    ]
)
def test_images(generated, name):
    for root in (
        ROOT / "results",
        generated
    ):
        img = imread(
            root / "figures" / f"{name}.png"
        )

        assert min(img.shape[:2]) > 1000
        assert img[:, :, :3].std() > 0.03


@pytest.mark.parametrize(
    "name",
    [
        "README.md",
        "research/technical_report.md",
        "PUBLISHING.md",
        "SECURITY.md",
        "CHANGELOG.md",
    ]
)
def test_docs(name):
    path = ROOT / name

    text = path.read_text(
        encoding="utf-8"
    )

    assert text.count(chr(96) * 3) % 2 == 0

    for target in re.findall(
        r"\]\(([^)]+)\)",
        text
    ):
        if not target.startswith("https://"):
            assert (path.parent / target).exists()


def test_brand():
    config = tomllib.loads(
        (
            ROOT / ".streamlit/config.toml"
        ).read_text()
    )

    assert config["theme"]["primaryColor"] == "#FF925F"

    assert ElementTree.parse(
        ROOT / "assets/logo.svg"
    ).getroot().tag.endswith("svg")

    assert (
        ROOT / "static/barlow-condensed.woff2"
    ).read_bytes().startswith(b"wOF2")

    assert (
        ROOT / "static/barlow-condensed-LICENSE.txt"
    ).stat().st_size > 1000


def test_month_alignment():
    x = synthetic()

    h = holdout(x, 0.4, 0.2)

    actual = (
        x.values[60:] * h[NAMES].values
    ).sum(axis=1)

    np.testing.assert_allclose(
        h.minimum,
        actual
    )

    np.testing.assert_allclose(
        h.equal,
        x.values[60:].mean(axis=1)
    )

    assert list(h.month) == list(
        range(61, 241)
    )


def test_cap_monotonicity():
    v = pd.read_csv(
        DATA / "caps.csv"
    ).volatility

    assert np.all(np.diff(v) < 1e-7)


@pytest.mark.parametrize(
    "bad",
    [np.nan, np.inf, -0.1, 1.01]
)
def test_bad_shrinkage(bad):
    with pytest.raises(ValueError):
        estimate(synthetic(), bad)


@pytest.mark.parametrize(
    "bad",
    [np.nan, np.inf, 2]
)
def test_floor(bad):
    with pytest.raises(ValueError):
        Model(
            *estimate(synthetic())
        ).solve(bad)


@pytest.mark.parametrize(
    "bad",
    [
        [0] * 5,
        [1, 0, 0, 0, 0],
        [0.2] * 4,
        [np.nan] * 5,
        [-0.1, 0.4, 0.4, 0.2, 0.1],
    ]
)
def test_invalid_allocations(bad):
    with pytest.raises(ValueError):
        Model(
            *estimate(synthetic()),
            0.4
        ).metrics(bad)


def test_negative_risk_share():
    m = Model(
        [0, 0],
        [[1, -0.5], [-0.5, 1]]
    )

    s = m.metrics([0.1, 0.9])

    assert s["risk_share"][0] < 0

    assert np.isclose(
        sum(s["risk_share"]),
        1
    )
