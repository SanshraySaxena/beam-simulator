import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle, FancyArrowPatch
from beam_solver import shear, moment, deflection


def draw_beam(ax, L, support, point_loads=(), moments=(), dist_loads=()):
    s = L / 40
    ax.add_patch(Rectangle((0, -0.06), L, 0.12, color="#566573"))

    # Supports
    if support == "Simply supported":
        triangle(ax, 0, s)
        triangle(ax, L, s)
        for dx in (-0.5 * s, 0.5 * s):
            ax.add_patch(Circle((L + dx, -0.38), 0.05, color="#566573"))
        ax.plot([L - 1.5 * s, L + 1.5 * s], [-0.44, -0.44], color="black", lw=1)
    else:
        ax.add_patch(Rectangle((-0.8 * s, -0.5), 0.8 * s, 1.0,
                               facecolor="white", edgecolor="black", hatch="///"))
    ax.text(0, -0.7, "A", ha="center", va="top", fontsize=11)
    ax.text(L, -0.7, "B", ha="center", va="top", fontsize=11)

    # Distributed loads
    w_max = max([abs(w) for w1, w2, a, b in dist_loads for w in (w1, w2)] or [1]) or 1
    for w1, w2, a, b in dist_loads:
        xs = np.linspace(a, b, max(3, int((b - a) / L * 20) + 1))
        ws = w1 + (w2 - w1) * (xs - a) / (b - a)
        tops = 0.21 + 0.45 * np.abs(ws) / w_max
        for x, top in zip(xs, tops):
            ax.annotate("", xy=(x, 0.06), xytext=(x, top),
                        arrowprops=dict(arrowstyle="->", color="#d68910", lw=1.2))
        ax.plot(xs, tops, color="#d68910", lw=1.5)
        label = f"{w1:g} kN/m" if w1 == w2 else f"{w1:g} → {w2:g} kN/m"
        ax.text((a + b) / 2, tops.max() + 0.08, label, ha="center", color="#d68910", fontsize=9)

    # Point loads
    for P, a in point_loads:
        if P >= 0:
            ax.annotate("", xy=(a, 0.06), xytext=(a, 1.0),
                        arrowprops=dict(arrowstyle="-|>", color="#c0392b", lw=2))
            ax.text(a, 1.05, f"{P:g} kN", ha="center", color="#c0392b", fontsize=10)
        else:
            ax.annotate("", xy=(a, -0.06), xytext=(a, -1.0),
                        arrowprops=dict(arrowstyle="-|>", color="#c0392b", lw=2))
            ax.text(a, -1.2, f"{-P:g} kN", ha="center", color="#c0392b", fontsize=10)

    # Moments
    for M0, a in moments:
        start, end, bend = (a - 1.5 * s, 0.3), (a + 1.5 * s, 0.3), -1.2
        if M0 < 0:
            start, end, bend = end, start, 1.2
        ax.add_patch(FancyArrowPatch(start, end, connectionstyle=f"arc3,rad={bend}",
                                     arrowstyle="-|>", mutation_scale=15,
                                     color="#2471a3", lw=2))
        ax.text(a, 0.85, f"{abs(M0):g} kNm", ha="center", color="#2471a3", fontsize=10)

    ax.set_xlim(-0.08 * L, 1.08 * L)
    ax.set_ylim(-1.35, 1.35)
    ax.axis("off")


def triangle(ax, x, s):
    ax.add_patch(Polygon([(x, -0.06), (x - s, -0.32), (x + s, -0.32)],
                         closed=True, facecolor="white", edgecolor="black"))


def plot_everything(beam, point_loads=(), moments=(), dist_loads=()):
    L = beam["L"]
    key_points = [a for P, a in point_loads] + [a for M0, a in moments]
    key_points += [x for w1, w2, a, b in dist_loads for x in (a, b)]
    extra = [x + d for x in key_points for d in (-1e-9, 1e-9)]
    xs = np.unique(np.clip(np.concatenate([np.linspace(0, L, 600), extra]), 0, L))

    V = shear(beam, xs)
    M = moment(beam, xs)
    y = deflection(beam, xs) * 1000

    fig, axs = plt.subplots(4, 1, figsize=(9, 10), sharex=True,
                            gridspec_kw={"height_ratios": [1.2, 1, 1, 1]})
    draw_beam(axs[0], L, beam["support"], point_loads, moments, dist_loads)
    axs[0].set_title("Beam and loads", loc="left")

    for ax, data, colour, title, unit in [
        (axs[1], V, "#2e86c1", "Shear force diagram (SFD)", "V (kN)"),
        (axs[2], M, "#28b463", "Bending moment diagram (BMD)", "M (kNm)"),
        (axs[3], y, "#8e44ad", "Deflection", "y (mm)"),
    ]:
        ax.plot(xs, data, color=colour, lw=2)
        ax.fill_between(xs, data, 0, color=colour, alpha=0.15)
        ax.axhline(0, color="black", lw=0.8)
        ax.set_title(title, loc="left")
        ax.set_ylabel(unit)
        ax.grid(alpha=0.3)
    axs[3].set_xlabel("x (m)")
    fig.tight_layout()
    return fig