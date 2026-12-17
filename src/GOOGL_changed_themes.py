from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from wordcloud import WordCloud

# ============================================================
# 1. INPUT
# ============================================================
# Every number comes from files written by
# G15460781_MaxwellTranDangMinhDac_Project.py. Run that script first.

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "charts"
OUTPUT_DIR.mkdir(exist_ok=True)

input_files = {
    "changed": "GOOGL_changed_themes.csv",
    "similarity": "GOOGL_similarity_all.csv",
    "theme_centers": "GOOGL_theme_centers.csv",
    "topic_shares": "GOOGL_topic_shares.csv",
    "status_counts": "GOOGL_status_counts.csv",
    "sensitivity_counts": "GOOGL_sensitivity_counts.csv",
}
missing = [name for name in input_files.values() if not (PROCESSED_DIR / name).exists()]
if missing:
    raise SystemExit(
        "Missing in data/processed: " + ", ".join(missing)
        + ". Run src/G15460781_MaxwellTranDangMinhDac_Project.py first."
    )

changed = pd.read_csv(PROCESSED_DIR / input_files["changed"])
similarity = pd.read_csv(PROCESSED_DIR / input_files["similarity"])
theme_centers = pd.read_csv(PROCESSED_DIR / input_files["theme_centers"])
topic_shares = pd.read_csv(PROCESSED_DIR / input_files["topic_shares"], index_col="Year")
status_counts = pd.read_csv(PROCESSED_DIR / input_files["status_counts"], index_col="Year")
sensitivity_counts = pd.read_csv(
    PROCESSED_DIR / input_files["sensitivity_counts"], index_col="Year"
)
topic_shares.columns = topic_shares.columns.astype(int)

# File name of each figure, in the order of results sections 3.1 to 3.5.
# Change the numbers here if the report orders the figures differently.
FIGURE_FILES = {
    "topic_shares": "Figure_1_Topic_Shares",                 # Section 3.1
    "change_status": "Figure_2_Paragraph_Change_Status",     # Section 3.2
    "theme_heatmap": "Figure_3_Themes_of_Change",            # Section 3.3
    "theme_lines": "Figure_4_Theme_Lines",                   # Section 3.3
    "wordclouds": "Figure_5_Theme_Wordclouds",               # Section 3.4
    "wordcloud_ai": "Figure_5a_Wordcloud_Theme4_AI",         # slide version of 5(a)
    "wordcloud_legal": "Figure_5b_Wordcloud_Theme0_Legal",   # slide version of 5(b)
    "similarity_histogram": "Figure_6_Similarity_Histogram", # Section 3.5
    "threshold_sensitivity": "Figure_7_Threshold_Sensitivity",  # Section 3.5
}

# Provisional names: confirm by reading paragraphs in each cluster.
topic_names = {
    0: "Reporting structure",
    1: "Investments and valuation",
    2: "Revenue and business growth",
    3: "Business and regulatory risks",
    4: "Tax and financial controls",
    5: "Costs, cash flows and leases",
    6: "Shares and governance",
    7: "Foreign exchange and hedging",
}

theme_names = {
    0: "Legal, regulatory\nand privacy risks",
    1: "Tax and foreign\nexchange",
    2: "Revenue, expenses\nand performance",
    3: "Financial disclosures\nand capital allocation",
    4: "AI, products and\nbusiness development",
}

years = sensitivity_counts.index.tolist()   # 2022 to 2025

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def save_chart(fig, key):
    """Save a publication-quality image and a vector PDF."""
    filename = FIGURE_FILES[key]
    fig.savefig(
        OUTPUT_DIR / f"{filename}.png",
        dpi=300,
        bbox_inches="tight",
        facecolor="white",
    )
    fig.savefig(
        OUTPUT_DIR / f"{filename}.pdf",
        bbox_inches="tight",
        facecolor="white",
    )


# ============================================================
# 2. PROCESS
# ============================================================

status_counts = status_counts.reindex(
    index=years, columns=["Same", "Revised", "New"], fill_value=0
)
totals = status_counts.sum(axis=1)
status_percentages = status_counts.div(totals, axis=0) * 100

theme_counts = pd.crosstab(
    changed["Theme"], changed["Year"]
).reindex(
    index=list(theme_names),
    columns=years,
    fill_value=0,
)

sensitivity_rates = sensitivity_counts.div(totals, axis=0) * 100
sensitivity_rates.columns = [
    f"{'Baseline' if cutoffs == '0.50 / 0.90' else 'Cutoffs'}: {cutoffs}"
    for cutoffs in sensitivity_rates.columns
]

# Themes from largest to smallest (total changed paragraphs, FY2022 to FY2025).
theme_order = theme_counts.sum(axis=1).sort_values(ascending=False).index.tolist()
theme_colors = {4: "#0072B2", 0: "#D55E00", 3: "#009E73", 2: "#6A3D9A", 1: "#CC79A7"}
theme_markers = {4: "o", 0: "s", 3: "^", 2: "D", 1: "v"}


def plain_name(theme):
    return theme_names[theme].replace("\n", " ")


# ============================================================
# 3. OUTPUT
# ============================================================

# FIGURE 1: Topic shares across the five reports
# A heatmap makes small changes easier to compare than eight lines.
fig, ax = plt.subplots(figsize=(8, 5))

values = topic_shares.T.to_numpy()
vmax = max(40, np.ceil(values.max() / 10) * 10)

heatmap = ax.imshow(
    values,
    cmap="Blues",
    aspect="auto",
    vmin=0,
    vmax=vmax,
)

ax.set_xticks(range(len(topic_shares.index)))
ax.set_xticklabels(topic_shares.index)
ax.set_yticks(range(len(topic_shares.columns)))
ax.set_yticklabels([topic_names.get(t, f"Topic {t}") for t in topic_shares.columns])
ax.set_xlabel("Fiscal year")

for row in range(values.shape[0]):
    for col in range(values.shape[1]):
        value = values[row, col]
        ax.text(
            col, row, f"{value:.1f}",
            ha="center", va="center",
            color="white" if value >= vmax * 0.55 else "black",
        )

fig.colorbar(
    heatmap, ax=ax, label="Share of extracted paragraphs (%)"
)

fig.tight_layout()
save_chart(fig, "topic_shares")


# FIGURE 2: Same, Revised and New paragraph shares
fig, ax = plt.subplots(figsize=(6.5, 4.5))

colors = {
    "Same": "#B8C2CC",
    "Revised": "#377EB8",
    "New": "#E69F00",
}

bottom = pd.Series(0.0, index=years)

for status in ["Same", "Revised", "New"]:
    heights = status_percentages[status]

    bars = ax.bar(
        [str(year) for year in years],
        heights,
        bottom=bottom,
        label=status,
        color=colors[status],
        width=0.6,
    )

    ax.bar_label(
        bars,
        labels=[f"{value:.1f}%" for value in heights],
        label_type="center",
        fontsize=9,
        color="white" if status == "Revised" else "black",
    )

    bottom = bottom + heights

ax.set_xlabel("Fiscal year")
ax.set_ylabel("Share of extracted paragraphs (%)")
ax.set_ylim(0, 100)
ax.legend(
    loc="lower center",
    bbox_to_anchor=(0.5, 1.01),
    ncol=3,
    frameon=False,
)

fig.tight_layout()
save_chart(fig, "change_status")


# FIGURE 3: Themes of changed paragraphs (heatmap)
fig, ax = plt.subplots(figsize=(8, 4.8))

values = theme_counts.to_numpy()

heatmap = ax.imshow(
    values,
    cmap="YlGnBu",
    aspect="auto",
    vmin=0,
    vmax=max(1, values.max()),
)

ax.set_xticks(range(len(years)))
ax.set_xticklabels(years)
ax.set_yticks(range(len(theme_names)))
ax.set_yticklabels([theme_names[i] for i in theme_names])
ax.set_xlabel("Fiscal year")

for row in range(values.shape[0]):
    for col in range(values.shape[1]):
        value = values[row, col]
        ax.text(
            col, row, str(value),
            ha="center", va="center",
            color="white" if value > values.max() * 0.6 else "black",
        )

fig.colorbar(
    heatmap, ax=ax, label="Number of changed paragraphs"
)

fig.tight_layout()
save_chart(fig, "theme_heatmap")


# FIGURE 4: Changed paragraphs by theme (line chart)
fig, ax = plt.subplots(figsize=(6.5, 4.2))

for theme in theme_order:
    ax.plot(
        years,
        theme_counts.loc[theme, years],
        label=plain_name(theme),
        color=theme_colors[theme],
        marker=theme_markers[theme],
        linewidth=2,
    )

ax.set_xticks(years)
ax.set_xlabel("Fiscal year")
ax.set_ylabel("Number of changed paragraphs")
ax.set_ylim(0, None)
ax.grid(axis="y", alpha=0.25)
ax.legend(
    loc="upper center",
    bbox_to_anchor=(0.5, -0.18),
    ncol=2,
    frameon=False,
    fontsize=9,
)

fig.tight_layout()
save_chart(fig, "theme_lines")


# FIGURE 5: Word clouds of two themes (term weights at each theme's cluster center)
def theme_cloud(theme, max_words):
    weights = {
        term: weight
        for term, weight in zip(theme_centers.columns, theme_centers.iloc[theme])
        if weight > 0
    }
    return WordCloud(
        width=1300,
        height=600,
        background_color="white",
        max_words=max_words,
        random_state=0,
        prefer_horizontal=1.0,
        color_func=lambda *args, **kwargs: theme_colors[theme],
    ).generate_from_frequencies(weights)


# Both themes in one figure, for the report.
fig, axes = plt.subplots(1, 2, figsize=(6.5, 2.6))
for ax, theme, panel in zip(axes, [4, 0], ["(a)", "(b)"]):
    ax.imshow(theme_cloud(theme, 40), interpolation="bilinear")
    ax.axis("off")
    ax.set_title(f"{panel} Theme {theme}: {plain_name(theme)}", fontsize=8)

fig.tight_layout()
save_chart(fig, "wordclouds")

# One picture per theme, for the theme slides.
for theme, key in [(4, "wordcloud_ai"), (0, "wordcloud_legal")]:
    fig, ax = plt.subplots(figsize=(6.5, 3))
    ax.imshow(theme_cloud(theme, 50), interpolation="bilinear")
    ax.axis("off")
    fig.tight_layout()
    save_chart(fig, key)


# FIGURE 6: Where the two cutoffs fall in the similarity distribution
fig, ax = plt.subplots(figsize=(6.5, 3.5))

ax.hist(
    similarity["Best_Similarity"].dropna(),
    bins=40,
    range=(0, 1),
    color="#377EB8",
    edgecolor="white",
    linewidth=0.4,
)

for cutoff in (0.5, 0.9):
    ax.axvline(cutoff, color="#D55E00", linestyle="--", linewidth=1.5)
    ax.annotate(
        f"Cutoff {cutoff:.2f}",
        xy=(cutoff, 1),
        xycoords=("data", "axes fraction"),
        xytext=(-4, -4),
        textcoords="offset points",
        ha="right",
        va="top",
        fontsize=9,
    )

ax.set_xlim(0, 1)
ax.set_xlabel("Best similarity to the previous year's report")
ax.set_ylabel("Number of paragraphs")
ax.grid(axis="y", alpha=0.25)

fig.tight_layout()
save_chart(fig, "similarity_histogram")


# FIGURE 7: Sensitivity to similarity thresholds (Revised cutoff / Same cutoff)
fig, ax = plt.subplots(figsize=(6.5, 4.5))

line_colors = ["#009E73", "#0072B2", "#D55E00"]
markers = ["s", "o", "^"]

for label, color, marker in zip(
    sensitivity_rates.columns, line_colors, markers
):
    rates = sensitivity_rates[label]

    ax.plot(
        years,
        rates,
        label=label,
        color=color,
        marker=marker,
        linewidth=2,
    )

    for year, value in rates.items():
        ax.annotate(
            f"{value:.1f}%",
            (year, value),
            xytext=(0, 7),
            textcoords="offset points",
            ha="center",
            fontsize=8,
        )

ax.set_xticks(years)
ax.set_xlabel("Fiscal year")
ax.set_ylabel("Changed paragraphs (%)")
ax.set_ylim(0, max(55, sensitivity_rates.to_numpy().max() + 8))
ax.grid(axis="y", alpha=0.25)
ax.legend(
    loc="lower center",
    bbox_to_anchor=(0.5, 1.01),
    ncol=3,
    frameon=False,
    fontsize=8.5,
)

fig.tight_layout()
save_chart(fig, "threshold_sensitivity")

print(f"Charts saved to: {OUTPUT_DIR}")
plt.show()
