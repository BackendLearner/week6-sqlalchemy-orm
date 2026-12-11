# Week 6 Assessment – SQLAlchemy 2.0 and Alembic

## Project Overview

This project implements SQLAlchemy 2.0 ORM models and database operations using the ClimbRisk database schema created during Week 5.

The project uses MySQL and SQLAlchemy to manage database tables, relationships, queries, and repository operations. Alembic is used to manage database schema changes through migrations.

A separate database named `climbrisk_orm` is used so that the original Week 5 database remains unchanged.

## Technologies Used

- Python
- MySQL 8
- SQLAlchemy 2.x
- Alembic
- PyMySQL
- pytest
- python-dotenv

## Project Structure

```text
week6-orm/
│
├── migrations/
│   ├── versions/
│   │   ├── 2801ed822f94_create_initial_tables.py
│   │   ├── 32bf0b59cf9e_add_updated_at_to_contracts.py
│   │   ├── 9f446084f5e0_add_composite_index_to_payouts.py
│   │   └── a35945ba558c_add_is_active_to_companies.py
│   │
│   ├── env.py
│   └── script.py.mako
│
├── models.py
├── database.py
├── queries.py
├── repository.py
├── test_repository.py
├── n_plus_one.py
├── check_db.py
├── alembic.ini
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## Database Schema

The project contains five tables:

1. **companies** – Stores company information.
2. **portfolios** – Stores portfolios belonging to companies.
3. **assets** – Stores assets belonging to portfolios.
4. **contracts** – Stores contracts associated with assets.
5. **payouts** – Stores payouts associated with contracts.

### Relationships

- One Company can have many Portfolios.
- One Portfolio can have many Assets.
- One Asset can have many Contracts.
- One Contract can have many Payouts.

The models use SQLAlchemy 2.0 typed mappings with `Mapped[]` and `mapped_column()`.

Relationships are defined using `relationship()` and `back_populates` to support bidirectional navigation.

Money-related columns use `DECIMAL(15,2)` in MySQL and Python `Decimal` values.

## 1. Setup Instructions

### Create and activate a virtual environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Install dependencies

```powershell
pip install -r requirements.txt
```

### Configure the database connection

Create the MySQL database:

```sql
CREATE DATABASE climbrisk_orm;
```

Create a `.env` file in the project root directory and add:

```env
DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/climbrisk_orm
```

Replace `YOUR_PASSWORD` with your local MySQL password.

The project uses `python-dotenv` to load the database connection URL from the `.env` file.

Do not commit database passwords or other secrets to Git.

### Verify the database connection

```powershell
python check_db.py
```

Expected result:

```text
Connected database: climbrisk_orm
```

## 2. SQLAlchemy Models

The `models.py` file contains ORM models for all five database tables.

The models include:

- Primary keys and foreign keys.
- Unique constraints.
- Check constraints.
- Default values.
- Timestamp columns.
- Relationships using `back_populates`.
- Appropriate SQL data types.

The database structure follows the Week 5 schema.

## 3. Alembic Migrations

Alembic is used to manage database schema changes without manually recreating the database tables.

### Initial Migration

Revision:

`2801ed822f94`

Created the following tables:

- companies
- portfolios
- assets
- contracts
- payouts

The initial migration includes the required primary keys, foreign keys, unique constraints, check constraints, and default values.

### Migration 1 – Add updated_at to contracts

Revision:

`32bf0b59cf9e`

Added the `updated_at` timestamp column to the `contracts` table.

### Migration 2 – Add Composite Index to payouts

Revision:

`9f446084f5e0`

Created a composite index on:

```sql
(contract_id, payout_date)
```

Index name:

```text
ix_payouts_contract_id_payout_date
```

This index supports queries that filter payouts by contract and order or filter them by payout date.

**MySQL foreign key consideration:**

During downgrade testing, MySQL returned an error because the composite index was also supporting the foreign key on `payouts.contract_id`.

To resolve this, the downgrade migration first creates a replacement index on `contract_id`, then removes the composite index.

During upgrade, the composite index is created first, and the temporary replacement index is removed afterward.

This ensures that MySQL always has an index available to support the foreign key.

### Migration 3 – Add is_active to companies

Revision:

`a35945ba558c`

Added the `is_active` Boolean column to the `companies` table with a default value of `true`.

### Migration Testing

The following sequence was tested:

1. Upgrade all migrations.
2. Downgrade to the initial migration.
3. Upgrade all migrations again.

#### A. Upgrade

Command:

```powershell
alembic upgrade head
```

Output:

```text
INFO  [alembic.runtime.migration] Context impl MySQLImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade 2801ed822f94 -> 32bf0b59cf9e, add updated_at to contracts
INFO  [alembic.runtime.migration] Running upgrade 32bf0b59cf9e -> 9f446084f5e0, add composite index to payouts
INFO  [alembic.runtime.migration] Running upgrade 9f446084f5e0 -> a35945ba558c, add is_active to companies
```

Result: All migrations were successfully applied.

#### B. Downgrade

Command:

```powershell
alembic downgrade 2801ed822f94
```

Output:

```text
INFO  [alembic.runtime.migration] Context impl MySQLImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
INFO  [alembic.runtime.migration] Running downgrade a35945ba558c -> 9f446084f5e0, add is_active to companies
INFO  [alembic.runtime.migration] Running downgrade 9f446084f5e0 -> 32bf0b59cf9e, add composite index to payouts
INFO  [alembic.runtime.migration] Running downgrade 32bf0b59cf9e -> 2801ed822f94, add updated_at to contracts
```

Result: All three migrations were successfully reversed.

#### C. Upgrade Again

Command:

```powershell
alembic upgrade head
```

Output:

```text
INFO  [alembic.runtime.migration] Context impl MySQLImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade 2801ed822f94 -> 32bf0b59cf9e, add updated_at to contracts
INFO  [alembic.runtime.migration] Running upgrade 32bf0b59cf9e -> 9f446084f5e0, add composite index to payouts
INFO  [alembic.runtime.migration] Running upgrade 9f446084f5e0 -> a35945ba558c, add is_active to companies
```

Result: All migrations were successfully applied again.

#### D. Final Migration Verification

Command:

```powershell
alembic current
```

Output:

```text
INFO  [alembic.runtime.migration] Context impl MySQLImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
a35945ba558c (head)
```

The database is currently at the latest migration revision.

#### E. Composite Index Verification

Command:

```powershell
python -c "from database import engine; from sqlalchemy import inspect; print(inspect(engine).get_indexes('payouts'))"
```

Verified output:

```text
[{'name': 'ix_payouts_contract_id_payout_date',
  'column_names': ['contract_id', 'payout_date'],
  'unique': False}]
```

The final database contains the expected composite index.

### Review of Autogenerated Migrations

Before applying autogenerated migrations, I reviewed the generated migration files.

The review included:

- Table and column names.
- Column data types and nullability.
- Primary key and foreign key constraints.
- Unique and check constraints.
- Default values.
- Upgrade operations.
- Downgrade operations.

I also reviewed the generated index migration and adjusted its upgrade and downgrade operations to handle MySQL foreign key index requirements.

## 4. SQLAlchemy 2.0 Queries

The `queries.py` file contains 10 SQLAlchemy 2.0 queries rewritten from the Week 4 SQL queries.

The queries use the modern `select()` statement instead of the legacy `session.query()` API.

### Queries Implemented

| Query | Description | SQL Concepts |
|---|---|---|
| 1 | Retrieve all companies | SELECT |
| 2 | Retrieve a company by name | WHERE |
| 3 | Retrieve assets sorted by asset value | ORDER BY DESC |
| 4 | Retrieve the top five assets | LIMIT |
| 5 | Retrieve portfolios with company names | INNER JOIN |
| 6 | Retrieve portfolios with their assets, including empty portfolios | LEFT JOIN |
| 7 | Retrieve contracts with asset details | INNER JOIN |
| 8 | Retrieve contracts with their payouts, including contracts without payouts | LEFT JOIN |
| 9 | Count assets in each city | COUNT, GROUP BY |
| 10 | Calculate total asset value in each city | SUM, GROUP BY |

### SQL Logging

SQLAlchemy SQL logging is enabled using `echo=True` in `database.py`.

This displays the actual SQL statements generated by SQLAlchemy when executing the queries.

To run the queries:

```powershell
python queries.py
```

### Week 4 SQL vs SQLAlchemy 2.0 vs Generated SQL

The following table shows how the original SQL queries are rewritten using SQLAlchemy 2.0 and the SQL generated by SQLAlchemy.

| Query | Week 4 SQL concept | SQLAlchemy 2.0 concept | Generated SQL concept |
|---|---|---|---|
| 1 | SELECT all companies | `select(Company)` | SELECT FROM companies |
| 2 | WHERE company name | `select(Company).where(...)` | SELECT with WHERE |
| 3 | ORDER BY asset value | `select(Asset).order_by(...)` | SELECT with ORDER BY |
| 4 | LIMIT 5 assets | `select(Asset).limit(5)` | SELECT with LIMIT |
| 5 | INNER JOIN companies and portfolios | `select(...).join(...)` | INNER JOIN |
| 6 | LEFT JOIN portfolios and assets | `select(...).outerjoin(...)` | LEFT OUTER JOIN |
| 7 | INNER JOIN assets and contracts | `select(...).join(...)` | INNER JOIN |
| 8 | LEFT JOIN contracts and payouts | `select(...).outerjoin(...)` | LEFT OUTER JOIN |
| 9 | COUNT assets by city | `func.count()` with `group_by()` | COUNT and GROUP BY |
| 10 | SUM asset values by city | `func.sum()` with `group_by()` | SUM and GROUP BY |

### Generated SQL Examples

The following examples are from the SQLAlchemy engine output.

**Query 1 – Retrieve all companies**

```sql
SELECT companies.company_id,
       companies.company_name,
       companies.email,
       companies.created_at,
       companies.is_active
FROM companies;
```

**Query 5 – INNER JOIN portfolios and companies**

```sql
SELECT portfolios.portfolio_name,
       companies.company_name
FROM portfolios
INNER JOIN companies
ON portfolios.company_id = companies.company_id;
```

**Query 6 – LEFT JOIN portfolios and assets**

```sql
SELECT portfolios.portfolio_name,
       assets.asset_name,
       assets.city
FROM portfolios
LEFT OUTER JOIN assets
ON portfolios.portfolio_id = assets.portfolio_id;
```

**Query 8 – LEFT JOIN contracts and payouts**

```sql
SELECT contracts.contract_id,
       contracts.status,
       contracts.premium,
       payouts.payout_id,
       payouts.amount
FROM contracts
LEFT OUTER JOIN payouts
ON contracts.contract_id = payouts.contract_id;
```

**Query 9 – Count assets by city**

```sql
SELECT assets.city,
       count(assets.asset_id) AS total_assets
FROM assets
GROUP BY assets.city;
```

**Query 10 – Calculate total asset value by city**

```sql
SELECT assets.city,
       sum(assets.asset_value) AS total_asset_value
FROM assets
GROUP BY assets.city;
```

### Query Execution Results

The queries were executed against the `climbrisk_orm` database.

Results from Query 9:

| City | Total Assets |
|---|---:|
| Mumbai | 2 |
| Pune | 2 |
| Delhi | 2 |
| Bangalore | 2 |
| Chennai | 2 |
| Hyderabad | 2 |

Results from Query 10:

| City | Total Asset Value |
|---|---:|
| Mumbai | 8,500,000.00 |
| Pune | 10,500,000.00 |
| Delhi | 21,000,000.00 |
| Bangalore | 19,500,000.00 |
| Chennai | 18,000,000.00 |
| Hyderabad | 10,000,000.00 |

Query 6 also returns the `Empty Portfolio` with `None` values for asset name and city. This confirms that the LEFT JOIN includes portfolios even when they do not have associated assets.

Query 8 successfully executes the LEFT JOIN between contracts and payouts. The result rows still need to be printed in the script for easier output verification.

**Current status:** Queries 1–7 and 9–10 have been executed successfully. Query 8 executes successfully, and its result printing is being completed.

## 5. Contract Repository

The `repository.py` file contains the `ContractRepository` class.

It accepts a SQLAlchemy `Session` and keeps database operations separate from other application logic.

The repository provides the following methods:

- `get_by_id()` – Retrieves a contract using its ID.
- `list_by_asset()` – Retrieves contracts belonging to a particular asset.
- `add_payout()` – Adds a payout to a contract.

The repository does not depend on Flask.

### Running Repository Tests

The `test_repository.py` file contains pytest tests for repository operations.

Run the tests using:

```powershell
python -m pytest -v test_repository.py
```

### Test Results

Output:

```text
collected 5 items

test_repository.py::test_get_by_id PASSED
test_repository.py::test_get_by_id_not_found PASSED
test_repository.py::test_list_by_asset PASSED
test_repository.py::test_list_by_asset_no_contracts PASSED
test_repository.py::test_add_payout PASSED

5 passed in 0.51s
```

All five repository tests passed successfully.

The tests cover retrieving contracts, handling missing records, listing contracts by asset, and adding a payout.

## 6. N+1 Query Problem

The `n_plus_one.py` file demonstrates the N+1 query problem using contracts and payouts.

The database contains 15 contracts and 50,020 payouts.

### A. Without Eager Loading

When contracts are loaded first and their payouts are accessed individually, SQLAlchemy executes:

1. One SELECT query to retrieve all contracts.
2. Fifteen additional SELECT queries to retrieve payouts for each contract.

**Total SELECT queries: 16**

### B. With selectinload()

Using `selectinload(Contract.payouts)`, SQLAlchemy executes:

1. One SELECT query to retrieve all contracts.
2. One additional SELECT query to retrieve payouts for all contracts using an `IN` clause.

**Total SELECT queries: 2**

### C. Query Count Comparison

| Metric | Without eager loading | With selectinload() |
|---|---:|---:|
| Contracts loaded | 15 | 15 |
| Payouts loaded | 50,020 | 50,020 |
| SELECT queries | 16 | 2 |

### D. Execution Results

Command:

```powershell
python n_plus_one.py
```

Output:

```text
--- Without eager loading ---
Contracts loaded: 15
Payouts loaded: 50020
Total SELECT queries: 16

--- With selectinload ---
Contracts loaded: 15
Payouts loaded: 50020
Total SELECT queries: 2
```

### E. Conclusion

Without eager loading, SQLAlchemy executes a separate query to retrieve payouts for each contract. This results in the N+1 query problem.

Using `selectinload()` fetches the related payouts for all selected contracts in a single additional query.

In this example, eager loading reduced the SELECT query count from 16 to 2 while retrieving the same data.

This demonstrates how eager loading can reduce unnecessary database queries and improve query efficiency.

## 7. Important Concepts Learned

- SQLAlchemy 2.0 ORM models using `Mapped[]` and `mapped_column()`.
- Database relationships using `relationship()` and `back_populates`.
- SQLAlchemy `select()` statements.
- INNER JOIN and LEFT JOIN.
- GROUP BY and aggregate functions such as COUNT and SUM.
- Database sessions and transactions.
- Alembic migrations and revision management.
- Upgrade and downgrade operations.
- Composite indexes.
- Repository pattern.
- N+1 query problem.
- Eager loading using `selectinload()`.
- SQL logging using `echo=True`.

## 8. Git and Submission

Before committing, verify that the project includes:

- All five SQLAlchemy models.
- Database connection configuration.
- Alembic configuration and migration files.
- SQLAlchemy queries.
- Contract repository.
- Repository tests.
- N+1 demonstration.
- requirements.txt.
- README.md.
- .gitignore.

Check the Git status:

```powershell
git status
```

Ensure that the virtual environment, `.env` file, database credentials, and other secret files are excluded from Git.

After completing and testing the remaining SQLAlchemy queries, commit the work and push the updated code to GitHub.

Raise a pull request if required. Do not merge the pull request unless instructed.

## Conclusion

This project demonstrates how to use SQLAlchemy 2.0 for ORM-based database operations, manage schema changes with Alembic, write reusable repository methods, execute modern SQLAlchemy queries, and improve query performance using eager loading.

The project follows the existing Week 5 ClimbRisk database design and keeps the original database separate from the Week 6 ORM implementation.