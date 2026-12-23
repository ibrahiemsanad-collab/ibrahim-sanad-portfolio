"""Charts and the one-page dashboard image, built from the query outputs.

Run: python3 python/make_charts.py
"""
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter

DB = "data/retail.duckdb"
CHARTS = Path("charts")
DASH = Path("dashboard")

INK = "#251f21"
INK2 = "#6b6366"
TEAL = "#2f7f74"
SAND = "#f6f2ef"
RULE = "#e3dedb"

plt.rcParams.update(
    {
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
    }
)

money = FuncFormatter(lambda v, _: f"£{v/1000:,.0f}k" if v >= 1000 else f"£{v:,.0f}")


def load() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    con = duckdb.connect(DB, read_only=True)
    monthly = con.execute(Path("sql/01_monthly_revenue.sql").read_text()).df()
    country = con.execute(Path("sql/02_country_share.sql").read_text()).df()
    kpis = con.execute(Path("sql/03_kpis.sql").read_text()).df()
    con.close()
    monthly["month"] = pd.to_datetime(monthly["month"])
    monthly["year"] = monthly["month"].dt.year
    monthly["month_no"] = monthly["month"].dt.month
    return monthly, country, kpis


def chart_seasonality(monthly: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(9, 4.4), dpi=160)
    names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    full_2010 = monthly[monthly["year"] == 2010]
    partial_2011 = monthly[monthly["year"] == 2011]
    ax.plot(full_2010["month_no"], full_2010["revenue"], marker="o", color=INK2, lw=2, label="2010 (full year)")
    ax.plot(
        partial_2011["month_no"],
        partial_2011["revenue"],
        marker="o",
        color=TEAL,
        lw=2.4,
        label="2011 (to 9 Dec)",
    )
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(names)
    ax.yaxis.set_major_formatter(money)
    ax.set_ylim(0, 1_700_000)
    ax.annotate(
        "data ends 9 Dec",
        (12, partial_2011["revenue"].iloc[-1]),
        textcoords="offset points",
        xytext=(-10, -18),
        ha="right",
        fontsize=8,
        color=INK2,
    )
    ax.set_title("Revenue by month: the same climb to a November peak in both years", loc="left", pad=12)
    ax.set_ylabel("Revenue")
    ax.legend(frameon=False, loc="upper left")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    out = CHARTS / "01_monthly_revenue.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_mom(monthly: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(9, 4.4), dpi=160)
    m = monthly[monthly["month"] >= "2010-01-01"]
    colors = [TEAL if v >= 0 else "#c0564f" for v in m["change_pct"].fillna(0)]
    ax.bar(m["month"], m["revenue"], color=colors, width=20)
    ax.yaxis.set_major_formatter(money)
    ax.set_title("Monthly revenue and the change against the month before", loc="left", pad=12)
    for x, y, ch in zip(m["month"], m["revenue"], m["change_pct"]):
        if pd.notna(ch) and abs(ch) >= 25:
            ax.annotate(
                f"{ch:+.0f}%",
                (x, y),
                textcoords="offset points",
                xytext=(0, 4),
                ha="center",
                fontsize=8,
                color=INK,
            )
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    out = CHARTS / "02_monthly_change.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_countries(country: pd.DataFrame) -> Path:
    top = country.head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=160)
    bars = ax.barh(top["country"], top["revenue"], color=TEAL)
    bars[-1].set_color(INK)
    ax.xaxis.set_major_formatter(money)
    for y, (rev, share) in enumerate(zip(top["revenue"], top["share_pct"])):
        ax.annotate(f"{share:.1f}%", (rev, y), xytext=(6, 0), textcoords="offset points", va="center", fontsize=9, color=INK)
    ax.set_title("Revenue by country: one market carries 85% of the business", loc="left", pad=12)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    out = CHARTS / "03_country_share.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_revenue_per_customer() -> Path:
    con = duckdb.connect(DB, read_only=True)
    df = con.execute(
        """
        SELECT country,
               COUNT(DISTINCT customer_id) AS customers,
               SUM(quantity * price)       AS revenue,
               SUM(quantity * price) / COUNT(DISTINCT customer_id) AS per_customer
        FROM sales
        WHERE customer_id IS NOT NULL
        GROUP BY 1
        ORDER BY revenue DESC
        LIMIT 8
        """
    ).df()
    con.close()
    df = df.iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=160)
    bars = ax.barh(df["country"], df["per_customer"], color=TEAL)
    eire = list(df["country"]).index("EIRE")
    bars[eire].set_color(INK)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"£{v/1000:,.0f}k"))
    for y, (v, c) in enumerate(zip(df["per_customer"], df["customers"])):
        ax.annotate(f"{c:,} customers", (v, y), xytext=(6, 0), textcoords="offset points", va="center", fontsize=9, color=INK)
    ax.set_title("Revenue per customer: the export book is a few wholesale accounts", loc="left", pad=12)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    out = CHARTS / "04_revenue_per_customer.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def dashboard(monthly: pd.DataFrame, country: pd.DataFrame, kpis: pd.DataFrame) -> Path:
    k = kpis.iloc[0]
    fig = plt.figure(figsize=(16, 10), dpi=110)
    fig.patch.set_facecolor("white")

    fig.text(0.035, 0.955, "Online Retail II — revenue performance", fontsize=24, color=INK, weight="bold")
    fig.text(
        0.035,
        0.925,
        "1,067,371 lines · 1 Dec 2009 – 9 Dec 2011 · cancellations and non-positive lines removed · £ GBP",
        fontsize=11,
        color=INK2,
    )

    # KPI cards
    cards = [
        ("Revenue", f"£{k['revenue']/1e6:.2f}M"),
        ("Invoices", f"{int(k['invoices']):,}"),
        ("Customers", f"{int(k['customers']):,}"),
        ("Avg invoice", f"£{k['avg_invoice_value']:,.0f}"),
        ("UK share", f"{country.iloc[0]['share_pct']:.1f}%"),
    ]
    left = 0.035
    width = 0.176
    for i, (label, value) in enumerate(cards):
        ax = fig.add_axes([left + i * (width + 0.012), 0.775, width, 0.105])
        ax.set_facecolor(SAND)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.text(0.06, 0.66, label, fontsize=11, color=INK2, transform=ax.transAxes)
        ax.text(0.06, 0.22, value, fontsize=21, color=INK, weight="bold", transform=ax.transAxes)

    # Seasonality
    ax1 = fig.add_axes([0.035, 0.40, 0.44, 0.32])
    names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    m10 = monthly[monthly["year"] == 2010]
    m11 = monthly[monthly["year"] == 2011]
    ax1.plot(m10["month_no"], m10["revenue"], marker="o", color=INK2, lw=2, label="2010")
    ax1.plot(m11["month_no"], m11["revenue"], marker="o", color=TEAL, lw=2.4, label="2011 (to 9 Dec)")
    ax1.set_xticks(range(1, 13))
    ax1.set_xticklabels(names)
    ax1.yaxis.set_major_formatter(money)
    ax1.set_ylim(0, 1_700_000)
    ax1.set_title("Revenue by month", loc="left", color=INK, fontsize=13, pad=10)
    ax1.legend(frameon=False, loc="upper left", fontsize=9)
    ax1.spines[["top", "right"]].set_visible(False)

    # Countries
    ax2 = fig.add_axes([0.545, 0.40, 0.42, 0.32])
    top = country.head(8).iloc[::-1]
    bars = ax2.barh(top["country"], top["revenue"], color=TEAL)
    bars[-1].set_color(INK)
    ax2.xaxis.set_major_formatter(money)
    for y, (rev, share) in enumerate(zip(top["revenue"], top["share_pct"])):
        ax2.annotate(f"{share:.1f}%", (rev, y), xytext=(6, 0), textcoords="offset points", va="center", fontsize=9, color=INK)
    ax2.set_title("Top 8 countries by revenue", loc="left", color=INK, fontsize=13, pad=10)
    ax2.spines[["top", "right"]].set_visible(False)

    # Table: last 8 months with change
    ax3 = fig.add_axes([0.035, 0.05, 0.93, 0.26])
    ax3.axis("off")
    recent = monthly.tail(8)
    rows = []
    for _, r in recent.iterrows():
        ch = "—" if pd.isna(r["change_pct"]) else f"{r['change_pct']:+.1f}%"
        rows.append([r["month"].strftime("%b %Y"), f"£{r['revenue']:,.0f}", f"{int(r['invoices']):,}", f"{int(r['active_customers']):,}", ch])
    table = ax3.table(
        cellText=rows,
        colLabels=["Month", "Revenue", "Invoices", "Active customers", "Change vs previous month"],
        loc="upper left",
        cellLoc="right",
        colLoc="right",
        colWidths=[0.18, 0.22, 0.18, 0.22, 0.2],
    )
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 1.45)
    for (row, col), cell in table.get_celld().items():
        cell.set_edgecolor(RULE)
        if row == 0:
            cell.set_text_props(color=INK2, weight="bold")
            cell.set_facecolor("white")
        else:
            cell.set_facecolor("white" if row % 2 else "#fbfaf9")
    ax3.set_title("Last eight months in the data", loc="left", color=INK, fontsize=13, pad=4)
    ax3.text(
        0.0,
        0.02,
        "December 2011 covers 1–9 December only, so its −57.7% is the data ending, not a fall in demand.",
        fontsize=9,
        color=INK2,
        transform=ax3.transAxes,
    )

    fig.text(
        0.035,
        0.012,
        "Source: UCI Machine Learning Repository, Online Retail II (CC BY 4.0). Figures computed from the cleaned sales table.",
        fontsize=9,
        color=INK2,
    )

    out = DASH / "dashboard.png"
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    return out


def main() -> None:
    CHARTS.mkdir(exist_ok=True)
    DASH.mkdir(exist_ok=True)
    monthly, country, kpis = load()
    print(chart_seasonality(monthly))
    print(chart_mom(monthly))
    print(chart_countries(country))
    print(chart_revenue_per_customer())
    print(dashboard(monthly, country, kpis))


if __name__ == "__main__":
    main()
