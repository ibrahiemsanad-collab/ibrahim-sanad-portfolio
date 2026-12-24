# Data

**AdventureWorks OLTP** — the Microsoft sample database, the purchasing side of it.

- **Source of the CSV export:** <https://github.com/olafusimichael/AdventureWorksCSV> (AdventureWorks 2019 CSV files, MIT licence), extracted from the official Microsoft sample database: <https://learn.microsoft.com/en-us/sql/samples/adventureworks-install-configure>
- **Licence:** MIT.
- **What it is:** a fictional bicycle manufacturer and reseller. Purchase orders run 16 April 2011 to 19 July 2014.
- **Tables used:** `Purchasing.PurchaseOrderHeader`, `Purchasing.PurchaseOrderDetail`, `Purchasing.Vendor`, `Purchasing.vVendorWithAddresses`, `Purchasing.ProductVendor`, `Purchasing.ShipMethod`, `Production.Product`, `Production.ProductSubcategory`, `Production.ProductCategory`.

## Getting the files

```bash
mkdir -p data/csv && cd data/csv
base=https://raw.githubusercontent.com/olafusimichael/AdventureWorksCSV/main
curl -sSL "$base/Purchasing%20PurchaseOrderHeader.csv" -o Purchasing_PurchaseOrderHeader.csv
curl -sSL "$base/Purchasing%20PurchaseOrderDetail.csv" -o Purchasing_PurchaseOrderDetail.csv
curl -sSL "$base/Purchasing%20Vendor.csv"              -o Purchasing_Vendor.csv
curl -sSL "$base/Purchasing%20vVendorWithAddresses.csv" -o Purchasing_vVendorWithAddresses.csv
curl -sSL "$base/Purchasing%20ProductVendor.csv"       -o Purchasing_ProductVendor.csv
curl -sSL "$base/Purchasing%20ShipMethod.csv"          -o Purchasing_ShipMethod.csv
curl -sSL "$base/Production%20Product.csv"             -o Production_Product.csv
curl -sSL "$base/Production%20ProductSubcategory.csv"  -o Production_ProductSubcategory.csv
curl -sSL "$base/Production%20ProductCategory.csv"     -o Production_ProductCategory.csv
```

Then `python3 python/build_dataset.py` builds `data/adventureworks.duckdb`.

The CSVs and the database are gitignored: they are rebuilt by the commands above.
