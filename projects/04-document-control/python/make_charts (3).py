"""Charts and the one-page dashboard for project 4, built from the query outputs.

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

pct = FuncFormatter(lambda v, _: f"{v:.0f}%")


def load() -> dict[str, pd.DataFrame]:
    files = {
        "kpis": "01_kpis.csv",
        "turnaround": "02_review_turnaround.csv",
        "churn": "03_revision_churn.csv",
        "stale_org": "04_superseded_at_issue.csv",
        "drift": "05_register_drift.csv",
        "ack": "06_transmittal_ack.csv",
        "monthly": "07_monthly_workload.csv",
        "status": "08_status_at_close.csv",
        "stale_month": "09_stale_by_month.csv",
        "worst": "10_worst_documents.csv",
    }
    return {k: pd.read_csv(OUT / v) for k, v in files.items()}


def chart_turnaround(t: pd.DataFrame) -> Path:
    d = t.sort_values("late_pct")
    fig, ax = plt.subplots(figsize=(10, 4.6), dpi=160)
    ax.barh(d["discipline"], d["late_pct"], color=TEAL, height=0.62)
    for y, (value, days, n) in enumerate(zip(d["late_pct"], d["late_days"], d["reviews"])):
        ax.text(value + 1.0, y, f"{value:.1f}%  ·  {int(days):,} late days  ·  {int(n)} reviews",
                va="center", fontsize=9, color=INK2)
    ax.set_xlim(0, max(d["late_pct"]) * 1.75)
    ax.xaxis.set_major_formatter(pct)
    ax.set_xlabel("share of reviews that came back after the allowance")
    ax.set_title("Reviews that came back late, by discipline", loc="left", pad=12)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", visible=False)
    out = CHARTS / "01_review_late_by_discipline.png"
    fig.tight_layout()
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    return out


def chart_churn(c: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(10, 4.6), dpi=160)
    x = range(len(c))
    ax.bar(x, c["documents"], color=TEAL, width=0.62)
    ax.set_xticks(list(x))
    ax.set_xticklabels([f"{int(v)}" for v in c["revisions"]])
    ax.set_xlabel("revisions the document needed")
    ax.set_ylabel("documents")
    for xi, v in zip(x, c["documents"]):
        ax.text(xi, v + 5, f"{int(v)}", ha="center", fontsize=9, color=INK2)
    ax2 = ax.twinx()
    share = c["late_days"].cumsum() / c["late_days"].sum() * 100
    ax2.plot(list(x), share, color=INK, marker="o", markersize=4, linewidth=1.8)
    ax2.set_ylim(0, 105)
    ax2.yaxis.set_major_formatter(pct)
    ax2.grid(False)
    ax2.spines[["top", "left"]].set_visible(False)
    ax2.set_ylabel("cumulative share of late review days", color=INK2)
    ax.set_title("Half the register needed one revision; the tail is what costs the time",
                 loc="left", pad=12)
    ax.spines[["top", "right"]].set_visible(False)
    out = CHARTS / "02_revision_churn.png"
    fig.tight_layout()
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    return out


def chart_stale(s: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(10, 4.6), dpi=160)
    x = range(len(s))
    ax.bar(x, s["transmittals"], color=TEAL_L, width=0.66, label="transmittals")
    ax.bar(x, s["stale_transmittals"], color=RED, width=0.66, label="with a replaced revision")
    ax.set_xticks(list(x))
    ax.set_xticklabels([m[2:] for m in s["month"]], rotation=45, ha="right", fontsize=8.5)
    ax.set_ylabel("transmittals")
    ax2 = ax.twinx()
    ax2.plot(list(x), s["stale_pct"], color=INK, marker="o", markersize=4, linewidth=1.8)
    ax2.set_ylim(0, max(12, s["stale_pct"].max() * 1.4))
    ax2.yaxis.set_major_formatter(pct)
    ax2.grid(False)
    ax2.spines[["top", "left"]].set_visible(False)
    ax.set_title("Cover sheets that went out with a revision already replaced", loc="left", pad=12)
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    ax.spines[["top", "right"]].set_visible(False)
    out = CHARTS / "03_stale_transmittals.png"
    fig.tight_layout()
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    return out


def chart_status(st: pd.DataFrame) -> Path:
    d = st.sort_values("approved_pct")
    fig, ax = plt.subplots(figsize=(10, 4.6), dpi=160)
    left = [0] * len(d)
    parts = [
        ("approved", "Approved", TEAL),
        ("approved_with_comments", "Approved with comments", TEAL_L),
        ("not_approved", "Not approved", RED),
        ("under_review", "Still under review", "#c9c2be"),
    ]
    for col, label, colour in parts:
        ax.barh(d["discipline"], d[col], left=left, color=colour, height=0.62, label=label)
        left = [a + b for a, b in zip(left, d[col])]
    ax.set_xlabel("documents")
    ax.legend(frameon=False, fontsize=9, ncols=4, loc="lower right")
    ax.set_title("Where every document stood at the cut-off", loc="left", pad=12)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", visible=False)
    out = CHARTS / "04_status_at_close.png"
    fig.tight_layout()
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    return out


def dashboard(data: dict[str, pd.DataFrame]) -> Path:
    k = data["kpis"].iloc[0]
    t = data["turnaround"]
    c = data["churn"]
    s = data["stale_month"]
    worst = data["worst"]

    fig = plt.figure(figsize=(16, 10), dpi=110)
    fig.patch.set_facecolor("white")

    fig.text(0.035, 0.955, "Simulated project 2417 — document control", fontsize=24, color=INK,
             weight="bold")
    fig.text(0.035, 0.925,
             f"{int(k['documents'])} documents · {int(k['revisions']):,} revisions · "
             f"{int(k['transmittals'])} transmittals · {int(k['transmittal_lines']):,} transmittal "
             f"lines · 14-day review allowance · {k['first_transmittal']} to {k['last_transmittal']}",
             fontsize=11, color=INK2)
    st = data["status"]
    mep_share = 100 * st.loc[st["discipline"] == "MEP", "documents"].iloc[0] / st["documents"].sum()
    mep_late = 100 * t.loc[t["discipline"] == "MEP", "late_days"].iloc[0] / k["late_days"]
    fig.text(0.035, 0.890,
             f"The delay is not spread: MEP is {mep_share:.0f}% of the register and "
             f"{mep_late:.0f}% of the {int(k['late_days']):,} late review days.",
             fontsize=11, color=TEAL, weight="bold")

    cards = [
        ("Documents", f"{int(k['documents'])}"),
        ("Revisions", f"{int(k['revisions']):,}"),
        ("Transmittals", f"{int(k['transmittals'])}"),
        ("Reviews late", f"{k['late_review_pct']:.1f}%"),
        ("Stale transmittals", f"{k['stale_transmittal_pct']:.1f}%"),
    ]
    left, width = 0.035, 0.176
    for i, (label, value) in enumerate(cards):
        ax = fig.add_axes([left + i * (width + 0.012), 0.775, width, 0.095])
        ax.set_facecolor(SAND)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.text(0.06, 0.66, label, fontsize=11, color=INK2, transform=ax.transAxes)
        ax.text(0.06, 0.20, value, fontsize=21, color=INK, weight="bold", transform=ax.transAxes)

    # reviews late by discipline
    ax1 = fig.add_axes([0.055, 0.47, 0.26, 0.25])
    d = t.sort_values("late_pct")
    ax1.barh(d["discipline"], d["late_pct"], color=TEAL, height=0.6)
    for y, v in enumerate(d["late_pct"]):
        ax1.text(v + 1.2, y, f"{v:.0f}%", va="center", fontsize=9, color=INK2)
    ax1.set_xlim(0, max(d["late_pct"]) * 1.35)
    ax1.xaxis.set_major_formatter(pct)
    ax1.set_title("Reviews late, by discipline", loc="left", fontsize=13, pad=10)
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.grid(axis="y", visible=False)
    ax1.tick_params(labelsize=9)

    # churn
    ax2 = fig.add_axes([0.375, 0.47, 0.255, 0.25])
    x = range(len(c))
    ax2.bar(x, c["documents"], color=TEAL, width=0.62)
    ax2.set_xticks(list(x))
    ax2.set_xticklabels([f"{int(v)}" for v in c["revisions"]], fontsize=9)
    ax2.set_xlabel("revisions per document", fontsize=9)
    ax2.set_title("How many revisions each document needed", loc="left", fontsize=13, pad=10)
    ax2b = ax2.twinx()
    ax2b.plot(list(x), c["late_days"].cumsum() / c["late_days"].sum() * 100, color=INK,
              marker="o", markersize=3.5, linewidth=1.7)
    ax2b.set_ylim(0, 105)
    ax2b.yaxis.set_major_formatter(pct)
    ax2b.tick_params(labelsize=8.5)
    ax2b.grid(False)
    ax2b.spines[["top", "left"]].set_visible(False)
    ax2.spines[["top", "right"]].set_visible(False)

    # stale transmittals by month
    ax3 = fig.add_axes([0.695, 0.47, 0.275, 0.25])
    xs = range(len(s))
    ax3.bar(xs, s["transmittals"], color=TEAL_L, width=0.68)
    ax3.bar(xs, s["stale_transmittals"], color=RED, width=0.68)
    ax3.set_xticks(list(xs))
    ax3.set_xticklabels([pd.Timestamp(m).strftime("%b %y") for m in s["month"]], fontsize=7.5,
                        rotation=45, ha="right")
    ax3.set_title("Transmittals with a replaced revision, by month", loc="left", fontsize=13,
                  pad=10)
    ax3.spines[["top", "right"]].set_visible(False)

    # table: worst documents
    ax4 = fig.add_axes([0.035, 0.055, 0.93, 0.34])
    ax4.axis("off")
    rows = []
    for _, r in worst.head(10).iterrows():
        rows.append([
            r["doc_number"],
            (r["title"][:38] + "…") if len(r["title"]) > 38 else r["title"],
            r["discipline"],
            f"{int(r['revisions'])}",
            f"{int(r['rejections'])}",
            f"{int(r['late_days'])}",
            r["status_at_close"],
        ])
    table = ax4.table(
        cellText=rows,
        colLabels=["Document number", "Title", "Disc.", "Revisions", "Rejections",
                   "Late days", "Status at cut-off"],
        loc="upper left", cellLoc="left", colLoc="left",
        colWidths=[0.225, 0.325, 0.055, 0.075, 0.075, 0.07, 0.135],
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
    ax4.set_title("The ten documents that took the most review time", loc="left", color=INK,
                  fontsize=13, pad=4)

    fig.text(0.035, 0.018,
             "Simulated project: the register, revision log and transmittals are generated by "
             "python/build_dataset.py (seed 2417). Every figure here is computed from the cleaned "
             "tables; see outputs/ for the query results.",
             fontsize=9, color=INK2)

    out = DASH / "dashboard.png"
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    return out


def main() -> None:
    CHARTS.mkdir(exist_ok=True)
    DASH.mkdir(exist_ok=True)
    data = load()
    print(chart_turnaround(data["turnaround"]))
    print(chart_churn(data["churn"]))
    print(chart_stale(data["stale_month"]))
    print(chart_status(data["status"]))
    print(dashboard(data))


if __name__ == "__main__":
    main()
