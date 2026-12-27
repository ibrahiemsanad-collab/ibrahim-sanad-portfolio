"""Build the document control dataset and the DuckDB database for project 4.

**This is a simulated project.** There is no client, no employer and no real register behind
it. The script below generates a register, a revision log and a transmittal log for a
fictional twelve-month package, writes them out as the messy "export" a document controller
would be handed, then cleans that export into the tables every query reads.

Why simulated: a real document register is confidential to the project it belongs to, so the
honest way to practise the work in public is to generate one with the same shape — document
numbers, revision chains, review due dates, transmittals, acknowledgements — and to state the
generation rules in this file so anyone can re-run it and check every number.

Steps
1. generate documents, revision chains and transmittals from fixed rules (seed 2417)
2. write data/raw/*.csv as a messy export: three date formats, duplicate document numbers,
   revision gaps, dates out of sequence, inconsistent reviewer initials, register drift
3. clean the export and load typed tables into data/document_control.duckdb
4. build the views the SQL files read: `revisions_clean`, `transmittal_lines`,
   `register_check`, `review_events`

Run: python3 python/build_dataset.py
"""
from __future__ import annotations

import random
from datetime import date, timedelta
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
DB = ROOT / "data" / "document_control.duckdb"

SEED = 2417
PROJECT = "2417"                      # fictional project number
START = date(2025, 2, 2)              # first transmittal
END = date(2026, 1, 30)               # last transmittal
CLOSE = date(2026, 1, 31)             # register cut-off

DISCIPLINES = {
    # code: (share of documents, review allowance in days, late tendency, reviewer spellings)
    "ARC": (0.26, 14, 0.34, ["M.Hassan", "MH", "m.hassan", "M. Hassan"]),
    "STR": (0.20, 14, 0.29, ["A.Fathy", "AF", "A.FATHY", "a.fathy"]),
    "MEP": (0.24, 14, 0.52, ["S.Adel", "SA", "s.adel", "S. Adel"]),
    "FIR": (0.12, 14, 0.44, ["N.Omar", "NO", "n.omar", "N. Omar"]),
    "CIV": (0.18, 21, 0.23, ["R.Tarek", "RT", "r.tarek", "R. Tarek"]),
}

DOC_TYPES = {
    # code: (share, review allowance in days, purpose to the consultant)
    "DR": (0.34, 14, "For approval"),
    "SH": (0.24, 14, "For approval"),
    "SP": (0.10, 21, "For approval"),
    "MS": (0.09, 10, "For approval"),
    "ITP": (0.08, 7, "For approval"),
    "MA": (0.11, 10, "For approval"),
    "RP": (0.04, 21, "For information"),
}

TITLES_DRAWING = {
    "ARC": ["Ground floor general arrangement", "First floor general arrangement",
            "Roof plan and drainage", "Sections and elevations", "Wall and partition types",
            "Door and window schedule", "Reflected ceiling plan", "Floor finishes plan",
            "Stair and core details", "Toilet and wet area details"],
    "STR": ["Foundation layout", "Column schedule", "Beam reinforcement details",
            "Roof framing plan", "Anchor bolt setting out", "Slab reinforcement details",
            "Steel connection details", "Retaining wall details"],
    "MEP": ["HVAC layout", "Electrical single line diagram", "Cable tray routing",
            "Plumbing riser diagram", "Panel schedule and load list", "Ductwork layout",
            "Chilled water schematic", "Earthing and lightning protection", "BMS points list"],
    "FIR": ["Sprinkler layout", "Fire alarm zoning", "Fire pump room details",
            "Fire stopping details", "Smoke extraction layout"],
    "CIV": ["Site grading plan", "Storm drainage layout", "Manhole schedule",
            "Road and parking layout", "External water network", "Boundary wall details"],
}

DISC_NAME = {"ARC": "Architectural", "STR": "Structural steel", "MEP": "HVAC and electrical",
             "FIR": "Fire protection", "CIV": "Civil and drainage"}

ACTIVITIES = ["piling and foundations", "steel erection", "waterproofing",
              "blockwork and plastering", "ductwork installation", "cable pulling and termination",
              "sprinkler installation", "testing and commissioning", "asphalt and paving"]
ITEMS = ["reinforcement steel", "structural steel sections", "LV cables", "duct insulation",
         "intumescent paint", "sanitary ware", "fire alarm panel", "valves and fittings",
         "cable trays"]
REPORTS = ["geotechnical investigation", "cooling load calculations", "short circuit study",
           "monthly progress — Q3", "commissioning results"]

SUFFIX = ["Zone A", "Zone B", "Zone C", "Admin block", "Warehouse", "Utilities",
          "External works", "Level 0", "Level 1", "Roof"]

ORIGINATORS = {
    "ARC": ["CON", "CON", "CNS"],
    "STR": ["CON", "SUB-STL"],
    "MEP": ["SUB-MEP", "SUB-MEP", "CON"],
    "FIR": ["SUB-MEP", "CON"],
    "CIV": ["CON", "CON"],
}

RECIPIENTS = ["ORG-CNS", "ORG-CLT", "ORG-SUB-MEP", "ORG-SUB-STL"]
METHODS = ["Shared drive link", "Email attachment", "Printed copy + email", "Aconex"]
PURPOSE_TO_SUB = "For construction"
PURPOSE_TO_CLIENT = "For information"


def build_documents(rng: random.Random) -> pd.DataFrame:
    """One row per document, with the planned issue date and the issue rhythm."""
    rows = []
    counters: dict[tuple[str, str], int] = {}
    n_docs = 606
    for i in range(n_docs):
        disc = rng.choices(list(DISCIPLINES), weights=[v[0] for v in DISCIPLINES.values()])[0]
        dtype = rng.choices(list(DOC_TYPES), weights=[v[0] for v in DOC_TYPES.values()])[0]
        originator = rng.choice(ORIGINATORS[disc])
        # drawings and shop drawings go out early and again late; submissions cluster mid-project
        if dtype in ("DR", "SP"):
            day = rng.gauss(70, 55)
        elif dtype in ("SH", "MA", "MS", "ITP"):
            day = rng.gauss(235, 65)
        else:
            day = rng.gauss(150, 80)
        planned = START + timedelta(days=max(0, min(345, int(day))))
        key = (originator, disc)
        counters[key] = counters.get(key, 0) + 1
        number = f"{PROJECT}-{originator}-{disc}-{dtype}-{counters[key]:03d}"
        if dtype in ("DR", "SH"):
            title = f"{rng.choice(TITLES_DRAWING[disc])} — {rng.choice(SUFFIX)}"
        elif dtype == "SP":
            title = f"{DISC_NAME[disc]} specification"
        elif dtype == "MS":
            title = f"Method statement — {rng.choice(ACTIVITIES)}"
        elif dtype == "ITP":
            title = f"Inspection and test plan — {rng.choice(ACTIVITIES)}"
        elif dtype == "MA":
            title = f"Material submission — {rng.choice(ITEMS)}"
        else:
            title = f"Report — {rng.choice(REPORTS)}"
        rows.append({
            "doc_number": number,
            "title": title,
            "discipline": disc,
            "doc_type": dtype,
            "originator": originator,
            "planned_issue": planned,
        })
    return pd.DataFrame(rows)


def build_revisions(rng: random.Random, docs: pd.DataFrame) -> pd.DataFrame:
    """Revision chain per document: issue date, review due date, outcome, reviewer."""
    rows = []
    for _, doc in docs.iterrows():
        disc = doc["discipline"]
        dtype = doc["doc_type"]
        allowance = DOC_TYPES[dtype][1]
        late_p = DISCIPLINES[disc][2]
        # MEP and fire submissions churn harder than civil and structural
        close_p = 0.58 if disc in ("CIV", "STR") else 0.44 if disc in ("MEP", "FIR") else 0.52
        if dtype in ("MA", "MS"):
            close_p -= 0.06
        issue = doc["planned_issue"] + timedelta(days=rng.choice([-6, -3, -1, 0, 0, 0, 2, 5, 9]))
        rev_index = 0
        while rev_index < 6:
            rev_index += 1
            rev = "ABCDEF"[rev_index - 1]
            due = issue + timedelta(days=allowance)
            if rng.random() < late_p:
                late_days = int(min(34, max(1, rng.gauss(9, 7))))
            else:
                late_days = -rng.randint(0, 7)
            received = due + timedelta(days=late_days)
            if received > CLOSE:
                # review still open at the register cut-off
                received = None
                outcome = "Under review"
            else:
                roll = rng.random()
                if roll < close_p:
                    outcome = "Approved" if rng.random() < 0.58 else "Approved with comments"
                elif roll < close_p + 0.30:
                    outcome = "Rejected"
                else:
                    outcome = "Revise and resubmit"
            rows.append({
                "doc_number": doc["doc_number"],
                "originator": doc["originator"],
                "discipline": disc,
                "doc_type": dtype,
                "rev": rev,
                "rev_index": rev_index,
                "issue_date": issue,
                "purpose": DOC_TYPES[dtype][2],
                "review_due": due,
                "review_received": received,
                "outcome": outcome,
                "reviewer": rng.choice(DISCIPLINES[disc][3]),
                "comments": rng.choice([0, 0, 1, 2, 3, 4, 5, 7, 11]) if outcome in
                ("Rejected", "Approved with comments") else 0,
            })
            if outcome in ("Approved", "Approved with comments"):
                break
            if received is None:
                break
            # rework cycle: the next revision follows the comments
            issue = received + timedelta(days=rng.randint(4, 21))
            if issue > END:
                break
    return pd.DataFrame(rows)


def build_transmittals(rng: random.Random, revs: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Batch revisions into transmittals: same week, same recipient, one cover sheet."""
    revs = revs.copy()
    # where each revision goes: the consultant for approval, the client for information,
    # a subcontractor for construction
    def route(originator: str) -> tuple[str, str]:
        roll = rng.random()
        if roll < 0.70:
            return "ORG-CNS", "For approval"
        if roll < 0.82:
            return "ORG-CLT", "For information"
        return ("ORG-SUB-MEP" if originator == "SUB-MEP" else "ORG-SUB-STL"), "For construction"

    routed = revs.apply(lambda r: route(r["originator"]), axis=1)
    revs["recipient"] = [x[0] for x in routed]
    revs["purpose"] = [x[1] for x in routed]
    revs["day"] = revs["issue_date"].map(lambda d: d.toordinal())
    transmittals, lines = [], []
    number = 0
    for (day, recipient), group in revs.groupby(["day", "recipient"], sort=True):
        # one cover sheet per document: if a document moved twice in a day, only the current
        # revision goes on the transmittal
        group = group.sort_values(["doc_number", "rev_index"]).groupby("doc_number").tail(1)
        number += 1
        tdate = max(group["issue_date"])
        tno = f"TR-{PROJECT}-{number:04d}"
        method = rng.choices(METHODS, weights=[0.46, 0.20, 0.12, 0.22])[0]
        # acknowledgements: most come back, some do not
        if rng.random() < 0.88:
            ack = tdate + timedelta(days=rng.randint(1, 11))
            ack = ack if ack <= CLOSE else None
        else:
            ack = None
        transmittals.append({
            "transmittal_no": tno,
            "date": tdate,
            "from_org": "ORG-CON",
            "to_org": recipient,
            "purpose": "For information" if recipient == "ORG-CLT" else "For approval",
            "method": method,
            "acknowledged": ack,
        })
        for _, r in group.iterrows():
            lines.append({
                "transmittal_no": tno,
                "doc_number": r["doc_number"],
                "rev_sent": r["rev"],
                "purpose": r["purpose"],
                "date": tdate,
                "recipient": recipient,
            })
    t = pd.DataFrame(transmittals).sort_values("date").reset_index(drop=True)
    t["transmittal_no"] = [f"TR-{PROJECT}-{i + 1:04d}" for i in range(len(t))]
    l = pd.DataFrame(lines)
    l["transmittal_no"] = l["transmittal_no"].map(
        dict(zip(pd.DataFrame(transmittals)["transmittal_no"], t["transmittal_no"])))
    return t, l


def mess_up(rng: random.Random, docs: pd.DataFrame, revs: pd.DataFrame,
            trans: pd.DataFrame, lines: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Introduce the failures a real register export arrives with."""
    docs = docs.copy()
    revs = revs.copy()
    lines = lines.copy()

    # 1. six duplicate document numbers: a register row carrying a number that already
    #    belongs to another document, with no revision history behind it
    dupes = rng.sample(range(len(docs)), 6)
    phantom_numbers = docs.loc[dupes, "doc_number"].tolist()
    for i in dupes:
        other = rng.randrange(len(docs))
        docs.loc[i, "doc_number"] = docs.loc[other, "doc_number"]
    # the phantom rows carry a number that belongs to another document, and nothing behind them
    revs = revs[~revs["doc_number"].isin(phantom_numbers)]
    lines = lines[~lines["doc_number"].isin(phantom_numbers)]

    # 2. eleven revision gaps: a revision exists in the chain but never reached the log
    churny = revs.groupby("doc_number").size()
    churny = sorted(churny[churny >= 3].index.tolist())
    gap_docs = rng.sample(churny, 11)
    drop = []
    for d in gap_docs:
        chain = revs[(revs["doc_number"] == d) & (revs["rev_index"] > 1)]
        if len(chain) >= 1:
            drop.append(chain.index[0])
    revs = revs.drop(index=drop)

    # 3. nine revisions dated before the revision they follow
    back = rng.sample(sorted(revs[revs["rev_index"] > 1].index.tolist()), 9)
    shift = pd.Series([rng.randint(25, 45) for _ in back], index=back)
    revs.loc[back, "issue_date"] = revs.loc[back, "issue_date"] - pd.to_timedelta(shift, unit="D")

    # 4. thirty-four transmittal lines carrying a revision that had already been superseded
    #    on the day the transmittal went out: the older revision existed, it was just not current
    by_doc = {d: g.sort_values(["issue_date", "rev_index"]) for d, g in revs.groupby("doc_number")}
    tdate = dict(zip(trans["transmittal_no"], trans["date"]))
    options = []
    for i, l in lines.iterrows():
        g = by_doc.get(l["doc_number"])
        if g is None:
            continue
        past = g[g["issue_date"] <= tdate[l["transmittal_no"]]]
        if len(past) >= 2:
            options.append((i, past.iloc[-2]["rev"]))
    stale = rng.sample(options, min(34, len(options)))
    for i, rev in stale:
        lines.loc[i, "rev_sent"] = rev

    # 5. register drift: fourteen documents where the register's current revision is not the
    #    latest one in the log
    docs["register_rev"] = None
    docs["register_status"] = None
    latest = (revs.sort_values(["doc_number", "rev_index"])
              .groupby("doc_number").tail(1).set_index("doc_number"))
    for i, row in docs.iterrows():
        d = row["doc_number"]
        if d in latest.index:
            r = latest.loc[d]
            if isinstance(r, pd.DataFrame):
                r = r.iloc[-1]
            docs.loc[i, "register_rev"] = r["rev"]
            docs.loc[i, "register_status"] = r["outcome"]
    driftable = sorted(docs.loc[docs["register_rev"].fillna("A") != "A", "doc_number"].unique().tolist())
    drift = rng.sample(driftable, 14)
    for d in drift:
        sel = docs.index[docs["doc_number"] == d]
        if len(sel):
            i = sel[0]
            idx = "ABCDEF".index(docs.loc[i, "register_rev"]) if docs.loc[i, "register_rev"] else 0
            docs.loc[i, "register_rev"] = "ABCDEF"[max(0, idx - 1)]
            docs.loc[i, "register_status"] = "Rejected"

    # 6. mixed date formats and blank reviewer fields, as an Excel export produces them
    def fmt_mixed(d, rng=rng):
        if d is None or pd.isna(d):
            return ""
        d = pd.Timestamp(d)
        style = rng.random()
        if style < 0.45:
            return d.strftime("%d/%m/%Y")
        if style < 0.75:
            return d.strftime("%Y-%m-%d")
        return d.strftime("%d %b %Y")

    revs["issue_date_txt"] = revs["issue_date"].map(fmt_mixed)
    revs["review_due_txt"] = revs["review_due"].map(fmt_mixed)
    revs["review_received_txt"] = revs["review_received"].map(fmt_mixed)
    blank = rng.sample(sorted(revs.index.tolist()), 34)
    revs.loc[blank, "reviewer"] = ""
    docs["planned_issue_txt"] = docs["planned_issue"].map(fmt_mixed)
    trans["date_txt"] = trans["date"].map(fmt_mixed)
    trans["ack_txt"] = trans["acknowledged"].map(fmt_mixed)

    return {"docs": docs, "revs": revs, "trans": trans, "lines": lines}


def parse_dates(series: pd.Series) -> pd.Series:
    """The export carries three date formats in the same column."""
    out = pd.to_datetime(series, format="%d/%m/%Y", errors="coerce")
    for fmt in ("%Y-%m-%d", "%d %b %Y"):
        out = out.fillna(pd.to_datetime(series, format=fmt, errors="coerce"))
    return out


def clean(messy: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    docs, revs, trans, lines = messy["docs"], messy["revs"], messy["trans"], messy["lines"]

    docs = docs.copy()
    revs = revs.copy()
    trans = trans.copy()
    lines = lines.copy()

    revs["rev_index"] = revs["rev"].str.strip().map(lambda v: "ABCDEF".index(v) + 1)
    revs["issue_date"] = parse_dates(revs["issue_date_txt"])
    revs["review_due"] = parse_dates(revs["review_due_txt"])
    revs["review_received"] = parse_dates(revs["review_received_txt"])
    docs["planned_issue"] = parse_dates(docs["planned_issue_txt"])
    trans["date"] = parse_dates(trans["date_txt"])
    trans["acknowledged"] = parse_dates(trans["ack_txt"])
    lines["date"] = lines["transmittal_no"].map(dict(zip(trans["transmittal_no"], trans["date"])))

    # reviewer initials: one name per person, whatever the spelling
    canon = {"m.hassan": "M.Hassan", "m. hassan": "M.Hassan", "mh": "M.Hassan",
             "a.fathy": "A.Fathy", "af": "A.Fathy",
             "s.adel": "S.Adel", "s. adel": "S.Adel", "sa": "S.Adel",
             "n.omar": "N.Omar", "n. omar": "N.Omar", "no": "N.Omar",
             "r.tarek": "R.Tarek", "r. tarek": "R.Tarek", "rt": "R.Tarek"}
    revs["reviewer"] = (revs["reviewer"].fillna("").str.strip().str.lower()
                        .map(lambda v: canon.get(v, "Not recorded")))

    # duplicate document numbers: keep the first issued document, flag the other
    docs = docs.sort_values(["doc_number", "planned_issue"]).reset_index(drop=True)
    dup_mask = docs.duplicated(subset=["doc_number"], keep="first")
    docs["duplicate_number"] = dup_mask
    dropped = docs[dup_mask][["doc_number", "title", "discipline"]].copy()
    docs_clean = docs[~dup_mask].copy()

    # revision order: trust the letter, repair the dates that run backwards
    revs = revs.sort_values(["doc_number", "rev_index"]).reset_index(drop=True)
    revs["date_repaired"] = False
    prev = None
    for i, r in revs.iterrows():
        if prev is not None and r["doc_number"] == prev["doc_number"] and r["issue_date"] < prev["issue_date"]:
            revs.loc[i, "issue_date"] = prev["issue_date"]
            revs.loc[i, "date_repaired"] = True
        prev = revs.loc[i]

    # revision gaps: a letter missing between two revisions
    revs["gap_before"] = revs.groupby("doc_number")["rev_index"].diff().fillna(1) > 1

    # reviews: days late against the allowance, and the turnaround actually taken
    revs["days_late"] = (revs["review_received"] - revs["review_due"]).dt.days
    revs["turnaround_days"] = (revs["review_received"] - revs["issue_date"]).dt.days

    # transmittal lines: was the revision sent the current one on that date?
    # a transmittal line is stale when a later revision of the same document already existed on
    # the day the transmittal went out
    latest = revs.sort_values(["doc_number", "issue_date", "rev_index"])
    letter = {"A": 1, "B": 2, "C": 3, "D": 4, "E": 5, "F": 6}
    rows, prior = [], []
    for _, l in lines.iterrows():
        cand = latest[(latest["doc_number"] == l["doc_number"]) &
                      (latest["issue_date"] <= l["date"])]
        rows.append(cand.iloc[-1]["rev"] if len(cand) else None)
        prior.append(int(cand["rev_index"].max()) if len(cand) else 0)
    lines["latest_rev_at_date"] = rows
    lines["latest_rev_index_at_date"] = prior
    sent_index = lines["rev_sent"].map(lambda v: letter.get(str(v).strip(), 0))
    lines["superseded"] = (lines["latest_rev_index_at_date"] > sent_index) & (sent_index > 0)
    lines["orphan"] = lines["latest_rev_at_date"].isna()

    # register drift: the register's current revision against the latest logged one
    last = latest.groupby("doc_number").tail(1).set_index("doc_number")[["rev", "outcome", "issue_date"]]
    docs_clean = docs_clean.merge(
        last.rename(columns={"rev": "logged_rev", "outcome": "logged_status",
                             "issue_date": "logged_issue"}),
        left_on="doc_number", right_index=True, how="left")
    docs_clean["register_drift"] = docs_clean["register_rev"] != docs_clean["logged_rev"]

    trans["ack_days"] = (trans["acknowledged"] - trans["date"]).dt.days
    trans["acknowledged_flag"] = trans["acknowledged"].notna()
    trans["doc_count"] = trans["transmittal_no"].map(lines.groupby("transmittal_no").size())

    return {"docs": docs_clean, "dropped": dropped, "revs": revs, "trans": trans, "lines": lines}


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)

    docs = build_documents(rng)
    revs = build_revisions(rng, docs)
    trans, lines = build_transmittals(rng, revs)
    messy = mess_up(rng, docs, revs, trans, lines)

    # the export a document controller would actually be handed
    messy["docs"][["doc_number", "title", "discipline", "doc_type", "originator",
                   "planned_issue_txt", "register_rev", "register_status"]].rename(columns={
        "doc_number": "Doc No", "title": "Title", "discipline": "Discipline",
        "doc_type": "Type", "originator": "Originator", "planned_issue_txt": "Planned Issue",
        "register_rev": "Current Rev", "register_status": "Register Status",
    }).to_csv(RAW / "register_export.csv", index=False)
    messy["revs"][["doc_number", "rev", "issue_date_txt", "purpose", "review_due_txt",
                   "review_received_txt", "outcome", "reviewer", "comments"]].rename(columns={
        "doc_number": "Document No", "rev": "Rev", "issue_date_txt": "Date Issued",
        "purpose": "Purpose", "review_due_txt": "Review Due",
        "review_received_txt": "Review Received", "outcome": "Outcome",
        "reviewer": "Reviewer", "comments": "Comments",
    }).to_csv(RAW / "revision_log.csv", index=False)
    messy["trans"][["transmittal_no", "date_txt", "from_org", "to_org", "purpose",
                    "method", "ack_txt"]].rename(columns={
        "transmittal_no": "Transmittal No", "date_txt": "Date", "from_org": "From",
        "to_org": "To", "purpose": "Purpose", "method": "Method",
        "ack_txt": "Acknowledged",
    }).to_csv(RAW / "transmittal_log.csv", index=False)
    messy["lines"][["transmittal_no", "doc_number", "rev_sent", "purpose"]].rename(columns={
        "transmittal_no": "Transmittal No", "doc_number": "Document No",
        "rev_sent": "Rev Sent", "purpose": "Purpose",
    }).to_csv(RAW / "transmittal_lines.csv", index=False)

    cleaned = clean(messy)

    if DB.exists():
        DB.unlink()
    con = duckdb.connect(str(DB))
    for name, frame in cleaned.items():
        con.register(f"_{name}", frame)
        con.execute(f"CREATE TABLE {name} AS SELECT * FROM _{name}")
        con.unregister(f"_{name}")

    # views the queries read
    con.execute("""
        CREATE VIEW revisions_clean AS
        SELECT r.doc_number, d.title, d.discipline, d.doc_type, d.originator,
               r.rev, r.rev_index, r.issue_date, r.purpose, r.review_due,
               r.review_received, r.outcome, r.reviewer, r.comments,
               r.days_late, r.turnaround_days, r.date_repaired, r.gap_before
        FROM revs r
        LEFT JOIN docs d USING (doc_number)
    """)
    con.execute("""
        CREATE VIEW review_events AS
        SELECT * FROM revisions_clean WHERE review_received IS NOT NULL
    """)
    con.execute("""
        CREATE VIEW transmittal_lines AS
        SELECT l.transmittal_no, l.doc_number, l.rev_sent, l.purpose, l.date,
               l.latest_rev_at_date, l.latest_rev_index_at_date, l.superseded, l.orphan,
               t.to_org, t.method, t.acknowledged
        FROM lines l LEFT JOIN trans t USING (transmittal_no)
    """)
    con.execute("""
        CREATE VIEW register_check AS
        SELECT doc_number, title, discipline, doc_type, originator,
               register_rev, logged_rev, register_status, logged_status,
               register_drift, planned_issue, logged_issue
        FROM docs
    """)

    counts = {n: con.execute(f"SELECT COUNT(*) FROM {n}").fetchone()[0]
              for n in ("docs", "revs", "trans", "lines", "dropped")}
    con.close()
    print(counts)
    print(f"raw export: {RAW}")
    print(f"database:   {DB}")


if __name__ == "__main__":
    main()
