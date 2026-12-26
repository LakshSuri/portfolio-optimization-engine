# Portfolio Optimization Engine

**Laksh Suri · Computational Finance Research**

## 1. Abstract

This study investigates constrained portfolio optimization under
uncertain covariance estimates and individual allocation limits.

The experimental framework combines quadratic programming,
statistical estimation, bootstrap resampling, analytical validation
and rolling evaluation.

Five synthetic series provide controlled observations for
examining the relationship between diversification, concentration
and estimation uncertainty.

The numerical experiments investigate three questions.

1. How does a maximum allocation constraint affect minimum variance?
2. How sensitive are optimized weights to sampling uncertainty?
3. How do fitted allocations behave when evaluated on subsequent observations?

## 2. Experimental design

The baseline experiment uses 240 monthly observations generated
with a fixed random seed of 42.

Five synthetic series share two independent Gaussian factors.
Each series also receives an independent residual shock.

| Series | Annual drift | Factor 1 | Factor 2 | Residual SD |
|---|---:|---:|---:|---:|
| Aster | 11.5% | 17% | 2% | 13% |
| Birch | 9% | 13% | -7% | 12% |
| Cedar | 5.5% | 4% | 7% | 8% |
| Dune | 3.8% | -2% | 8% | 7% |
| Elm | 8.5% | 9% | 11% | 16% |

Monthly arithmetic drift equals annual drift divided by twelve.
Monthly shocks are scaled by the square root of twelve.

The optimization procedure receives estimated sample moments.
It does not access the underlying population parameters.

[Monthly observations](../results/data/monthly.csv)

## 3. Statistical estimation

The annualized arithmetic mean is calculated by multiplying
the monthly sample average by twelve.

The annualized covariance matrix is obtained by multiplying
the monthly sample covariance matrix by twelve.

This annualization assumes that observations have no serial
covariance.

The sample covariance uses the degrees-of-freedom correction
associated with a denominator of n minus one.

### Diagonal shrinkage

The covariance estimator combines the sample covariance matrix
with its diagonal component.

The baseline shrinkage coefficient is 0.20.

Individual variances remain unchanged. Each off-diagonal
covariance retains 80% of its original magnitude.

At a coefficient of zero, the original sample covariance is used.

At a coefficient of one, cross-covariances are eliminated.

The shrinkage coefficient is treated as an experimental parameter.
Its selected value is not claimed to be universally optimal.

## 4. Mathematical formulation

Let w denote the allocation vector, m the estimated arithmetic
mean vector and C the adjusted covariance matrix.

Portfolio expected return is the weighted sum of individual means.

**Expected return**

`mᵀw`

**Portfolio variance**

`wᵀCw`

**Portfolio volatility**

`sqrt(wᵀCw)`

The optimization problem minimizes portfolio variance subject
to three restrictions.

- All weights sum to one.
- Each weight is nonnegative and cannot exceed the selected cap.
- Frontier allocations must achieve the specified return floor.

Positive definiteness of the covariance matrix makes the
variance objective strictly convex.

The feasible region is defined by linear constraints.

## 5. Feasibility and numerical optimization

The optimization engine uses sequential least squares programming.

The analytical objective gradient is twice the covariance
matrix multiplied by the allocation vector.

The objective is rescaled by the largest diagonal variance
to improve numerical conditioning.

The return constraint is normalized using the range of estimated
individual means.

| Numerical setting | Value |
|---|---:|
| Maximum solver iterations | 400 |
| Objective tolerance | 1e-11 |
| Budget tolerance | 1e-7 |
| Bound tolerance | 1e-8 |
| Return tolerance | 1e-7 |

The maximum feasible mean is calculated by allocating available
weight to the highest estimated means until the budget is exhausted.

For five equally constrained series, a cap below 20% makes full
investment infeasible.

A cap of exactly 20% produces a unique equal-weight allocation.

The solver checks convergence, finite output, budget feasibility,
weight bounds and return-floor satisfaction.

## 6. Independent numerical validation

Closed-form inverse-variance calculations provide reference
solutions when the covariance matrix is diagonal.

A separate two-series calculation validates the analytical
minimum-variance solution and a binding return constraint.

Additional tests use independent linear programming to evaluate
first-order optimality.

For a differentiable convex objective, a feasible point is optimal
when its gradient has a nonnegative inner product with every
feasible displacement.

The validation procedure minimizes the linearized objective
over the relevant feasible set using HiGHS.

A numerical tolerance of 0.000002 in annual variance units is
used for this comparison.

Tests cover multiple random seeds, allocation caps and shrinkage
settings.

## 7. Efficient-frontier geometry

The efficient frontier is constructed using 31 return targets
between the minimum-variance mean and maximum attainable mean.

The default experiment produces the following approximate values.

| Statistic | Minimum variance | Maximum feasible mean |
|---|---:|---:|
| Annualized mean | 4.31% | 8.27% |
| Annualized volatility | 7.51% | 15.00% |
| Effective holdings | 2.89 | 2.78 |

![Efficient frontier](../results/figures/frontier.png)

The upper endpoint allocates 40% to Aster, 40% to Birch and
20% to Cedar.

Changes in the active allocation constraints explain the changing
slope of the weight curves.

![Allocation changes](../results/figures/weights.png)

[Frontier dataset](../results/data/frontier.csv)

## 8. Diversification and risk attribution

The effective number of holdings is calculated as the reciprocal
of the sum of squared portfolio weights.

An equally weighted five-series portfolio has an effective count
of five.

The default minimum-variance allocation has an effective count
of approximately 2.89.

The variance share of each series equals its weight multiplied
by its corresponding marginal covariance, divided by total
portfolio variance.

The contributions sum to one.

| Series | Capital weight | Variance share |
|---|---:|---:|
| Aster | 1.82% | 2.04% |
| Birch | 19.87% | 22.27% |
| Cedar | 38.31% | 42.94% |
| Dune | 40.00% | 32.75% |
| Elm | 0.00% | 0.00% |

Cedar contributes a larger proportion of variance than its capital
allocation. Dune contributes a smaller proportion.

A limit on capital concentration does not impose an equivalent
limit on variance concentration.

![Risk attribution](../results/figures/attribution.png)

[Attribution dataset](../results/data/attribution.csv)

## 9. Allocation constraint sensitivity

The cap experiment evaluates nine individual weight limits.

| Maximum allocation | Minimum annual volatility |
|---|---:|
| 20% | 10.30% |
| 25% | 9.15% |
| 30% | 8.34% |
| 35% | 7.78% |
| 40% | 7.51% |
| 50% | 7.39% |
| 60% | 7.39% |
| 80% | 7.39% |
| 100% | 7.39% |

Relaxing the allocation cap expands the feasible region.
The minimum achievable variance therefore cannot increase
in exact arithmetic.

The recorded experiment exhibits diminishing improvements
as the cap increases.

The 50% and 100% scenarios produce approximately identical
minimum volatility because the additional capacity is unused.

![Constraint sensitivity](../results/figures/caps.png)

[Constraint dataset](../results/data/caps.csv)

## 10. Bootstrap uncertainty

The bootstrap experiment constructs 100 resampled datasets.

Each replicate samples 240 monthly observations with replacement
using random seed 73.

Complete monthly rows are sampled together to retain the
contemporaneous relationship between series.

The covariance matrix and minimum-variance allocation are
recalculated for every replicate.

![Bootstrap distributions](../results/figures/bootstrap.png)

The box plots summarize the distribution of allocation estimates.

Concentration at a constraint boundary can compress the
visible dispersion of a weight.

The bootstrap assumes exchangeable monthly observations.
It does not capture time-varying dependence or structural breaks.

[Bootstrap dataset](../results/data/bootstrap.csv)

## 11. Rolling evaluation

The first estimation window contains observations 1 through 60.

The resulting weights are applied to observation 61.

The procedure advances by one observation and repeats until
the final month.

The baseline experiment therefore produces 180 evaluation periods.

Each allocation uses only information available before the
corresponding evaluation month.

The optimized allocation and equal-weight benchmark are both
reset monthly without transaction costs.

| Method | Realized annualized volatility |
|---|---:|
| Rolling minimum variance | 7.84% |
| Equal weights | 11.02% |

![Rolling evaluation](../results/figures/rolling.png)

The results describe one synthetic sequence. They cannot
establish future performance or universal superiority.

[Rolling dataset](../results/data/rolling.csv)

## 12. Limitations

The experimental framework makes several simplifying assumptions.

- Constant population parameters
- Independent monthly factor shocks
- Gaussian arithmetic observations
- No transaction costs
- No taxes or liquidity restrictions
- No leverage or short positions
- No market-impact modeling
- Monthly portfolio resets
- Fixed statistical estimation choices

Gaussian arithmetic observations can theoretically generate
returns below negative 100%.

Mean estimates are particularly sensitive to sampling variation.

Optimization can amplify uncertainty in estimated inputs.

The numerical findings are conditional on the synthetic data
and experimental settings.

## 13. Reproducibility

| Component | Version |
|---|---|
| NumPy | 2.5.5 |
| SciPy | 1.17.0 |
| Pandas | 3.1.2 |
| Matplotlib | 3.10.8 |
| Plotly | 7.3.0 |
| Streamlit | 1.69.0 |
| pytest | 9.2.0 |

Install the dependencies using the repository requirements file.

Run `python experiments.py` to regenerate the six datasets
and six research figures.

Run `python -m pytest -q` to execute the validation suite.

Small floating-point differences may occur across platforms.

## 14. References

1. Markowitz, H. (1952). Portfolio Selection.
   Journal of Finance, 7(1), 77–91.

2. Efron, B. (1979). Bootstrap Methods: Another Look at the Jackknife.
   Annals of Statistics, 7(1), 1–26.

3. Nocedal, J. and Wright, S. (2006).
   Numerical Optimization. Second edition. Springer.

---

[Return to repository](../README.md) · [Coding Journey](https://lakshsuri.github.io/coding-journey/#projects)
