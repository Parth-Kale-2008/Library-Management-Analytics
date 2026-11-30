"""
About Project View - Library Management Analytics System.
Clean, concise architectural summary and technical specifications.
"""

import streamlit as st
from utils.ui_components import render_header
from config import APP_TITLE, APP_VERSION, COLLEGE_NAME


def show():
    st.markdown("""
    ### Project Overview
    The **Library Management Analytics System** is a circulation intelligence platform developed for **Apex Institute of Technology & Science**. It unifies everyday catalog check-outs and check-ins with an automated ETL data quality engine and interactive Plotly analytics.

    ---

    ### Technology Stack
    - **Frontend:** Streamlit with custom CSS (Muted Teal `#477F7A`, Terracotta `#C47C60`, Dusty Blue `#6689A5`, Warm Ivory `#F6F1E9`).
    - **Backend & Logic:** Python with Pandas & NumPy for data processing.
    - **Database:** SQLite 3 with Foreign Keys, composite indexes, and analytical SQL views.
    - **Data Visualizations:** Interactive Plotly Express & Graph Objects.
    - **Security:** Salted PBKDF2-HMAC-SHA256 password hashing with constant-time verification.

    ---

    ### Main Features
    1. **Dynamic Dashboard:** Real-time calculation of total books, active members, loans in circulation, overdue volumes, and returns.
    2. **Circulation Desk:** 14-day automatic due date computation, instantaneous stock adjustments, duplicate active loan prevention.
    3. **Overdue Detection:** Automated calculation of overdue days past due date with warning indicators.
    4. **Analytical Reports:** Top 10 borrowed books, monthly borrowing trajectory, category circulation share, and return compliance.
    5. **Role Governance:** Distinct workflows for `Admin` and `Librarian` roles.

    ---

    ### Data Sources & ETL Workflow
    - **Data Sources:** Structured CSV files (`books.csv`, `members.csv`, `transactions.csv`) and custom user uploads.
    - **Extract:** Parses CSV records with type casting and null checks.
    - **Transform:**
      - Validates ISBN-10/13 formats and RFC-compliant emails.
      - Checks chronological consistency: $\\text{Return Date} \\ge \\text{Issue Date}$.
      - Validates foreign keys (valid book ID and member ID).
      - Checks stock invariant: $0 \\le \\text{available\\_copies} \\le \\text{total\\_copies}$.
    - **Load:** Atomically inserts cleaned records into SQLite; logs all rejected records to `ETL_Log`.

    ---

    ### Known Scope & Roadmap
    - Currently runs on SQLite for portable zero-configuration local deployment; PostgreSQL migration schema is prepared in `database/schema.sql`.
    - Hardware barcode/RFID reader integration can be connected via the circulation endpoint.
    """)
