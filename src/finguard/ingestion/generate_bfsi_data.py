import csv
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
from faker import Faker

fake = Faker("en_IN")
Faker.seed(42)
random.seed(42)

OUT_DIR = Path("data/sample_landing")
OUT_DIR.mkdir(parents=True, exist_ok=True)
NOW = datetime(2026, 12, 1, 12, 0, 0)


def generate_customers(n: int = 500) -> list[dict]:
    """Source 2: Customer KYC & Credit Bureau (Nested JSON)."""
    customers = []
    for i in range(1, n + 1):
        cust = {
            "customer_id": f"CUST-{i:04d}",
            "full_name": fake.name(),
            "email": fake.email(),
            "phone": fake.phone_number(),
            "gov_id": f"{random.choice('ABCDE')}{random.randint(1000,9999)}P",
            "address": {
                "city": fake.city(),
                "state": fake.state(),
                "pincode": fake.postcode(),
            },
            "credit_profile": {
                "credit_score": random.randint(520, 880),
                "kyc_tier": random.choices(["FULL_KYC", "MIN_KYC"], weights=[0.8, 0.2])[0],
                "pep_flag": random.random() < 0.03,
            },
            "last_verified_at": (NOW - timedelta(days=random.randint(1, 180))).isoformat(),
        }
        customers.append(cust)

    with open(OUT_DIR / "customer_kyc.json", "w", encoding="utf-8") as f:
        json.dump(customers, f, indent=2)
    return customers


def generate_accounts(customers: list[dict]) -> list[dict]:
    """Source 1: Core Banking Ledger & Loans (Parquet)."""
    accounts = []
    acc_num = 1
    for c in customers:
        for _ in range(random.randint(1, 2)):
            prod = random.choice(["SAVINGS", "CREDIT_CARD", "PERSONAL_LOAN"])
            limit = round(random.uniform(50000, 500000), 2) if prod != "SAVINGS" else 0.0
            accounts.append(
                {
                    "account_id": f"ACC-{acc_num:05d}",
                    "customer_id": c["customer_id"],
                    "product_type": prod,
                    "current_balance": round(random.uniform(1000, 250000), 2),
                    "credit_limit": limit,
                    "account_status": random.choices(
                        ["ACTIVE", "FROZEN", "CLOSED"], weights=[0.90, 0.06, 0.04]
                    )[0],
                    "updated_at": (NOW - timedelta(minutes=random.randint(5, 1440))).isoformat(),
                }
            )
            acc_num += 1

    table = pa.Table.from_pylist(accounts)
    pq.write_table(table, OUT_DIR / "core_banking_accounts.parquet")
    return accounts


def generate_transactions(accounts: list[dict], n: int = 3000) -> list[dict]:
    """Source 3: Card Swipes & UPI Stream (JSONL, includes intentional dirty & fraud rows)."""
    txns = []
    mccs = ["5411", "5812", "5999", "4111", "6011", "7995"]
    with open(OUT_DIR / "card_upi_events.jsonl", "w", encoding="utf-8") as f:
        for i in range(1, n + 1):
            acc = random.choice(accounts)
            is_dirty = random.random() < 0.02  # 2% bad records to test Silver Quarantine
            is_suspicious = random.random() < 0.05

            txn = {
                "txn_id": f"TXN-{i:06d}",
                "account_id": "ACC-99999" if is_dirty else acc["account_id"],
                "customer_id": acc["customer_id"],
                "merchant_id": f"MRC-{random.randint(100, 999)}",
                "mcc_code": random.choice(mccs),
                "amount": -50.0 if is_dirty else round(
                    random.uniform(80000, 250000) if is_suspicious else random.uniform(50, 15000),
                    2,
                ),
                "currency": "USD" if is_suspicious else "INR",
                "geo_country": random.choice(["AE", "SG", "US"]) if is_suspicious else "IN",
                "device_id": f"DEV-{random.randint(1000, 9999)}",
                "txn_ts": (NOW - timedelta(minutes=random.randint(0, 720))).isoformat(),
            }
            txns.append(txn)
            f.write(json.dumps(txn) + "\n")
    return txns


def generate_disputes(txns: list[dict], n: int = 120) -> None:
    """Source 4: Fraud Disputes & Chargebacks (CSV with unstructured text)."""
    narratives = [
        "Cardholder reports unauthorized international POS swipe while card was in possession.",
        "Duplicate UPI debit occurred after merchant terminal timed out.",
        "Customer claims phishing link compromised OTP; requesting immediate chargeback.",
        "Unrecognized online gambling MCC charge; account temporarily frozen.",
        "Customer forgot recurring subscription; confirmed legitimate after callback.",
    ]
    sampled_txns = random.sample([t for t in txns if t["amount"] > 0], n)
    with open(OUT_DIR / "fraud_disputes.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "dispute_id",
                "txn_id",
                "account_id",
                "customer_id",
                "dispute_reason_text",
                "resolution_status",
                "filed_ts",
            ],
        )
        writer.writeheader()
        for idx, t in enumerate(sampled_txns, 1):
            text = random.choice(narratives)
            status = "FALSE_POSITIVE" if "legitimate" in text else random.choice(
                ["CONFIRMED_FRAUD", "PENDING"]
            )
            writer.writerow(
                {
                    "dispute_id": f"DSP-{idx:04d}",
                    "txn_id": t["txn_id"],
                    "account_id": t["account_id"],
                    "customer_id": t["customer_id"],
                    "dispute_reason_text": text,
                    "resolution_status": status,
                    "filed_ts": (NOW + timedelta(minutes=random.randint(10, 300))).isoformat(),
                }
            )


if __name__ == "__main__":
    custs = generate_customers(500)
    accs = generate_accounts(custs)
    txns = generate_transactions(accs, 3000)
    generate_disputes(txns, 120)
    print(
        f"Generated: {len(custs)} customers, {len(accs)} accounts, "
        f"{len(txns)} txns, 120 disputes in {OUT_DIR}"
    )