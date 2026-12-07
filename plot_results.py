from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import PercentFormatter


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "figures"
OUTPUT.mkdir(exist_ok=True)

results = pd.read_csv(ROOT / "query_results.csv")
positions = ["head", "middle", "tail", "random"]
labels = {
    "head": "Start",
    "middle": "Middle",
    "tail": "End",
    "random": "Random",
}
colors = {
    "head": "#BC5A2C",
    "middle": "#2867A0",
    "tail": "#7854A3",
    "random": "#087F6A",
}

means = (
    results.groupby(["position", "missing_percent"])["recall_at_5"]
    .mean()
    .unstack("missing_percent")
    .reindex(positions)
    .sort_index(axis=1)
)
rates = means.columns.tolist()

plt.rcParams.update({
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titleweight": "bold",
})


def save_figure(fig, filename):
    path = OUTPUT / filename
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {path.name}")


def format_recall_axis(ax):
    ax.set_xlabel("Observations removed")
    ax.set_ylabel("Mean Recall@5")
    ax.set_xticks(rates, [f"{rate}%" for rate in rates])
    ax.set_ylim(0, 1.03)
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=1))
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)


# 1. Overall trends across missing positions and rates.
fig, ax = plt.subplots(figsize=(8.5, 5))
for position, marker in zip(positions, ["s", "^", "D", "o"]):
    ax.plot(
        rates, means.loc[position], marker=marker, linewidth=2.3,
        color=colors[position], label=labels[position],
    )
format_recall_axis(ax)
ax.set_title("Random deletion preserves more DTW neighbors")
ax.legend(title="Deletion pattern", frameon=False)
save_figure(fig, "01_recall_trends.png")


# 2. Exact mean recall for each experimental condition.
fig, ax = plt.subplots(figsize=(7.6, 4.2))
image = ax.imshow(means.to_numpy(), cmap="Blues", vmin=0, vmax=1, aspect="auto")
for row, position in enumerate(positions):
    for col, rate in enumerate(rates):
        value = means.loc[position, rate]
        ax.text(
            col, row, f"{value:.1%}", ha="center", va="center",
            color="white" if value >= 0.65 else "#152238",
            fontweight="bold",
        )
ax.set_xticks(range(len(rates)), [f"{rate}%" for rate in rates])
ax.set_yticks(range(len(positions)), [labels[p] for p in positions])
ax.set_xlabel("Observations removed")
ax.set_title("Mean Recall@5 by deletion pattern")
fig.colorbar(image, ax=ax, format=PercentFormatter(xmax=1))
save_figure(fig, "02_recall_heatmap.png")


# 3. Distribution of recovered neighbor counts at 50% missingness.
half = results[results["missing_percent"] == 50]
distribution = (
    pd.crosstab(half["position"], half["matched_count"], normalize="index")
    .reindex(index=positions, columns=range(6), fill_value=0)
)

fig, ax = plt.subplots(figsize=(9, 4.8))
left = [0.0] * len(positions)
for count, shade in enumerate(plt.cm.viridis([0.04, 0.22, 0.40, 0.58, 0.76, 0.94])):
    width = distribution[count].to_numpy()
    ax.barh(
        [labels[p] for p in positions], width, left=left,
        color=shade, label=str(count),
    )
    left = left + width
ax.invert_yaxis()
ax.set_xlim(0, 1)
ax.xaxis.set_major_formatter(PercentFormatter(xmax=1))
ax.set_xlabel("Share of queries")
ax.set_title("How many neighbors are recovered after removing 50%?")
ax.legend(
    title="Reference neighbors recovered", ncol=6, frameon=False,
    loc="upper center", bbox_to_anchor=(0.5, -0.18),
)
save_figure(fig, "03_recovered_neighbors_50pct.png")


# 4. Each dot is the mean across patients for one random repeat.
random_runs = (
    results[results["position"] == "random"]
    .groupby(["missing_percent", "repeat"])["recall_at_5"]
    .mean()
    .reset_index()
)

fig, ax = plt.subplots(figsize=(8.3, 4.8))
for rate, group in random_runs.groupby("missing_percent"):
    values = group["recall_at_5"].tolist()
    offsets = [(i - (len(values) - 1) / 2) * 0.7 for i in range(len(values))]
    ax.scatter(
        [rate + offset for offset in offsets], values,
        color=colors["random"], alpha=0.65, s=38, zorder=3,
    )
ax.plot(
    rates, means.loc["random"], color="#182438", linewidth=1.8,
    marker="D", label="Mean across repeats",
)
format_recall_axis(ax)
ax.set_title("Recall@5 across five random deletion repeats")
ax.legend(frameon=False)
save_figure(fig, "04_random_repeat_variability.png")


# 5. Compare ranked neighbor lists for one query patient.
example = (
    half[(half["query_id"] == "P001") & (half["repeat"] == 1)]
    .set_index("position")
    .reindex(positions)
)
reference = example.iloc[0]["reference_top5"].split(" | ")
reference_set = set(reference)

table_rows = [["Complete reference", *reference, "—"]]
cell_colors = [["#E8EDF4"] * 7]
for position, row in example.iterrows():
    retrieved = row["retrieved_top5"].split(" | ")
    label = "Random (repeat 1)" if position == "random" else labels[position]
    table_rows.append([label, *retrieved, f"{row['recall_at_5']:.0%}"])
    cell_colors.append([
        "white",
        *["#CDEFE0" if patient in reference_set else "#F1F3F6"
          for patient in retrieved],
        "white",
    ])

fig, ax = plt.subplots(figsize=(10, 3.5))
ax.axis("off")
ax.set_title("P001: Top-5 neighbors after removing 50% of observations", pad=12)
table = ax.table(
    cellText=table_rows,
    cellColours=cell_colors,
    colLabels=["Query condition", "Rank 1", "Rank 2", "Rank 3",
               "Rank 4", "Rank 5", "Recall@5"],
    colWidths=[0.24, 0.12, 0.12, 0.12, 0.12, 0.12, 0.16],
    cellLoc="center",
    bbox=[0, 0.13, 1, 0.82],
)
table.auto_set_font_size(False)
table.set_fontsize(10)
for (row, col), cell in table.get_celld().items():
    cell.set_edgecolor("white")
    if row == 0:
        cell.set_facecolor("#182438")
        cell.set_text_props(color="white", weight="bold")
ax.text(
    0, 0.03, "Green = patient also appears in the complete reference top five.",
    transform=ax.transAxes, color="#425466", fontsize=10,
)
save_figure(fig, "05_p001_neighbor_lists.png")