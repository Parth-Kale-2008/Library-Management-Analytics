"""
Standalone Database Provisioning & Demo Seeding Script.
Run this script to initialize the SQLite database and seed full demo records.
Usage: python database/setup_db.py [--reset]
"""

import sys
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import database
import auth
from utils.sample_data import seed_demo_data


def main():
    reset = "--reset" in sys.argv
    print("=" * 60)
    print("  Library Management Analytics - Database Setup")
    print("=" * 60)

    print("\n[1/3] Initializing schema, tables, indexes, and views...")
    database.init_db()
    print("      Done.")

    print("\n[2/3] Seeding default Admin and Librarian accounts...")
    auth.seed_default_users()
    print("      Done.")

    print(f"\n[3/3] Seeding demo books, members, and transactions (reset={reset})...")
    success, msg = seed_demo_data(reset=reset)
    print(f"      {msg}")

    print("\n[Summary] KPI Metrics Check:")
    kpis = database.get_kpis()
    for k, v in kpis.items():
        print(f"  • {k.replace('_', ' ').title()}: {v}")

    print("\nDatabase is fully provisioned and ready at database/library.db!")
    print("Run `streamlit run app.py` to launch the application.\n")


if __name__ == "__main__":
    main()
