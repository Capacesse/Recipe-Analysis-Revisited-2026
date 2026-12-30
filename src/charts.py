"""The two charts of the README."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from page import EFFECTS  # noqa: E402

DOCS = Path(__file__).parent.parent / "docs"
TEXT, QUIET, KEPT, PLANNED, MISTAKE, BLUE, TINT = "#14213d", "#55627a", "#9db4c9", "#dde6ee", "#d3322a", "#1d4fc4", "#eaf2f9"


def empty(width, height):
    figure, axes = plt.subplots(figsize=(width, height), dpi=160)
    axes.tick_params(length=0, colors=TEXT, labelsize=11)
    axes.set_frame_on(False)
    return figure, axes


def save(figure, name):
    figure.savefig(DOCS / name, facecolor="white", bbox_inches="tight", pad_inches=0.2, metadata={"Software": None})
    plt.close(figure)


def filter_chart(groups):
    figure, axes = empty(8, 3)
    for place, group in enumerate(groups):
        removed = group["removed"] > group["recipes"] / 2
        planned = removed and group["real"] == "1 to 9"
        axes.barh(place, group["recipes"], height=0.62, color=PLANNED if planned else MISTAKE if removed else KEPT)
        words = "removed, as planned" if planned else "removed by mistake" if removed else "kept"
        axes.annotate(f"{group['recipes']:,}  {words}", (group["recipes"], place), (6, 0), textcoords="offset points", va="center", color=TEXT, fontsize=11,
                      fontweight="bold" if removed and not planned else "normal")
    axes.set_yticks(range(len(groups)), [group["real"] for group in groups])
    axes.set_ylabel("Real number of ratings", color=QUIET, fontsize=11, labelpad=10)
    axes.invert_yaxis()
    axes.set_xticks([])
    axes.set_xlim(0, 3500)
    save(figure, "filter.png")


def effects_chart(effects):
    figure, axes = empty(8, 3)
    axes.axvspan(-0.1, 0.1, color=TINT, linewidth=0)
    axes.axvline(0, color=TEXT, linewidth=1)
    for place, (key, _, _) in enumerate(EFFECTS):
        effect = effects[key]
        axes.plot([effect["low"], effect["high"]], [place, place], color=BLUE, linewidth=2, solid_capstyle="butt")
        axes.plot(effect["stars"], place, "o", color=BLUE, markersize=9, markeredgecolor="white", markeredgewidth=1.5)
    axes.set_yticks(range(len(EFFECTS)), [f"{name}\n{meaning}" for _, name, meaning in EFFECTS])
    axes.set_ylim(len(EFFECTS) - 0.4, -0.6)
    axes.set_xlim(-0.12, 0.12)
    axes.set_xticks([-0.1, 0, 0.1], ["−0.1", "0", "+0.1"])
    axes.set_xlabel("Difference in stars, compared with all other main dishes", color=QUIET, fontsize=11, labelpad=8)
    save(figure, "effects.png")


def draw(summary):
    DOCS.mkdir(exist_ok=True)
    filter_chart(summary["filter"])
    effects_chart(summary["effects"])
