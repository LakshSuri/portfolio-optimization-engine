from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parents[1]


def workspace(i):
    app = AppTest.from_file(
        str(ROOT / "app.py"),
        default_timeout=30
    ).run()

    nav = app.sidebar.radio[0]

    nav.set_value(nav.options[i]).run()

    assert not app.exception
    assert not app.error

    return app


@pytest.mark.parametrize("i", range(8))
def test_pages(i):
    app = workspace(i)

    assert len(app.title) == 1
    assert len(app.sidebar.radio[0].options) == 8

    assert app.title[0].value == (
        "Portfolio Optimization Engine"
        if i == 0
        else app.sidebar.radio[0].value
    )


@pytest.mark.parametrize(
    "i",
    [0, 2, 3, 4, 5, 6]
)
def test_binding_cap(i):
    app = workspace(i)

    app.sidebar.slider[0].set_value(20).run()

    assert not app.exception
    assert not app.error

    if i in (0, 2, 4):
        assert app.metric[3].value == "20.0%"


@pytest.mark.parametrize(
    "key",
    [
        "monthly",
        "frontier",
        "attribution",
        "rolling",
        "caps",
        "bootstrap",
    ]
)
def test_archives(key):
    app = workspace(7)

    app.selectbox[0].set_value(key).run()

    assert not app.exception
    assert len(app.dataframe) == 1


def test_change_parameters():
    app = workspace(2)

    app.sidebar.number_input[0].set_value(7)
    app.sidebar.slider[1].set_value(100)
    app.main.slider[0].set_value(100).run()

    assert not app.exception
    assert not app.error
    assert app.metric[3].value == "40.0%"
