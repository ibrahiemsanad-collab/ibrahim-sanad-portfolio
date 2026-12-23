"""Charts and the one-page dashboard for project 2, built from the query outputs.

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
        "rep": "01_rep_performance.csv",
        "quarters": "02_quota_attainment.csv",
        "rep_att": "03_rep_attainment_summary.csv",
        "quarterly": "04_quarterly_attainment.csv",
        "territory": "05_territory_mix.csv",
        "product": "06_product_mix.csv",
        "kpis": "07_kpis.csv",
    }
    return {k: pd.read_csv(OUT / v) for k, v in files.items()}


def chart_rep_revenue(rep: pd.DataFrame) -> Path:
    d = rep.iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=160)
    colors = [TEAL if r <= 3 else TEAL_L for r in d["revenue_rank"]]
    bars = ax.barh(d["rep_name"], d["revenue"], color=colors, height=0.66)
    ax.xaxis.set_major_formatter(money)
    for bar, share in zip(bars, d["share_pct"]):
        ax.annotate(f"{share:.1f}%", (bar.get_width(), bar.get_y() + bar.get_height() / 2),
                    xytext=(6, 0), textcoords="offset points", va="center", fontsize=9, color=INK)
    ax.set_title("Revenue by rep: three reps carry 37% of the book", loc="left", pad=14)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlim(0, d["revenue"].max() * 1.12)
    fig.tight_layout()
    out = CHARTS / "01_rep_revenue.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_attainment(rep_att: pd.DataFrame) -> Path:
    d = rep_att[rep_att["periods"] >= 6].sort_values("attainment_pct")
    fig, ax = plt.subplots(figsize=(9, 5.0), dpi=160)
    colors = [TEAL if v >= 100 else INK2 for v in d["attainment_pct"]]
    ax.barh(d["rep_name"], d["attainment_pct"], color=colors, height=0.62)
    ax.axvline(100, color=RED, linewidth=1.6, linestyle="--")
    ax.annotate("quota", (100, len(d) - 0.3), xytext=(4, 0), textcoords="offset points",
                color=RED, fontsize=9, va="center")
    for y, v in enumerate(d["attainment_pct"]):
        ax.annotate(f"{v:.0f}%", (v, y), xytext=(5, 0), textcoords="offset points",
                    va="center", fontsize=9, color=INK)
    ax.set_xlim(0, 110)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax.set_title("Quota attainment by rep: everyone lands between 74% and 94%", loc="left", pad=14)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    out = CHARTS / "02_attainment.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_quarterly(quarterly: pd.DataFrame) -> Path:
    q = quarterly.copy()
    q["label"] = pd.to_datetime(q["period_end"]).dt.strftime("%b %y")
    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=160)
    x = range(len(q))
    ax.bar([i - 0.2 for i in x], q["revenue"], width=0.4, color=TEAL, label="revenue")
    ax.bar([i + 0.2 for i in x], q["quota"], width=0.4, color=RULE, label="quota")
    ax.yaxis.set_major_formatter(money)
    ax.set_xticks(list(x))
    ax.set_xticklabels(q["label"], rotation=0)
    ax2 = ax.twinx()
    ax2.plot(list(x), q["attainment_pct"], color=INK, marker="o", linewidth=2, markersize=5)
    ax2.axhline(100, color=RED, linewidth=1.2, linestyle="--")
    ax2.set_ylim(0, 130)
    ax2.set_yticks([0, 25, 50, 75, 100, 125])
    ax2.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax2.grid(False)
    for i, v in enumerate(q["attainment_pct"]):
        ax2.annotate(f"{v:.0f}%", (i, v), xytext=(0, 8), textcoords="offset points",
                     ha="center", fontsize=8.5, color=INK)
    ax.set_title("Revenue against quota by quarter: the miss is seasonal", loc="left", pad=14)
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    ax2.spines[["top", "left"]].set_visible(False)
    fig.tight_layout()
    out = CHARTS / "03_quarterly_attainment.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_product(product: pd.DataFrame) -> Path:
    cat = product.groupby("category", as_index=False)["revenue"].sum().sort_values("revenue")
    fig, ax = plt.subplots(figsize=(9, 3.4), dpi=160)
    bars = ax.barh(cat["category"], cat["revenue"], color=[TEAL_L, TEAL_L, TEAL_L, TEAL])
    ax.xaxis.set_major_formatter(money)
    total = cat["revenue"].sum()
    for bar, v in zip(bars, cat["revenue"]):
        ax.annotate(f"{100*v/total:.1f}%", (bar.get_width(), bar.get_y() + bar.get_height() / 2),
                    xytext=(6, 0), textcoords="offset points", va="center", fontsize=9, color=INK)
    ax.set_title("What the reps sell: bikes are 82% of revenue", loc="left", pad=12)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlim(0, cat["revenue"].max() * 1.14)
    fig.tight_layout()
    out = CHARTS / "04_product_mix.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def dashboard(data: dict[str, pd.DataFrame]) -> Path:
    k = data["kpis"].iloc[0]
    rep = data["rep"]
    rep_att = data["rep_att"]
    quarterly = data["quarterly"]

    fig = plt.figure(figsize=(16, 10), dpi=110)
    fig.patch.set_facecolor("white")

    fig.text(0.035, 0.955, "AdventureWorks — sales rep performance and quota attainment",
             fontsize=24, color=INK, weight="bold")
    fig.text(0.035, 0.925,
             "3,806 reseller orders · 31 May 2011 – 1 May 2014 · revenue is order SubTotal, "
             "tax and freight excluded · online orders have no rep and are excluded",
             fontsize=11, color=INK2)
    fig.text(0.035, 0.888,
             "Team attainment 82.6% and only 32% of rep-quarters hit quota: the shortfall is in the "
             "season and the quota, not in one rep.",
             fontsize=11.5, color=TEAL, weight="bold")

    cards = [
        ("Revenue", f"${k['revenue']/1e6:.2f}M"),
        ("Reps", f"{int(k['reps'])}"),
        ("Orders", f"{int(k['orders']):,}"),
        ("Attainment", f"{k['attainment_pct']:.1f}%"),
        ("Rep-quarters at quota", f"{k['hit_rate_pct']:.0f}%"),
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

    # Rep revenue ranking
    ax1 = fig.add_axes([0.115, 0.36, 0.355, 0.36])
    d = rep.iloc[::-1]
    colors = [TEAL if r <= 3 else TEAL_L for r in d["revenue_rank"]]
    ax1.barh(d["rep_name"], d["revenue"], color=colors, height=0.68)
    ax1.xaxis.set_major_formatter(money)
    ax1.set_title("Revenue by rep", loc="left", color=INK, fontsize=13, pad=10)
    ax1.tick_params(axis="y", labelsize=8)
    ax1.spines[["top", "right"]].set_visible(False)

    # Quarterly attainment
    ax2 = fig.add_axes([0.575, 0.36, 0.395, 0.36])
    q = quarterly.copy()
    q["label"] = pd.to_datetime(q["period_end"]).dt.strftime("%b %y")
    x = range(len(q))
    ax2.bar([i - 0.2 for i in x], q["revenue"], width=0.4, color=TEAL, label="revenue")
    ax2.bar([i + 0.2 for i in x], q["quota"], width=0.4, color=RULE, label="quota")
    ax2.yaxis.set_major_formatter(money)
    ax2.set_xticks(list(x))
    ax2.set_xticklabels(q["label"], rotation=45, ha="right", fontsize=8.5)
    ax2.set_title("Revenue against quota by quarter", loc="left", color=INK, fontsize=13, pad=10)
    ax2.legend(frameon=False, loc="upper left", fontsize=8.5)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2b = ax2.twinx()
    ax2b.plot(list(x), q["attainment_pct"], color=INK, marker="o", linewidth=2, markersize=4)
    ax2b.axhline(100, color=RED, linewidth=1.1, linestyle="--")
    ax2b.set_ylim(0, 140)
    ax2b.set_yticks([0, 50, 100])
    ax2b.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax2b.tick_params(labelsize=8.5)
    ax2b.grid(False)
    ax2b.spines[["top", "left"]].set_visible(False)

    # Table: reps with revenue, attainment, quarters at quota
    ax3 = fig.add_axes([0.035, 0.05, 0.93, 0.24])
    ax3.axis("off")
    top = rep.head(8).merge(
        rep_att[["rep_id", "attainment_pct", "periods_hit", "periods"]], on="rep_id", how="left"
    )
    rows = []
    for _, r in top.iterrows():
        rows.append([
            r["rep_name"],
            r["territory"],
            f"${r['revenue']:,.0f}",
            f"{r['share_pct']:.1f}%",
            f"${r['avg_order']:,.0f}",
            f"{r['attainment_pct']:.0f}%",
            f"{int(r['periods_hit'])} of {int(r['periods'])}",
        ])
    table = ax3.table(
        cellText=rows,
        colLabels=["Rep", "Territory", "Revenue", "Share", "Avg order",
                   "Attainment", "Quarters at quota"],
        loc="upper left", cellLoc="right", colLoc="right",
        colWidths=[0.20, 0.14, 0.15, 0.09, 0.12, 0.12, 0.18],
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
    ax3.set_title("Top eight reps", loc="left", color=INK, fontsize=13, pad=4)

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
    print(chart_rep_revenue(data["rep"]))
    print(chart_attainment(data["rep_att"]))
    print(chart_quarterly(data["quarterly"]))
    print(chart_product(data["product"]))
    print(dashboard(data))


if __name__ == "__main__":
    main()
