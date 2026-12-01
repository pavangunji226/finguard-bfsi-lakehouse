# Day 2 Setup Guide: FinGuard BFSI Repo Skeleton, Data Generation & Architecture Notes

This document records everything completed on **Day 2**—from installing **Azure Storage Explorer** and building the **FinGuard** repository skeleton to generating our **4 interdependent BFSI datasets**, understanding **Data Profiling**, **Scale Testing**, and **Hybrid ADF + PostgreSQL** ingestion, and pushing this guide to GitHub.

---

## 1. Desktop Tools Installed

| Tool | Source | Why We Installed It |
| :--- | :--- | :--- |
| **Microsoft Azure Storage Explorer (`v1.47.1`)** + **`.NET 10.0.14`** | Official Microsoft Download (`Windows x64`) | Desktop GUI to browse **ADLS Gen2** like Windows Explorer—drag-and-drop files into `landing/` and inspect Delta `_delta_log/` folders and streaming `checkpoints/` without slow web portal navigation. |
| **Power BI Desktop** *(Optional / Microsoft Store)* | Microsoft Store (Free) | Connects to **Databricks SQL Serverless** on Day 3+ to build Fraud & AML dashboards locally for free. |

---

## 2. Repository Folder Skeleton & `pyproject.toml`

We created the full production folder structure inside `C:\pavan\finguard-bfsi-lakehouse`:

```cmd
cd /d C:\pavan\finguard-bfsi-lakehouse
.\.venv\Scripts\activate
mkdir src\finguard\ingestion src\finguard\transforms src\finguard\pipelines src\finguard\ml src\finguard\agents sql tests data\sample_landing
type nul > src\finguard\__init__.py
type nul > src\finguard\ingestion\__init__.py
type nul > src\finguard\transforms\__init__.py
type nul > tests\__init__.py
```

- **`type nul > ...`**: Windows Command Prompt shortcut to create empty `__init__.py` files so Python treats `src/finguard/` as an importable package.
- **`.gitignore` update:** Added `data/` on its own line below `.databricks/` so future large sample datasets stay local and are never pushed to GitHub.
- **`pyproject.toml`:** Created at the project root (`C:\pavan\finguard-bfsi-lakehouse\pyproject.toml`) to configure Python `3.11`, `pytest` (`pythonpath = ["src"]`, `testpaths = ["tests"]`), and `ruff` linting rules (`E`, `F`, `I`).

---

## 3. Generating the 4 Interdependent BFSI Datasets

We installed **`pyarrow`** (`pip install pyarrow`) so Python can write native `.parquet` files on Windows without requiring Hadoop `winutils.exe`, then created **`src\finguard\ingestion\generate_bfsi_data.py`** using `faker` (`en_IN` locale).

Running the generator:
```cmd
python src\finguard\ingestion\generate_bfsi_data.py
```

Produced **4 linked datasets** in `data\sample_landing\`:

| File | Source Role | Row Count | Key Link & Built-in Test Anomalies |
| :--- | :--- | :--- | :--- |
| `customer_kyc.json` | Source 2: Customer KYC & Credit Bureau (Nested JSON) | **500** | Root `customer_id` (`CUST-0001`..`CUST-0500`), nested `address` & `credit_profile`, PII (`email`, `phone`, `gov_id`). |
| `core_banking_accounts.parquet` | Source 1: Core Banking Ledger & Loans (Parquet) | **744** | Linked via `customer_id`; includes `ACTIVE`, `FROZEN`, `CLOSED` accounts and `credit_limit`. |
| `card_upi_events.jsonl` | Source 3: Card & UPI Stream (JSONL) | **3,000** | Linked via `account_id` + `customer_id`; includes **~2% dirty rows** (`ACC-99999`, `amount = -50.0`) and **~5% suspicious high-value international txns** (`USD`, `AE`/`SG`/`US`). |
| `fraud_disputes.csv` | Source 4: Fraud Disputes & Chargebacks (CSV + Text) | **120** | Linked to real `txn_id`s from Source 3 with unstructured `dispute_reason_text` and `resolution_status` (`CONFIRMED_FRAUD`, `FALSE_POSITIVE`, `PENDING`). |

---

## 4. Key Engineering Concepts Covered Today

### A. Why Write & Test PySpark Logic Locally (`pytest` + `chispa`)?
- Transformation files like `src/finguard/transforms/silver_rules.py` **are** the actual Databricks production code.
- By keeping business rules as pure PySpark functions and testing them locally with `pytest` + `chispa`, you catch schema typos and logic bugs in **5 seconds for \$0** instead of waiting for cloud clusters to spin up.

### B. How to Scale to Millions of Rows (Without Breaking Your Free Trial)
- **Never** generate 1 TB on a laptop and upload it over Wi-Fi.
- Once inside Azure Databricks, run a distributed PySpark generator (`spark.range(10_000_000)`) directly on the cluster to write **10M–50M+ rows** straight into ADLS Gen2 in under a minute—giving you real **Liquid Clustering, Broadcast Joins, Skew Handling, and Photon** experience for just a few dollars of trial credit.

### C. Profile First, Transform Second
- Real Data Engineers never blindly ingest data. Before writing Silver `MERGE` or Gold Star Schema SQL, always profile raw landing files for **nested schemas, duplicate keys, orphan foreign keys (`ACC-99999`), negative amounts, and domain outliers**.

### D. Hybrid Ingestion: External PostgreSQL + Azure Data Factory (ADF)
- **Cloud Postgres (AWS RDS, Supabase, Neon):** ADF's built-in **Azure Integration Runtime** connects over the internet (IP allowlisted + password in Azure Key Vault) and copies incremental rows (`WHERE updated_at > @watermark`) to ADLS `landing/`.
- **On-Premises / Local Laptop Postgres:** Install **ADF Self-Hosted Integration Runtime (SHIR)** on the local machine—it reads `localhost:5432` and pushes encrypted Parquet **outbound** over HTTPS (port 443) to ADLS Gen2 without opening inbound firewall ports.

---

## 5. Git Commits & Push to GitHub

We committed our skeleton, data generator, and this Day 2 guide to the `main` branch and pushed to `https://github.com/pavangunji226/finguard-bfsi-lakehouse`:

```cmd
git add .
git commit -m "feat: add repo skeleton, pyproject.toml, and 4-source BFSI data generator"
git push
```

After saving this file as `docs\day2_setup_guide.md`:
```cmd
git add docs/day2_setup_guide.md
git commit -m "docs: add Day 2 setup guide"
git push
```
