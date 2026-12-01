# Day 1 Setup Guide: FinGuard BFSI Azure Databricks Lakehouse

This document explains **every tool, software version, extension, Python library, and command** set up on Day 1 so anyone—including you a year from now—can understand *what* was installed, *why* it was needed, and *how* to resume work in seconds.

---

## 1. What We Are Building
**FinGuard** is an end-to-end **BFSI (Banking, Financial Services & Insurance)** data engineering platform on **Azure Databricks**, covering:
- **4 interdependent data sources:** Core Banking Ledger (SQL CDC), Customer KYC & Credit Bureau (REST API JSON), Card/UPI Transactions (Event Hubs live stream), and Fraud Disputes (unstructured text/files).
- **Medallion Architecture (Bronze → Silver → Gold):** Delta Lake, Delta Live Tables (DLT), SCD Type 2, Data Quality Expectations, and Unity Catalog PII masking.
- **Downstream & DevOps:** Power BI, MLflow fraud scoring, Mosaic AI Compliance Agent, VS Code + Databricks Connect, `pytest` + `chispa` unit tests, and GitHub Actions CI/CD across `dev`, `uat`, and `prod` catalogs.

---

## 2. Core Software Installed (and Why Specific Versions Were Chosen)

| Software | Installed Version | Plain-English Purpose | Why This Version (Not the Latest)? |
| :--- | :--- | :--- | :--- |
| **Java (Eclipse Temurin JDK)** | **17 (LTS)** | PySpark is a Python wrapper around Apache Spark's Java engine (JVM). Without Java, Spark cannot run locally on your laptop. | **JDK 27 / 25** lock down internal JVM APIs that Spark 3.5 relies on, causing startup crashes. Databricks Runtime 15.4 LTS uses **Java 17**. |
| **Python** | **3.11.9** (alongside 3.14.4) | Runs our PySpark code, data generators, and unit tests inside an isolated project environment. | **Python 3.14** is too new—`pyspark==3.5.3` and `databricks-connect` lack compatible binary wheels for it. Databricks Runtime 15.4 LTS uses **Python 3.11**. |
| **Git for Windows** | **2.56.1** | Tracks every code change locally and syncs our project with GitHub for CI/CD. | Standard latest stable Git release. |
| **VS Code** | Latest | Our external code editor (IDE) for writing modular `.py` and `.sql` files instead of giant notebooks. | Standard IDE supported by the official Databricks extension. |
| **Databricks CLI** | **1.28.0** | Command-line tool (`databricks`) used to validate and deploy `databricks.yml` Asset Bundles to Azure. | Latest v2 CLI required for Databricks Asset Bundles (DABs). |
| **Azure CLI** | **2.94.0** | Command-line tool (`az`) to log into Azure and manage ADLS Gen2, Key Vault, and Event Hubs from the terminal. | Latest stable Azure CLI. |

> **What is `winget`?**  
> `winget` is Windows' built-in package manager. Instead of clicking through websites and installers manually, `winget install <ID>` downloads the official installer from the publisher (Adoptium, Python.org, GitHub, Microsoft), verifies its security hash, and installs it. Microsoft's license disclaimer simply notes that the third-party publisher owns that software.

---

## 3. VS Code Extensions Installed

| Extension | Publisher | Why We Installed It |
| :--- | :--- | :--- |
| **Python** | Microsoft | Gives IntelliSense autocomplete, syntax highlighting, and lets VS Code use our `.venv` interpreter. |
| **Ruff** | Astral Software | Ultra-fast Python linter and formatter that catches syntax errors and style issues before code reaches GitHub. |
| **Databricks** | Databricks | Connects VS Code directly to your Azure Databricks workspace to sync files, run jobs, and execute Spark remotely via Databricks Connect. |
| **YAML** | Red Hat | Validates indentation and syntax for `databricks.yml` and GitHub Actions CI/CD workflow files. |

*(We also clicked **Manage → Trust** on the `finguard-bfsi-lakehouse` folder so VS Code leaves Restricted Mode and enables extensions and debugging.)*

---

## 4. Python Libraries Installed Inside `.venv`

| Library | Version | Plain-English Purpose |
| :--- | :--- | :--- |
| **`pyspark`** | `3.5.3` | Local Apache Spark engine matching Databricks Runtime 15.4 LTS so we can write and test Spark DataFrames on our laptop for free. |
| **`pytest`** | `9.2.0` | Automated testing framework that runs our unit tests in seconds before we deploy anything to Azure. |
| **`chispa`** | `0.12.0` | Helper library for `pytest` that compares expected vs. actual PySpark DataFrames cleanly (`assert_df_equality`). |
| **`faker`** | `40.63.0` | Generates realistic synthetic BFSI data (fake customer names, credit scores, card transactions, dispute text) with zero real PII. |
| **`ruff`** | `0.17.6` | Command-line linter/formatter run locally and in GitHub Actions PR checks. |

---

## 5. Every Command We Ran — Explained Line by Line

### A. Installing System Tools
```cmd
winget install EclipseAdoptium.Temurin.17.JDK
winget install Python.Python.3.11
winget install Databricks.DatabricksCLI
winget install Microsoft.AzureCLI
winget install Git.Git
```
- Each command installed one foundational tool and added it to Windows' `PATH` (so typing `java`, `databricks`, `az`, or `git` works from any folder).
- **Important:** Closing and reopening Command Prompt after `winget` is required so Windows reloads the updated `PATH`.

### B. Creating a Clean, Space-Free Project Folder & `.venv`
```cmd
mkdir C:\pavan\finguard-bfsi-lakehouse
cd /d C:\pavan\finguard-bfsi-lakehouse
git init
py -3.11 -m venv .venv
```
- **Why `C:\pavan\...` instead of `C:\Users\G Maheswara Rao\...`?** Renaming a Windows `C:\Users\<Name>` folder directly breaks installed apps. Placing projects in `C:\pavan\` keeps your paths personal, short, and **space-free** (which prevents subtle PySpark/Hadoop path issues on Windows).
- `cd /d`: Moves into the folder (even across drives).
- `git init`: Creates a hidden `.git/` folder to track version history.
- `py -3.11 -m venv .venv`: Uses the Windows Python Launcher (`py -3.11`) to create an isolated **Python 3.11 virtual environment** inside `.venv` so libraries here never clash with global Python 3.14. *(Note: `pyvenv.cfg` inside `.venv` is auto-generated and simply points to where Python 3.11 is installed—never edit it.)*

### C. Activating `.venv` & Installing Packages
```cmd
.\.venv\Scripts\activate
python -m pip install --upgrade pip
pip install pyspark==3.5.3 pytest chispa faker ruff
python -c "import pyspark, chispa, faker; print('Day 1 Local Stack Ready!')"
code .
```
- `.\.venv\Scripts\activate`: Switches your terminal to use `.venv` (confirmed by the `(.venv)` prefix). On Windows `cmd`, `activate` is a `.bat` script, so run it before pasting `pip` commands.
- `python -m pip install --upgrade pip`: Upgrades `pip` safely using `python -m` (on Windows, `pip.exe` cannot overwrite itself while running directly).
- `pip install ...`: Downloads and installs our 5 core Python libraries into `.venv\Lib\site-packages`.
- `code .`: Opens the current folder directly in VS Code.

### D. Configuring Git Author & First Commit
```cmd
git config --global user.name "Pavan Kumar"
git config --global user.email "pavangunji226@gmail.com"
git add .gitignore
git commit -m "chore: Day 1 local Python 3.11, PySpark, and Git setup"
```
- Sets your name and email globally so every GitHub commit is attributed to **Pavan Kumar**.
- Stages `.gitignore` and creates the root commit (`0543be2`).

---

## 6. Understanding `.gitignore`

Git tracks every file in your project folder by default. Because `.venv/` holds **6,000+ installed library files**, Git initially showed `6K+` untracked files. Placing `.gitignore` at the **project root** (`C:\pavan\finguard-bfsi-lakehouse\.gitignore`) tells Git to **never track or upload** those local/temporary files to GitHub:

```text
.venv/          # Local Python/PySpark environment (recreated from pyproject.toml)
__pycache__/    # Temporary compiled Python bytecode folders
.pytest_cache/  # Temporary pytest execution cache
*.pyc           # Individual compiled Python bytecode files
.databricks/    # Local Databricks CLI cache & workspace sync state
```
As soon as `.gitignore` was saved at the root, the Source Control badge in VS Code dropped from **`6K+`** to **`1`**.

---

## 7. Quick Cheat Sheet: How to Resume After 1 Year

1. Open Command Prompt (or VS Code Terminal) and activate `.venv`:
   ```cmd
   cd /d C:\pavan\finguard-bfsi-lakehouse
   .\.venv\Scripts\activate
   ```
2. Confirm you see `(.venv)` at the start of the prompt, then verify:
   ```cmd
   python --version   # Should show Python 3.11.9
   java -version      # Should show OpenJDK 17
   pytest             # Runs all local PySpark unit tests
   ```