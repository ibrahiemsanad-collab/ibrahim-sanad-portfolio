# Data

**AdventureWorks OLTP** — the Microsoft sample database.

- **Source of the CSV export:** <https://github.com/olafusimichael/AdventureWorksCSV> (AdventureWorks 2019 CSV files, MIT licence), extracted from the official Microsoft sample database: <https://learn.microsoft.com/en-us/sql/samples/adventureworks-install-configure>
- **Licence:** MIT.
- **What it is:** a fictional bicycle manufacturer and reseller. Sales orders run 31 May 2011 to 30 June 2014.
- **Tables used:** `Sales.SalesOrderHeader`, `Sales.SalesOrderDetail`, `Sales.SalesPerson`, `Sales.SalesPersonQuotaHistory`, `Sales.SalesTerritory`, `Sales.SalesTerritoryHistory`, `Sales.Customer`, `Sales.Store`, `Person.Person`, `HumanResources.Employee`, `Production.Product`, `Production.ProductSubcategory`, `Production.ProductCategory`.

## Getting the files

```bash
mkdir -p data/csv && cd data/csv
base=https://raw.githubusercontent.com/olafusimichael/AdventureWorksCSV/main
curl -sSL "$base/Sales%20SalesOrderHeader.csv"  -o Sales_SalesOrderHeader.csv
curl -sSL "$base/Sales%20SalesOrderDetail.csv"  -o Sales_SalesOrderDetail.csv
curl -sSL "$base/Sales%20SalesPerson.csv"       -o Sales_SalesPerson.csv
curl -sSL "$base/Sales%20SalesPersonQuotaHistory.csv" -o Sales_SalesPersonQuotaHistory.csv
curl -sSL "$base/Sales%20SalesTerritory.csv"    -o Sales_SalesTerritory.csv
curl -sSL "$base/Sales%20SalesTerritoryHistory.csv"   -o Sales_SalesTerritoryHistory.csv
curl -sSL "$base/Sales%20Customer.csv"          -o Sales_Customer.csv
curl -sSL "$base/Sales%20Store.csv"             -o Sales_Store.csv
curl -sSL "$base/Person%20Person.csv"           -o Person_Person.csv
curl -sSL "$base/HumanResources%20Employee.csv" -o HumanResources_Employee.csv
curl -sSL "$base/Production%20Product.csv"      -o Production_Product.csv
curl -sSL "$base/Production%20ProductSubcategory.csv" -o Production_ProductSubcategory.csv
curl -sSL "$base/Production%20ProductCategory.csv"    -o Production_ProductCategory.csv
```

Then `python3 python/build_dataset.py` builds `data/adventureworks.duckdb`.

The CSVs and the database are gitignored: about 37 MB of source files, rebuilt by the two commands above.
