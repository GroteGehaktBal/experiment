"""
Latency Experiment: Hardcoded Credentials vs MCP Secret Wrapper

This script measures and compares the latency overhead introduced by the
Astrix Security MCP Secret Wrapper (@astrix-security/mcp-secret-wrapper)
versus using hardcoded credentials directly.

It runs multiple rounds of iterations, collects timing data, computes
descriptive statistics, and generates four publication-ready charts.

Output:
    results/latency_per_iteration.png  – Grouped bar chart of every measurement
    results/latency_distribution.png   – Box plot comparing distributions
    results/latency_per_round.png      – Line chart of mean latency per round
    results/summary_table.png          – Visual summary statistics table
"""

import os
import time
import subprocess
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime

# ============================================================
# CONFIGURATION
# ============================================================
ITERATIONS = 10                                                 # Measurements per method per round
ROUNDS = 5                                                      # Number of repeated rounds
WRAPPER_PACKAGE = "@astrix-security/mcp-secret-wrapper@0.0.2"
OUTPUT_DIR = "results"

# ============================================================
# STYLING CONSTANTS
# ============================================================
COLOR_DIRECT  = "#58a6ff"    # Blue  – baseline / direct
COLOR_WRAPPER = "#f78166"    # Orange-red – wrapper
COLOR_BG      = "#0d1117"    # Figure background
COLOR_PLOT_BG = "#161b22"    # Axes background
COLOR_GRID    = "#30363d"    # Grid & borders
COLOR_TEXT    = "#c9d1d9"    # General text
COLOR_WHITE   = "#ffffff"    # Titles

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.size": 10,
})


def style_axes(ax, title, xlabel="", ylabel=""):
    """Apply a consistent dark-theme style to an axes object."""
    ax.set_facecolor(COLOR_PLOT_BG)
    ax.set_title(title, color=COLOR_WHITE, fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel(xlabel, color=COLOR_TEXT, fontsize=10)
    ax.set_ylabel(ylabel, color=COLOR_TEXT, fontsize=10)
    ax.tick_params(colors=COLOR_TEXT, labelsize=9)
    for spine in ax.spines.values():
        spine.set_color(COLOR_GRID)
    ax.grid(axis="y", color=COLOR_GRID, linewidth=0.5, alpha=0.5)


def save_figure(fig, filename):
    """Save a figure to the output directory."""
    path = os.path.join(OUTPUT_DIR, filename)
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.close(fig)
    print(f"  ✅  Saved: {path}")


# ============================================================
# MEASUREMENT FUNCTIONS
# ============================================================
def measure_direct():
    """Scenario 1 – Baseline: invoke a subprocess with hardcoded env vars."""
    start = time.perf_counter()
    subprocess.run(
        ["python", "-c", "import os; pass"],
        env={"API_KEY": "hardcoded_secret_value"},
        capture_output=True,
        shell=True,
    )
    return (time.perf_counter() - start) * 1000  # ms


def measure_wrapper():
    """Scenario 2 – MCP Secret Wrapper: invoke via npx wrapper."""
    start = time.perf_counter()
    subprocess.run(
        [
            "npx", "-y", WRAPPER_PACKAGE,
            "--vault-type", "aws",
            "API_KEY=mock_secret",
            "--", "python", "-c", "import os; pass",
        ],
        capture_output=True,
        shell=True,
    )
    return (time.perf_counter() - start) * 1000  # ms


# ============================================================
# RUN THE EXPERIMENT
# ============================================================
os.makedirs(OUTPUT_DIR, exist_ok=True)

print("=" * 62)
print("  LATENCY EXPERIMENT")
print("  Hardcoded Credentials  vs  MCP Secret Wrapper (Astrix)")
print(f"  Config: {ROUNDS} rounds × {ITERATIONS} iterations per method")
print(f"  Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 62)

all_direct: list[list[float]] = []
all_wrapper: list[list[float]] = []

for r in range(1, ROUNDS + 1):
    print(f"\n▶ Round {r}/{ROUNDS}")

    round_direct = []
    round_wrapper = []

    for i in range(ITERATIONS):
        d = measure_direct()
        w = measure_wrapper()
        round_direct.append(d)
        round_wrapper.append(w)

        bar_d = "█" * max(1, int(d / 20))
        bar_w = "█" * min(50, max(1, int(w / 20)))
        print(f"  [{i+1:>2}/{ITERATIONS}]  Direct: {d:>8.2f} ms  {bar_d}")
        print(f"           Wrapper: {w:>8.2f} ms  {bar_w}")

    all_direct.append(round_direct)
    all_wrapper.append(round_wrapper)

    mean_d = statistics.mean(round_direct)
    mean_w = statistics.mean(round_wrapper)
    print(f"  ── Round {r}: Direct={mean_d:.2f} ms | Wrapper={mean_w:.2f} ms | Overhead=+{mean_w - mean_d:.2f} ms")


# ============================================================
# COMPUTE STATISTICS
# ============================================================
flat_direct  = [t for rnd in all_direct  for t in rnd]
flat_wrapper = [t for rnd in all_wrapper for t in rnd]

total_measurements = len(flat_direct)

stats = {}
for label, data in [("Direct (Baseline)", flat_direct), ("MCP Wrapper", flat_wrapper)]:
    stats[label] = {
        "Mean":    statistics.mean(data),
        "Median":  statistics.median(data),
        "Std Dev": statistics.stdev(data) if len(data) > 1 else 0.0,
        "Min":     min(data),
        "Max":     max(data),
    }

overhead = stats["MCP Wrapper"]["Mean"] - stats["Direct (Baseline)"]["Mean"]
factor   = stats["MCP Wrapper"]["Mean"] / stats["Direct (Baseline)"]["Mean"] if stats["Direct (Baseline)"]["Mean"] > 0 else 0

# Console summary
print("\n" + "=" * 62)
print("  RESULTS")
print("=" * 62)
header = f"  {'Metric':<14} {'Direct (ms)':>14} {'Wrapper (ms)':>14}"
print(header)
print("  " + "─" * 44)
for key in ["Mean", "Median", "Std Dev", "Min", "Max"]:
    print(f"  {key:<14} {stats['Direct (Baseline)'][key]:>14.2f} {stats['MCP Wrapper'][key]:>14.2f}")
print("  " + "─" * 44)
print(f"  {'Overhead':<14} {'+' + f'{overhead:.2f}':>14} ms")
print(f"  {'Factor':<14} {f'{factor:.1f}×':>14} slower")
print("=" * 62)


# ============================================================
# CHART 1 – Latency per iteration (grouped bar)
# ============================================================
print("\nGenerating charts...")

fig1, ax1 = plt.subplots(figsize=(12, 5), facecolor=COLOR_BG)
style_axes(ax1, "Latency per Iteration (All Rounds)", xlabel="Iteration #", ylabel="Time (ms)")

x = np.arange(total_measurements)
width = 0.38
ax1.bar(x - width / 2, flat_direct,  width, color=COLOR_DIRECT,  label="Direct (Hardcoded)", alpha=0.85, edgecolor="none")
ax1.bar(x + width / 2, flat_wrapper, width, color=COLOR_WRAPPER, label="MCP Wrapper",         alpha=0.85, edgecolor="none")

# Draw round separators
for r in range(1, ROUNDS):
    ax1.axvline(x=r * ITERATIONS - 0.5, color=COLOR_GRID, linewidth=1, linestyle="--", alpha=0.6)
    ax1.text(r * ITERATIONS - 0.5, ax1.get_ylim()[1] * 0.97, f" Round {r+1}",
             color=COLOR_TEXT, fontsize=8, alpha=0.7, va="top")

ax1.set_xticks(np.arange(0, total_measurements, max(1, total_measurements // 10)))
ax1.legend(facecolor=COLOR_PLOT_BG, edgecolor=COLOR_GRID, labelcolor=COLOR_TEXT, fontsize=9, loc="upper left")
fig1.tight_layout()
save_figure(fig1, "latency_per_iteration.png")


# ============================================================
# CHART 2 – Latency distribution (box plot)
# ============================================================
fig2, ax2 = plt.subplots(figsize=(7, 5), facecolor=COLOR_BG)
style_axes(ax2, "Latency Distribution", ylabel="Time (ms)")

bp = ax2.boxplot(
    [flat_direct, flat_wrapper],
    labels=["Direct (Hardcoded)", "MCP Wrapper"],
    patch_artist=True,
    widths=0.5,
    medianprops=dict(color=COLOR_WHITE, linewidth=2),
    whiskerprops=dict(color=COLOR_TEXT),
    capprops=dict(color=COLOR_TEXT),
    flierprops=dict(markerfacecolor=COLOR_TEXT, marker="o", markersize=4, alpha=0.6),
)
bp["boxes"][0].set(facecolor=COLOR_DIRECT, alpha=0.7)
bp["boxes"][1].set(facecolor=COLOR_WRAPPER, alpha=0.7)

# Annotate medians
for i, data in enumerate([flat_direct, flat_wrapper]):
    median = statistics.median(data)
    ax2.text(i + 1, median, f" {median:.1f} ms", color=COLOR_WHITE, fontsize=9,
             fontweight="bold", va="center", ha="left")

fig2.tight_layout()
save_figure(fig2, "latency_distribution.png")


# ============================================================
# CHART 3 – Mean latency per round (line chart)
# ============================================================
fig3, ax3 = plt.subplots(figsize=(9, 5), facecolor=COLOR_BG)
style_axes(ax3, "Mean Latency per Round", xlabel="Round", ylabel="Mean Time (ms)")

round_means_d = [statistics.mean(r) for r in all_direct]
round_means_w = [statistics.mean(r) for r in all_wrapper]
rounds_x = list(range(1, ROUNDS + 1))

ax3.plot(rounds_x, round_means_d, "o-", color=COLOR_DIRECT,  linewidth=2.5, markersize=9,
         label="Direct (Hardcoded)", zorder=3)
ax3.plot(rounds_x, round_means_w, "s-", color=COLOR_WRAPPER, linewidth=2.5, markersize=9,
         label="MCP Wrapper", zorder=3)

# Shade the overhead area
ax3.fill_between(rounds_x, round_means_d, round_means_w, alpha=0.10, color=COLOR_WRAPPER, label="Overhead")

# Annotate each point
for i, (d, w) in enumerate(zip(round_means_d, round_means_w)):
    ax3.annotate(f"{d:.1f}", (rounds_x[i], d), textcoords="offset points", xytext=(0, -16),
                 color=COLOR_DIRECT, fontsize=8, ha="center", fontweight="bold")
    ax3.annotate(f"{w:.1f}", (rounds_x[i], w), textcoords="offset points", xytext=(0, 10),
                 color=COLOR_WRAPPER, fontsize=8, ha="center", fontweight="bold")

ax3.set_xticks(rounds_x)
ax3.legend(facecolor=COLOR_PLOT_BG, edgecolor=COLOR_GRID, labelcolor=COLOR_TEXT, fontsize=9)
fig3.tight_layout()
save_figure(fig3, "latency_per_round.png")


# ============================================================
# CHART 4 – Summary statistics table
# ============================================================
fig4, ax4 = plt.subplots(figsize=(8, 4.5), facecolor=COLOR_BG)
ax4.set_facecolor(COLOR_BG)
ax4.axis("off")
ax4.set_title("Summary Statistics", color=COLOR_WHITE, fontsize=14, fontweight="bold", pad=16)

table_data = [
    ["", "Direct (Hardcoded)", "MCP Wrapper"],
    ["Mean",    f"{stats['Direct (Baseline)']['Mean']:.2f} ms",    f"{stats['MCP Wrapper']['Mean']:.2f} ms"],
    ["Median",  f"{stats['Direct (Baseline)']['Median']:.2f} ms",  f"{stats['MCP Wrapper']['Median']:.2f} ms"],
    ["Std Dev", f"{stats['Direct (Baseline)']['Std Dev']:.2f} ms", f"{stats['MCP Wrapper']['Std Dev']:.2f} ms"],
    ["Min",     f"{stats['Direct (Baseline)']['Min']:.2f} ms",     f"{stats['MCP Wrapper']['Min']:.2f} ms"],
    ["Max",     f"{stats['Direct (Baseline)']['Max']:.2f} ms",     f"{stats['MCP Wrapper']['Max']:.2f} ms"],
    ["", "", ""],
    ["Overhead", f"+{overhead:.2f} ms", ""],
    ["Factor",   f"{factor:.1f}× slower", ""],
]

table = ax4.table(
    cellText=table_data,
    cellLoc="center",
    loc="center",
    bbox=[0.05, 0.02, 0.9, 0.92],
)
table.auto_set_font_size(False)
table.set_fontsize(11)

for (row, col), cell in table.get_celld().items():
    cell.set_edgecolor(COLOR_GRID)
    cell.set_text_props(color=COLOR_TEXT)
    cell.set_height(0.105)

    if row == 0:
        # Header row
        cell.set_facecolor("#21262d")
        cell.set_text_props(color=COLOR_WHITE, fontweight="bold", fontsize=11)
    elif row == 6:
        # Separator row
        cell.set_facecolor(COLOR_BG)
        cell.set_edgecolor(COLOR_BG)
    elif row >= 7:
        # Highlight rows (overhead + factor)
        cell.set_facecolor("#1c2430")
        cell.set_text_props(color=COLOR_DIRECT, fontweight="bold", fontsize=11)
    else:
        cell.set_facecolor(COLOR_PLOT_BG)

fig4.tight_layout()
save_figure(fig4, "summary_table.png")


# ============================================================
# DONE
# ============================================================
print(f"\n{'=' * 62}")
print(f"  All charts saved to ./{OUTPUT_DIR}/")
print(f"  Total measurements: {total_measurements} per method ({ROUNDS} rounds × {ITERATIONS} iterations)")
print(f"{'=' * 62}")