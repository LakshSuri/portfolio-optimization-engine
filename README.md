# Portfolio Optimization Engine

**[Coding Journey — Portfolio Hub](https://lakshsuri.github.io/coding-journey/#projects) · [Live Application](https://portfolio-optimization-research-lab.streamlit.app/) · [Technical Report](research/technical_report.md) · [Research Datasets](results/data) · [Research Figures](results/figures)**

A computational finance research project investigating constrained
mean–variance optimization, covariance estimation, diversification
and the statistical stability of optimized allocations.

The project combines numerical optimization, reproducible
experiments, independent mathematical validation and an
interactive Streamlit application.

![Efficient frontier](results/figures/frontier.png)

## Project overview

| Component | Scope |
|---|---|
| Interactive workspaces | 8 |
| Synthetic series | 5 |
| Monthly observations | 240 |
| Frontier points | 31 |
| Bootstrap replicates | 100 |
| Rolling evaluation periods | 180 |
| Research datasets | 6 |
| Research figures | 6 |
| Automated tests | 119 |
| License | MIT |

## Research objectives

- Investigate the relationship between portfolio risk and expected return.
- Examine the effects of individual allocation constraints.
- Evaluate covariance shrinkage and diversification.
- Measure uncertainty in optimized allocation weights.
- Compare analytical and numerical solutions.
- Evaluate portfolios using strictly prior observations.

## Interactive application

| Workspace | Functionality |
|---|---|
| Overview | Minimum-variance allocation and efficient frontier |
| Return & Covariance | Statistical estimation and dependence matrices |
| Allocation Studio | Interactive constrained optimization |
| Efficient Frontier | Risk-return geometry and allocation changes |
| Risk Attribution | Capital weights and variance contributions |
| Sensitivity | Allocation limits and bootstrap uncertainty |
| Rolling Evaluation | Out-of-sample synthetic comparisons |
| Research Library | Experimental datasets, figures and report |

## Mathematical framework

The optimization engine minimizes portfolio variance subject
to full investment, nonnegative weights, individual allocation
limits and optional expected-return constraints.

The solver uses analytical gradients and sequential least squares
programming.

Independent linear-programming checks evaluate first-order
optimality across combinations of experimental settings.

See the [technical report](research/technical_report.md) for
the complete methodology and assumptions.

## Selected numerical findings

The baseline experiment uses a 40% allocation cap, 20% diagonal
shrinkage and random seed 42.

| Statistic | Recorded result |
|---|---:|
| Minimum annualized volatility | 7.51% |
| Minimum-variance arithmetic mean | 4.31% |
| Maximum feasible arithmetic mean | 8.27% |
| Equal-weight annualized volatility | 10.30% |
| Effective holdings | 2.89 |

### Efficient-frontier allocation

![Frontier allocation](results/figures/weights.png)

[Download frontier dataset](results/data/frontier.csv)

### Allocation constraints

![Allocation constraints](results/figures/caps.png)

[Download constraint dataset](results/data/caps.csv)

### Risk attribution

![Risk attribution](results/figures/attribution.png)

[Download attribution dataset](results/data/attribution.csv)

### Bootstrap uncertainty

![Bootstrap uncertainty](results/figures/bootstrap.png)

[Download bootstrap dataset](results/data/bootstrap.csv)

### Rolling evaluation

![Rolling evaluation](results/figures/rolling.png)

[Download rolling dataset](results/data/rolling.csv)

[Download synthetic monthly observations](results/data/monthly.csv)

## Installation

Python 3.12 through 3.14 is recommended.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

## Launch the application

```bash
python -m streamlit run app.py
```

## Run automated tests

```bash
python -m pytest -q
```

## Reproduce the research

```bash
python experiments.py
```

The research script regenerates the recorded datasets and figures.

## Repository architecture

| File | Purpose |
|---|---|
| [engine.py](engine.py) | Statistical estimation and constrained optimization |
| [experiments.py](experiments.py) | Research generation and visualization |
| [app.py](app.py) | Interactive research application |
| [tests](tests) | Numerical and application validation |
| [research](research) | Technical research documentation |
| [results](results) | Recorded datasets and figures |
| [Security policy](SECURITY.md) | Vulnerability reporting |
| [Release notes](CHANGELOG.md) | Research software changes |

## Validation

The automated test suite covers analytical benchmarks,
independent numerical optimality checks, covariance validation,
allocation feasibility, statistical estimation, bootstrap
reproducibility, rolling evaluation, research exports,
documentation and interactive application behavior.

## Limitations

All observations are synthetic.

The framework assumes simplified statistical dynamics,
monthly allocation resets and zero transaction costs.

Results are intended for educational and computational research.
They do not establish future investment performance.

## License

Distributed under the [MIT License](LICENSE).

The bundled Barlow Condensed font retains its
[separate license](static/barlow-condensed-LICENSE.txt).

---

**Laksh Suri · Coding Journey · Quantitative Finance Research**

## Module guide

- [Estimation](estimation.py) generates synthetic observations and estimates moments.
- [Optimization](optimization.py) enforces constraints and calculates risk contributions.
- [Frontier](frontier.py) assembles the efficient allocation table.
- [Bootstrap](bootstrap.py) measures allocation uncertainty.
- [Rolling evaluation](rolling.py) separates training and evaluation months.
- [Sensitivity](sensitivity.py) compares allocation limits.
- [Research figures](research_figures.py) renders the six baseline charts.
- [Dashboard](dashboard.py) contains shared controls and chart styling.
- [Optimization views](optimization_workspaces.py) cover estimation, allocation and risk.
- [Analysis views](analysis_workspaces.py) cover sensitivity and rolling evaluation.
