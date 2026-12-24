"""Build the analysis database for project 3 from the AdventureWorks CSV export.

Source: AdventureWorks OLTP (Microsoft sample database), CSV export of the 2019
release, MIT licensed, from github.com/olafusimichael/AdventureWorksCSV.

Steps
1. read the purchasing, vendor and product CSVs into typed DuckDB tables
2. build `po_lines`: one row per purchase order line with vendor, product hierarchy,
   the promised date and the received / rejected quantities
3. build the `vendor_spend` view (complete orders only) used by every query
4. write data/adventureworks.duckdb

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

    con.execute(f"""
        CREATE TABLE purchase_order AS
        SELECT PurchaseOrderID::BIGINT   AS po_id,
               Status::INT               AS status,
               EmployeeID::BIGINT        AS buyer_id,
               VendorID::BIGINT          AS vendor_id,
               ShipMethodID::INT         AS ship_method_id,
               OrderDate::TIMESTAMP      AS order_date,
               ShipDate::TIMESTAMP       AS ship_date,
               SubTotal::DOUBLE          AS subtotal,
               TaxAmt::DOUBLE            AS tax,
               Freight::DOUBLE           AS freight,
               TotalDue::DOUBLE          AS total_due
        FROM {q('Purchasing_PurchaseOrderHeader.csv')}
    """)

    con.execute(f"""
        CREATE TABLE po_detail AS
        SELECT PurchaseOrderID::BIGINT      AS po_id,
               PurchaseOrderDetailID::BIGINT AS line_id,
               DueDate::TIMESTAMP           AS due_date,
               OrderQty::INT                AS order_qty,
               ProductID::BIGINT            AS product_id,
               UnitPrice::DOUBLE            AS unit_price,
               LineTotal::DOUBLE            AS line_total,
               ReceivedQty::INT             AS received_qty,
               RejectedQty::INT             AS rejected_qty
        FROM {q('Purchasing_PurchaseOrderDetail.csv')}
    """)

    con.execute(f"""
        CREATE TABLE vendor AS
        SELECT BusinessEntityID::BIGINT AS vendor_id,
               Name                     AS vendor,
               CreditRating::INT        AS credit_rating,
               PreferredVendorStatus::BOOLEAN AS preferred,
               ActiveFlag::BOOLEAN      AS active
        FROM {q('Purchasing_Vendor.csv')}
    """)

    con.execute(f"""
        CREATE TABLE product_vendor AS
        SELECT ProductID::BIGINT         AS product_id,
               BusinessEntityID::BIGINT  AS vendor_id,
               AverageLeadTime::INT      AS lead_time_days,
               StandardPrice::DOUBLE     AS standard_price,
               LastReceiptCost::DOUBLE   AS last_receipt_cost,
               MinOrderQty::INT          AS min_order_qty,
               MaxOrderQty::INT          AS max_order_qty
        FROM {q('Purchasing_ProductVendor.csv')}
    """)

    con.execute(f"""
        CREATE TABLE ship_method AS
        SELECT ShipMethodID::INT AS ship_method_id,
               Name              AS ship_method,
               ShipBase::DOUBLE  AS ship_base,
               ShipRate::DOUBLE  AS ship_rate
        FROM {q('Purchasing_ShipMethod.csv')}
    """)

    con.execute(f"""
        CREATE TABLE product AS
        SELECT ProductID::BIGINT         AS product_id,
               Name                      AS product,
               ProductSubcategoryID::INT AS subcategory_id,
               StandardCost::DOUBLE      AS standard_cost,
               ListPrice::DOUBLE         AS list_price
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

    # One row per purchase order line, with everything a spend query needs.
    con.execute("""
        CREATE TABLE po_lines AS
        SELECT d.po_id,
               d.line_id,
               h.order_date,
               DATE_TRUNC('month', h.order_date)::DATE AS order_month,
               DATE_TRUNC('quarter', h.order_date)::DATE AS order_quarter,
               h.status,
               h.vendor_id,
               v.vendor,
               v.credit_rating,
               v.preferred,
               d.product_id,
               p.product,
               sc.subcategory,
               ca.category,
               CASE
                   WHEN lower(p.product) LIKE '%tire%' OR lower(p.product) LIKE '%tube%' THEN 'Tires and tubes'
                   WHEN lower(p.product) LIKE '%rim%' OR lower(p.product) LIKE '%spoke%'
                     OR lower(p.product) LIKE '%nipple%' THEN 'Wheels and rims'
                   WHEN lower(p.product) LIKE '%pedal%' THEN 'Pedals'
                   WHEN lower(p.product) LIKE '%brake%' THEN 'Brakes'
                   WHEN lower(p.product) LIKE '%saddle%' OR lower(p.product) LIKE '%seat post%'
                     OR lower(p.product) LIKE '%seat lug%' THEN 'Saddles and seat posts'
                   WHEN lower(p.product) LIKE '%nut%' OR lower(p.product) LIKE '%washer%'
                     OR lower(p.product) LIKE '%bolt%' OR lower(p.product) LIKE '%ring%'
                     OR lower(p.product) LIKE '%race%' OR lower(p.product) LIKE '%bearing%'
                     OR lower(p.product) LIKE '%headset%' THEN 'Fasteners and bearings'
                   WHEN lower(p.product) LIKE '%crankarm%' OR lower(p.product) LIKE '%chain%'
                     OR lower(p.product) LIKE '%freewheel%' OR lower(p.product) LIKE '%derailleur%'
                     OR lower(p.product) LIKE '%pulley%' OR lower(p.product) LIKE '%spindle%'
                     OR lower(p.product) LIKE '%axle%' THEN 'Drivetrain'
                   WHEN lower(p.product) LIKE '%frame%' THEN 'Frames'
                   WHEN lower(p.product) LIKE '%paint%' OR lower(p.product) LIKE '%decal%' THEN 'Paint and finish'
                   WHEN lower(p.product) LIKE '%metal%' OR lower(p.product) LIKE '%sheet%'
                     OR lower(p.product) LIKE '%plate%' OR lower(p.product) LIKE '%bar%'
                     OR lower(p.product) LIKE '%angle%' THEN 'Raw metal'
                   WHEN lower(p.product) LIKE '%grip%' THEN 'Grips'
                   ELSE 'Other'
               END                                        AS part_family,
               d.order_qty,
               d.unit_price,
               d.line_total,
               d.received_qty,
               d.rejected_qty,
               d.due_date,
               DATE_DIFF('day', h.order_date, h.ship_date) AS ship_days,
               DATE_DIFF('day', h.order_date, d.due_date)  AS promised_days,
               DATE_DIFF('day', d.due_date, h.ship_date)   AS slack_days
        FROM po_detail d
        JOIN purchase_order h USING (po_id)
        LEFT JOIN vendor v  ON v.vendor_id = h.vendor_id
        LEFT JOIN product p ON p.product_id = d.product_id
        LEFT JOIN product_subcategory sc ON sc.subcategory_id = p.subcategory_id
        LEFT JOIN product_category ca    ON ca.category_id = sc.category_id
    """)

    # Complete orders only (status 4). Pending, approved and rejected orders are
    # money committed or money withdrawn, not spend that happened.
    con.execute("""
        CREATE VIEW vendor_spend AS
        SELECT vendor_id,
               vendor,
               COUNT(DISTINCT po_id)              AS orders,
               COUNT(*)                           AS lines,
               COUNT(DISTINCT product_id)         AS products,
               SUM(line_total)                    AS spend,
               SUM(order_qty)                     AS units,
               SUM(rejected_qty)                  AS rejected_units,
               AVG(ship_days)                     AS avg_ship_days
        FROM po_lines
        WHERE status = 4
        GROUP BY 1, 2
    """)

    for t in ["purchase_order", "po_detail", "po_lines", "vendor", "product_vendor"]:
        n = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print(f"{t:16s} {n:>7,}")

    status = con.execute("""
        SELECT status, COUNT(DISTINCT po_id) AS orders, COUNT(*) AS lines, SUM(line_total) AS spend
        FROM po_lines GROUP BY 1 ORDER BY 1
    """).fetchall()
    for s in status:
        print(f"status {s[0]}: {s[1]:>5,} orders  {s[2]:>5,} lines  {s[3]:>15,.2f}")
    print(f"vendors with spend: {con.execute('SELECT COUNT(*) FROM vendor_spend').fetchone()[0]}")
    con.close()
    print(f"wrote {DB}")


if __name__ == "__main__":
    main()
