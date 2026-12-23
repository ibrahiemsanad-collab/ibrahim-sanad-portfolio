"""Build the analysis database for project 2 from the AdventureWorks CSV export.

Source: AdventureWorks OLTP (Microsoft sample database), CSV export of the 2019
release, MIT licensed, from github.com/olafusimichael/AdventureWorksCSV.

Steps
1. read the CSVs into typed DuckDB tables
2. build `sales`: reseller orders only (the orders that carry a salesperson),
   with the rep's name and the territory they held on the order date
3. build `order_lines`: line items joined to the product hierarchy
4. build `quota`: one row per rep per quota period, with the period start and end
   derived from the quota dates rather than assumed to be calendar quarters
5. write data/adventureworks.duckdb

Run: python3 python/build_dataset.py
"""
from __future__ import annotations

from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "data" / "csv"
DB = ROOT / "data" / "adventureworks.duckdb"


def q(path: str) -> str:
    return f"read_csv('{CSV / path}', header=true, auto_detect=true)"


def main() -> None:
    if DB.exists():
        DB.unlink()
    con = duckdb.connect(str(DB))

    # ---- raw tables -------------------------------------------------------
    con.execute(f"""
        CREATE TABLE order_header AS
        SELECT SalesOrderID::BIGINT        AS order_id,
               OrderDate::TIMESTAMP        AS order_date,
               ShipDate::TIMESTAMP         AS ship_date,
               Status::INT                 AS status,
               OnlineOrderFlag::BOOLEAN    AS online_order,
               CustomerID::BIGINT          AS customer_id,
               SalesPersonID::BIGINT       AS salesperson_id,
               TerritoryID::INT            AS territory_id,
               SubTotal::DOUBLE            AS subtotal,
               TaxAmt::DOUBLE              AS tax,
               Freight::DOUBLE             AS freight,
               TotalDue::DOUBLE            AS total_due
        FROM {q('Sales_SalesOrderHeader.csv')}
    """)

    con.execute(f"""
        CREATE TABLE order_detail AS
        SELECT SalesOrderID::BIGINT   AS order_id,
               OrderQty::INT          AS quantity,
               ProductID::BIGINT      AS product_id,
               UnitPrice::DOUBLE      AS unit_price,
               UnitPriceDiscount::DOUBLE AS discount,
               LineTotal::DOUBLE      AS line_total
        FROM {q('Sales_SalesOrderDetail.csv')}
    """)

    con.execute(f"""
        CREATE TABLE salesperson AS
        SELECT BusinessEntityID::BIGINT AS rep_id,
               TerritoryID::INT         AS territory_id,
               SalesQuota::DOUBLE       AS annual_quota,
               Bonus::DOUBLE            AS bonus,
               CommissionPct::DOUBLE    AS commission_pct,
               SalesYTD::DOUBLE         AS sales_ytd,
               SalesLastYear::DOUBLE    AS sales_last_year
        FROM {q('Sales_SalesPerson.csv')}
    """)

    con.execute(f"""
        CREATE TABLE quota_history AS
        SELECT BusinessEntityID::BIGINT AS rep_id,
               QuotaDate::TIMESTAMP     AS quota_date,
               SalesQuota::DOUBLE       AS quota
        FROM {q('Sales_SalesPersonQuotaHistory.csv')}
    """)

    con.execute(f"""
        CREATE TABLE territory AS
        SELECT TerritoryID::INT      AS territory_id,
               Name                 AS territory,
               CountryRegionCode    AS country,
               "Group"              AS region
        FROM {q('Sales_SalesTerritory.csv')}
    """)

    con.execute(f"""
        CREATE TABLE territory_history AS
        SELECT BusinessEntityID::BIGINT AS rep_id,
               TerritoryID::INT         AS territory_id,
               StartDate::TIMESTAMP     AS start_date,
               EndDate::TIMESTAMP       AS end_date
        FROM {q('Sales_SalesTerritoryHistory.csv')}
    """)

    con.execute(f"""
        CREATE TABLE person AS
        SELECT BusinessEntityID::BIGINT AS business_entity_id,
               FirstName                AS first_name,
               LastName                 AS last_name
        FROM read_csv('{CSV / 'Person_Person.csv'}',
                      header=true, auto_detect=true,
                      columns={{'BusinessEntityID':'BIGINT','PersonType':'VARCHAR','NameStyle':'BOOLEAN',
                                'Title':'VARCHAR','FirstName':'VARCHAR','MiddleName':'VARCHAR',
                                'LastName':'VARCHAR','Suffix':'VARCHAR','EmailPromotion':'INT',
                                'AdditionalContactInfo':'VARCHAR','Demographics':'VARCHAR',
                                'rowguid':'VARCHAR','ModifiedDate':'TIMESTAMP'}})
    """)

    con.execute(f"""
        CREATE TABLE employee AS
        SELECT BusinessEntityID::BIGINT AS business_entity_id,
               JobTitle                 AS job_title,
               HireDate::TIMESTAMP      AS hire_date,
               OrganizationLevel::INT   AS org_level
        FROM read_csv('{CSV / 'HumanResources_Employee.csv'}',
                      header=true, auto_detect=true,
                      columns={{'BusinessEntityID':'BIGINT','NationalIDNumber':'VARCHAR','LoginID':'VARCHAR',
                                'OrganizationNode':'VARCHAR','OrganizationLevel':'INT','JobTitle':'VARCHAR',
                                'BirthDate':'TIMESTAMP','MaritalStatus':'VARCHAR','Gender':'VARCHAR',
                                'HireDate':'TIMESTAMP','SalariedFlag':'BOOLEAN','VacationHours':'INT',
                                'SickLeaveHours':'INT','CurrentFlag':'BOOLEAN','rowguid':'VARCHAR',
                                'ModifiedDate':'TIMESTAMP'}})
    """)

    con.execute(f"""
        CREATE TABLE product AS
        SELECT ProductID::BIGINT          AS product_id,
               Name                       AS product,
               ProductSubcategoryID::INT  AS subcategory_id,
               StandardCost::DOUBLE       AS standard_cost,
               ListPrice::DOUBLE          AS list_price
        FROM {q('Production_Product.csv')}
    """)

    con.execute(f"""
        CREATE TABLE product_subcategory AS
        SELECT ProductSubcategoryID::INT AS subcategory_id,
               Name                       AS subcategory,
               ProductCategoryID::INT     AS category_id
        FROM {q('Production_ProductSubcategory.csv')}
    """)

    con.execute(f"""
        CREATE TABLE product_category AS
        SELECT ProductCategoryID::INT AS category_id,
               Name                   AS category
        FROM {q('Production_ProductCategory.csv')}
    """)

    con.execute(f"""
        CREATE TABLE customer AS
        SELECT CustomerID::BIGINT AS customer_id,
               PersonID::BIGINT   AS person_id,
               StoreID::BIGINT    AS store_id,
               TerritoryID::INT   AS territory_id
        FROM {q('Sales_Customer.csv')}
    """)

    con.execute(f"""
        CREATE TABLE store AS
        SELECT BusinessEntityID::BIGINT AS store_id,
               Name                     AS store_name,
               SalesPersonID::BIGINT    AS salesperson_id
        FROM read_csv('{CSV / 'Sales_Store.csv'}',
                      header=true, auto_detect=true,
                      columns={{'BusinessEntityID':'BIGINT','Name':'VARCHAR','SalesPersonID':'BIGINT',
                                'Demographics':'VARCHAR','rowguid':'VARCHAR','ModifiedDate':'TIMESTAMP'}})
    """)

    # ---- derived tables ---------------------------------------------------
    # Reseller orders only: an online order carries no salesperson, so it cannot
    # be attributed to a rep. Those orders stay in order_header for reconciliation.
    con.execute("""
        CREATE TABLE sales AS
        WITH rep_territory AS (
            SELECT h.rep_id,
                   h.territory_id,
                   h.start_date,
                   COALESCE(h.end_date, TIMESTAMP '9999-12-31') AS end_date
            FROM territory_history h
        )
        SELECT o.order_id,
               o.order_date,
               DATE_TRUNC('month', o.order_date)::DATE AS order_month,
               DATE_TRUNC('quarter', o.order_date)::DATE AS order_quarter,
               o.customer_id,
               o.salesperson_id                                   AS rep_id,
               p.first_name || ' ' || p.last_name                 AS rep_name,
               e.job_title                                        AS rep_title,
               COALESCE(rt.territory_id, o.territory_id)          AS territory_id,
               t.territory,
               t.region,
               c.store_id,
               s.store_name,
               o.subtotal,
               o.tax,
               o.freight,
               o.total_due
        FROM order_header o
        JOIN salesperson sp       ON sp.rep_id = o.salesperson_id
        LEFT JOIN person p        ON p.business_entity_id = o.salesperson_id
        LEFT JOIN employee e      ON e.business_entity_id = o.salesperson_id
        LEFT JOIN rep_territory rt
               ON rt.rep_id = o.salesperson_id
              AND o.order_date >= rt.start_date
              AND o.order_date <  rt.end_date
        LEFT JOIN territory t     ON t.territory_id = COALESCE(rt.territory_id, o.territory_id)
        LEFT JOIN customer c      ON c.customer_id = o.customer_id
        LEFT JOIN store s         ON s.store_id = c.store_id
        WHERE o.salesperson_id IS NOT NULL
    """)

    con.execute("""
        CREATE TABLE order_lines AS
        SELECT d.order_id,
               s.order_date,
               s.rep_id,
               s.rep_name,
               s.territory,
               d.product_id,
               pr.product,
               sc.subcategory,
               ca.category,
               d.quantity,
               d.unit_price,
               d.discount,
               d.line_total
        FROM order_detail d
        JOIN sales s            ON s.order_id = d.order_id
        LEFT JOIN product pr    ON pr.product_id = d.product_id
        LEFT JOIN product_subcategory sc ON sc.subcategory_id = pr.subcategory_id
        LEFT JOIN product_category ca    ON ca.category_id = sc.category_id
    """)

    # Quota periods. The quota dates in this export are quarter boundaries with
    # jitter (2012-05-30, 2013-05-30, 2014-03-01), so a period is the window
    # between one rep's quota date and the next, not a calendar quarter.
    # A rep's first row has no earlier date: that period is partial and is
    # excluded from attainment rather than being given a made-up start.
    con.execute("""
        CREATE TABLE quota AS
        WITH ordered AS (
            SELECT rep_id,
                   quota_date,
                   quota,
                   LAG(quota_date) OVER (PARTITION BY rep_id ORDER BY quota_date) AS prev_date
            FROM quota_history
        )
        SELECT rep_id,
               quota_date                                  AS period_end,
               prev_date                                   AS period_start,
               quota,
               DATE_DIFF('day', prev_date, quota_date)      AS period_days,
               prev_date IS NULL                            AS is_first,
               prev_date IS NOT NULL
                 AND DATE_DIFF('day', prev_date, quota_date) BETWEEN 80 AND 100 AS is_quarter
        FROM ordered
    """)

    # One row per rep per quota period, with the revenue booked inside it.
    # Every SQL file reads from this view, so the period rule is defined once.
    con.execute("""
        CREATE VIEW rep_quarters AS
        SELECT q.rep_id,
               r.rep_name,
               q.period_start,
               q.period_end,
               q.quota,
               COALESCE(SUM(s.subtotal), 0)                      AS revenue,
               COUNT(s.order_id)                                 AS orders,
               ROUND(100.0 * COALESCE(SUM(s.subtotal), 0) / q.quota, 1) AS attainment_pct,
               COALESCE(SUM(s.subtotal), 0) >= q.quota            AS hit_quota
        FROM quota q
        JOIN (SELECT DISTINCT rep_id, rep_name FROM sales) r USING (rep_id)
        LEFT JOIN sales s
               ON s.rep_id = q.rep_id
              AND s.order_date > q.period_start
              AND s.order_date <= q.period_end
        WHERE q.is_quarter
        GROUP BY 1, 2, 3, 4, 5
    """)

    counts = {
        t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        for t in ["order_header", "order_detail", "sales", "order_lines", "quota", "salesperson"]
    }
    for k, v in counts.items():
        print(f"{k:15s} {v:>8,}")

    recon = con.execute("""
        SELECT SUM(subtotal) FILTER (WHERE salesperson_id IS NULL) AS online_revenue,
               SUM(subtotal) FILTER (WHERE salesperson_id IS NOT NULL) AS rep_revenue,
               SUM(subtotal) AS total_revenue
        FROM order_header
    """).fetchone()
    print(f"online revenue  {recon[0]:>14,.2f}")
    print(f"rep revenue     {recon[1]:>14,.2f}")
    print(f"total revenue   {recon[2]:>14,.2f}")

    con.close()
    print(f"wrote {DB}")


if __name__ == "__main__":
    main()
