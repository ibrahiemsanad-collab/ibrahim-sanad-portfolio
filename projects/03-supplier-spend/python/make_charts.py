"""Charts and the one-page dashboard for project 3, built from the query outputs.

Run: python3 python/make_charts.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parent.parent
CHARTS = ROOT / "charts"
DASH = ROOT / "dashboard"
OUT = ROOT / "outputs"

INK = "#251f21"
INK2 = "#6b6366"
TEAL = "#2f7f74"
TEAL_L = "#9fbdb6"
SAND = "#f6f2ef"
RULE = "#e3dedb"
RED = "#c0564f"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.edgecolor": RULE,
    "axes.labelcolor": INK2,
    "axes.titlecolor": INK,
    "xtick.color": INK2,
    "ytick.color": INK2,
    "axes.grid": True,
    "grid.color": RULE,
    "grid.linewidth": 0.8,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})

money = FuncFormatter(lambda v, _: "0" if v == 0 else (f"${v/1e6:,.1f}M" if v >= 1e6 else f"${v/1e3:,.0f}k"))


def load() -> dict[str, pd.DataFrame]:
    files = {
        "pareto": "01_vendor_pareto.csv",
        "conc": "02_concentration.csv",
        "price": "03_price_spread.csv",
        "lead": "04_lead_time.csv",
        "category": "05_category_mix.csv",
        "single": "06_single_source.csv",
        "kpis": "07_kpis.csv",
        "quality": "08_quality.csv",
    }
    return {k: pd.read_csv(OUT / v) for k, v in files.items()}


def chart_pareto(pareto: pd.DataFrame) -> Path:
    d = pareto.head(20).copy()
    fig, ax = plt.subplots(figsize=(10, 4.8), dpi=160)
    x = range(len(d))
    ax.bar(x, d["spend"], color=TEAL, width=0.68)
    ax.yaxis.set_major_formatter(money)
    ax.set_xticks(list(x))
    ax.set_xticklabels(d["vendor"], rotation=42, ha="right", fontsize=8)
    ax.set_ylabel("spend")
    ax2 = ax.twinx()
    ax2.plot(list(x), d["cumulative_pct"], color=INK, marker="o", markersize=4, linewidth=2)
    ax2.axhline(80, color=RED, linestyle="--", linewidth=1.3)
    ax2.annotate("80% of spend", (len(d) - 0.5, 80), xytext=(0, 6), textcoords="offset points",
                 ha="right", color=RED, fontsize=9)
    ax2.set_ylim(0, 100)
    ax2.set_yticks([0, 25, 50, 75, 100])
    ax2.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax2.grid(False)
    ax.set_title("Supplier Pareto: no single supplier dominates", loc="left", pad=14)
    ax.spines[["top", "right"]].set_visible(False)
    ax2.spines[["top", "left"]].set_visible(False)
    fig.tight_layout()
    out = CHARTS / "01_pareto.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_price(price: pd.DataFrame) -> Path:
    d = price[price["approved_vendors"] > 1].nlargest(12, "gap_to_cheapest").iloc[::-1]
    fig, ax = plt.subplots(figsize=(9.6, 4.6), dpi=160)
    ax.barh(d["product"], d["gap_to_cheapest"], color=TEAL_L, height=0.66)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v/1e3:,.0f}k"))
    for y, (gap, spread, paid, cheap) in enumerate(
        zip(d["gap_to_cheapest"], d["spread_pct"], d["avg_price_paid"], d["cheapest_price"])
    ):
        ax.annotate(f"${gap:,.0f}  ({spread:.0f}% spread)", (gap, y), xytext=(6, 0),
                    textcoords="offset points", va="center", fontsize=8.5, color=INK)
    ax.set_title("Price gap: what the same part costs across its approved suppliers", loc="left", pad=14)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlim(0, d["gap_to_cheapest"].max() * 1.35)
    ax.tick_params(axis="y", labelsize=8.5)
    fig.tight_layout()
    out = CHARTS / "02_price_gap.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_lead(lead: pd.DataFrame) -> Path:
    d = lead.head(15).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9.6, 4.6), dpi=160)
    ax.barh(d["vendor"], d["master_lead_days"], color=TEAL, height=0.64, label="vendor master lead time")
    ax.barh(d["vendor"], d["actual_ship_days"], color=INK, height=0.28, label="actual days to ship")
    ax.set_xlim(0, 25)
    for y, (m, a) in enumerate(zip(d["master_lead_days"], d["actual_ship_days"])):
        ax.annotate(f"{m:.0f}d promised / {a:.0f}d actual", (max(m, a), y), xytext=(6, 0),
                    textcoords="offset points", va="center", fontsize=8.5, color=INK)
    ax.set_title("Lead time: the vendor master over-states every supplier", loc="left", pad=14)
    ax.legend(frameon=False, loc="lower right", fontsize=8.5)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(axis="y", labelsize=8.5)
    fig.tight_layout()
    out = CHARTS / "03_lead_time.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_category(category: pd.DataFrame) -> Path:
    cat = category.groupby("part_family", as_index=False)["spend"].sum().sort_values("spend")
    fig, ax = plt.subplots(figsize=(9, 3.2), dpi=160)
    bars = ax.barh(cat["part_family"], cat["spend"], color=[TEAL_L] * (len(cat) - 1) + [TEAL])
    ax.xaxis.set_major_formatter(money)
    total = cat["spend"].sum()
    for bar, v in zip(bars, cat["spend"]):
        ax.annotate(f"{100*v/total:.1f}%", (bar.get_width(), bar.get_y() + bar.get_height() / 2),
                    xytext=(6, 0), textcoords="offset points", va="center", fontsize=9, color=INK)
    ax.set_title("What the money buys: five part families are 87% of spend", loc="left", pad=12)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlim(0, cat["spend"].max() * 1.14)
    fig.tight_layout()
    out = CHARTS / "04_category_mix.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def dashboard(data: dict[str, pd.DataFrame]) -> Path:
    k = data["kpis"].iloc[0]
    pareto = data["pareto"]
    price = data["price"]
    lead = data["lead"]

    fig = plt.figure(figsize=(16, 10), dpi=110)
    fig.patch.set_facecolor("white")

    fig.text(0.035, 0.955, "AdventureWorks — supplier spend and concentration", fontsize=24, color=INK, weight="bold")
    fig.text(0.035, 0.925,
             "3,689 complete purchase orders · 8,169 lines · spend is line totals, complete orders only · "
             "prices are last receipt cost",
             fontsize=11, color=INK2)
    fig.text(0.035, 0.888,
             f"No supplier dominates: the largest is {k['top1_pct']:.1f}% of spend, and it takes "
             f"{int(k['suppliers_to_80pct'])} suppliers to reach 80%. Dependency is per part: "
             f"{k['single_source_pct']:.0f}% of spend is single-sourced.",
             fontsize=11, color=TEAL, weight="bold")

    cards = [
        ("Spend", f"${k['spend']/1e6:.2f}M"),
        ("Suppliers", f"{int(k['suppliers'])}"),
        ("Suppliers to 80%", f"{int(k['suppliers_to_80pct'])}"),
        ("Top 5 share", f"{k['top5_pct']:.1f}%"),
        ("Single-sourced", f"{k['single_source_pct']:.0f}%"),
    ]
    left, width = 0.035, 0.176
    for i, (label, value) in enumerate(cards):
        ax = fig.add_axes([left + i * (width + 0.012), 0.775, width, 0.105])
        ax.set_facecolor(SAND)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.text(0.06, 0.66, label, fontsize=11, color=INK2, transform=ax.transAxes)
        ax.text(0.06, 0.22, value, fontsize=21, color=INK, weight="bold", transform=ax.transAxes)

    # Pareto
    ax1 = fig.add_axes([0.075, 0.40, 0.40, 0.32])
    d = pareto.head(15)
    x = range(len(d))
    ax1.bar(x, d["spend"], color=TEAL, width=0.7)
    ax1.yaxis.set_major_formatter(money)
    ax1.set_xticks(list(x))
    ax1.set_xticklabels([str(i + 1) for i in range(len(d))], fontsize=8)
    ax1.set_xlabel("supplier rank (largest first)", fontsize=9)
    ax1b = ax1.twinx()
    ax1b.plot(list(x), d["cumulative_pct"], color=INK, marker="o", markersize=3.5, linewidth=1.8)
    ax1b.axhline(80, color=RED, linestyle="--", linewidth=1.1)
    ax1b.set_ylim(0, 100)
    ax1b.set_yticks([0, 50, 100])
    ax1b.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax1b.tick_params(labelsize=8.5)
    ax1b.grid(False)
    ax1b.spines[["top", "left"]].set_visible(False)
    ax1.set_title("Top 15 suppliers and the cumulative share", loc="left", color=INK, fontsize=13, pad=10)
    ax1.spines[["top", "right"]].set_visible(False)

    # Price gap
    ax2 = fig.add_axes([0.575, 0.40, 0.395, 0.32])
    p = price[price["approved_vendors"] > 1].nlargest(10, "gap_to_cheapest").iloc[::-1]
    ax2.barh(p["product"], p["gap_to_cheapest"], color=TEAL_L, height=0.66)
    ax2.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v/1e3:,.0f}k"))
    ax2.tick_params(axis="y", labelsize=8)
    ax2.set_title("Largest price gaps against the cheapest approved supplier", loc="left",
                  color=INK, fontsize=13, pad=10)
    ax2.spines[["top", "right"]].set_visible(False)

    # Table: top vendors
    ax3 = fig.add_axes([0.035, 0.045, 0.93, 0.26])
    ax3.axis("off")
    lead_by_vendor = lead.set_index("vendor")
    rows = []
    for _, r in pareto.head(8).iterrows():
        lt = lead_by_vendor.loc[r["vendor"]] if r["vendor"] in lead_by_vendor.index else None
        rows.append([
            r["vendor"],
            f"${r['spend']:,.0f}",
            f"{r['share_pct']:.1f}%",
            f"{r['cumulative_pct']:.1f}%",
            f"{int(r['orders'])}",
            f"{int(r['products'])}",
            f"{lt['master_lead_days']:.0f} days" if lt is not None else "",
            f"{r['rejected_pct']:.2f}%",
        ])
    table = ax3.table(
        cellText=rows,
        colLabels=["Supplier", "Spend", "Share", "Cumulative", "Orders", "Parts",
                   "Lead time", "Rejected"],
        loc="upper left", cellLoc="right", colLoc="right",
        colWidths=[0.27, 0.13, 0.08, 0.11, 0.08, 0.07, 0.11, 0.10],
    )
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 1.5)
    for (row, col), cell in table.get_celld().items():
        cell.set_edgecolor(RULE)
        if row == 0:
            cell.set_text_props(color=INK2, weight="bold")
            cell.set_facecolor("white")
        else:
            cell.set_facecolor("white" if row % 2 else "#fbfaf9")
    ax3.set_title("Top eight suppliers", loc="left", color=INK, fontsize=13, pad=4)

    fig.text(0.035, 0.012,
             "Source: AdventureWorks OLTP (Microsoft sample database), CSV export, MIT licence. "
             "Every figure computed from the cleaned tables; see outputs/ for the query results.",
             fontsize=9, color=INK2)

    out = DASH / "dashboard.png"
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    return out


def main() -> None:
    CHARTS.mkdir(exist_ok=True)
    DASH.mkdir(exist_ok=True)
    data = load()
    print(chart_pareto(data["pareto"]))
    print(chart_price(data["price"]))
    print(chart_lead(data["lead"]))
    print(chart_category(data["category"]))
    print(dashboard(data))


if __name__ == "__main__":
    main()
