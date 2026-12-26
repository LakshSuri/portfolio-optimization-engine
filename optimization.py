import numpy as np
from scipy.optimize import minimize


class Model:
    """Fully invested, long-only quadratic optimization."""

    def __init__(self, mu, cov, cap=1.0):
        self.mu = m = np.array(mu, float)
        self.cov = c = np.array(cov, float)

        if (
            m.ndim != 1
            or m.size < 2
            or c.shape != (m.size, m.size)
            or not np.isfinite(m).all()
            or not np.isfinite(c).all()
        ):
            raise ValueError("Invalid dimensions or values")

        if (
            not np.allclose(c, c.T, rtol=0, atol=1e-12)
            or np.linalg.eigvalsh(c)[0] <= 0
        ):
            raise ValueError(
                "Covariance must be symmetric positive definite"
            )

        self.n = m.size

        if isinstance(cap, bool) or not 1 / self.n <= cap <= 1:
            raise ValueError("Infeasible weight cap")

        self.cap = cap
        self.equal = np.full(self.n, 1 / self.n)
        self.high = np.zeros(self.n)

        remaining = 1.0

        for i in np.argsort(-m):
            self.high[i] = min(remaining, cap)
            remaining -= self.high[i]

        self.ceiling = float(m @ self.high)

    def solve(self, target=None):
        """Minimize variance subject to a return floor."""
        if target is not None and (
            not np.isfinite(target)
            or target > self.ceiling + 1e-12
        ):
            raise ValueError("Infeasible return floor")

        if self.cap == 1 / self.n:
            return self.equal.copy()

        m, c = self.mu, self.cov
        x = self.equal.copy()

        constraints = [
            {
                "type": "eq",
                "fun": lambda w: w.sum() - 1,
                "jac": lambda w: np.ones_like(w),
            }
        ]

        if target is not None and target > m.min():
            scale = np.ptp(m)

            if target > m @ x:
                x = x + (self.high - x) * min(
                    1,
                    (target - m @ x) / (self.ceiling - m @ x)
                )

            constraints.append({
                "type": "ineq",
                "fun": lambda w: (w @ m - target) / scale,
                "jac": lambda w: m / scale,
            })

        q = c / c.diagonal().max()

        result = minimize(
            lambda w: w @ q @ w,
            x,
            jac=lambda w: 2 * q @ w,
            method="SLSQP",
            bounds=[(0, self.cap)] * self.n,
            constraints=constraints,
            options={
                "ftol": 1e-11,
                "maxiter": 400,
            },
        )

        w = result.x

        if (
            not result.success
            or not np.isfinite(w).all()
            or abs(w.sum() - 1) > 1e-7
            or w.min() < -1e-8
            or w.max() > self.cap + 1e-8
            or (
                target is not None
                and w @ m < target - 1e-7
            )
        ):
            raise RuntimeError(
                f"Allocation check failed: {result.message}"
            )

        return w

    def frontier(self, points=31):
        """Construct the efficient branch."""
        if not isinstance(points, int) or points < 2:
            raise ValueError("At least two grid points required")

        low = self.solve()

        if self.ceiling - low @ self.mu < 1e-10:
            return low[None, :]

        targets = np.linspace(
            low @ self.mu,
            self.ceiling,
            points
        )

        return np.vstack(
            [low] + [self.solve(t) for t in targets[1:]]
        )

    def metrics(self, w):
        """Compute moments, concentration and variance shares."""
        w = np.asarray(w, float)

        if (
            w.shape != self.mu.shape
            or not np.isfinite(w).all()
            or abs(w.sum() - 1) > 1e-7
            or w.min() < -1e-8
            or w.max() > self.cap + 1e-8
        ):
            raise ValueError("Invalid allocation")

        marginal = self.cov @ w
        variance = w @ marginal

        return {
            "mean": w @ self.mu,
            "volatility": np.sqrt(variance),
            "effective": 1 / (w @ w),
            "risk_share": w * marginal / variance,
        }
