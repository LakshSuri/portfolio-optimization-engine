import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from estimation import NAMES


def make_figures(figures, f, s, b, h, a):
    figs = figures
    plt.rcParams.update({
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.prop_cycle": plt.cycler(
            color=[
                "#087957",
                "#AE4926",
                "#365689",
                "#864497",
                "#946600",
            ]
        ),
    })

    def save(name, title, xlabel, ylabel):
        ax = plt.gca()

        ax.set_title(
            title,
            loc="left",
            pad=18,
            weight="bold",
            fontsize=15
        )

        ax.set(xlabel=xlabel, ylabel=ylabel)
        ax.grid(axis="y", alpha=0.18)
        ax.set_axisbelow(True)

        plt.gcf().set_size_inches(9, 5.4)
        plt.tight_layout(pad=2)
        plt.savefig(figures / f"{name}.png", dpi=210)
        plt.close()

    plt.plot(
        f.volatility * 100,
        f["mean"] * 100,
        "o-",
        ms=4
    )

    save(
        "frontier",
        "Efficient frontier · 40% cap",
        "Annualized volatility (%)",
        "Annualized arithmetic mean (%)",
    )

    plt.stackplot(
        f["mean"] * 100,
        f[NAMES].values.T * 100,
        labels=NAMES
    )

    plt.legend(ncol=5, loc="lower center")

    save(
        "weights",
        "How allocations change along the frontier",
        "Annualized arithmetic mean (%)",
        "Weight (%)",
    )

    plt.plot(
        s.cap * 100,
        s.volatility * 100,
        "o-"
    )

    save(
        "caps",
        "Minimum volatility under different limits",
        "Maximum weight (%)",
        "Annualized volatility (%)",
    )

    a.set_index("asset").mul(100).plot.bar(rot=0)

    save(
        "attribution",
        "Capital allocation and variance contribution",
        "Synthetic series",
        "Share (%)",
    )

    plt.boxplot(
        b.values * 100,
        tick_labels=NAMES
    )

    save(
        "bootstrap",
        "Minimum-variance weights across 100 resamples",
        "Synthetic series",
        "Weight (%)",
    )

    (
        1 + h.set_index("month")[["minimum", "equal"]]
    ).cumprod().plot()

    save(
        "rolling",
        "Rolling study · 60 months of prior data",
        "Evaluation month",
        "Growth of one unit",
    )
