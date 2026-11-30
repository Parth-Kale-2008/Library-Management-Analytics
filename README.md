# Library Management Analytics System
> **A premium, modern circulation monitoring and analytics platform for academic and college libraries.**

[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.58%2B-FF4B4B.svg)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Plotly-7.1%2B-3F4F75.svg)](https://plotly.com/)
[![SQLite](https://img.shields.io/badge/Database-SQLite%203%20%2F%20PostgreSQL--ready-003B57.svg)](https://www.sqlite.org/)
[![UI Style](https://img.shields.io/badge/UI-Cool--Warm%20Editorial-477F7A.svg)](#)

---

## UI/UX Design System

The interface has been redesigned with a balanced combination of cool and warm colors:
- **Cool & Warm Complementary Palette:**
  - *Warm Ivory (`#F6F1E9`)* & *Soft Sand (`#E9DED0`)* for backgrounds and secondary panels.
  - *Deep Slate (`#334155`)* & *Charcoal (`#292D2C`)* for primary structure and typography.
  - *Muted Teal (`#477F7A`)* for primary actions and highlights.
  - *Terracotta (`#C47C60`)* & *Muted Copper (`#B87355`)* for secondary actions and alerts.
  - *Dusty Blue (`#6689A5`)* & *Soft Sage (`#A3B7A3`)* for accents and compliance.
  - *Warm Grey (`#77736D`)* for secondary text.
- **Clean Design:** Solid backgrounds, subtle glassmorphism, clean borders, and natural shadows.
- **Top Horizontal Navigation Bar:** Responsive horizontal navigation bar with profile status and quick sign out.
- **Strictly No Gradients, No Neon, No Clutter, No Emojis:** Minimal Lucide-style outline icons, clear text, and consistent typography.

---

## Technology Architecture

| Layer | Technology | Role |
| :--- | :--- | :--- |
| **Frontend UI** | Streamlit with Custom CSS | Top horizontal navigation, cool-warm theme, responsive design |
| **Backend** | Python 3 | Business logic, circulation rules, input validation |
| **Data Processing** | Pandas & NumPy | Tabular manipulation, date calculations, ETL pipeline |
| **Database** | SQLite 3 | Normalized relational store (with Foreign Keys & Views enabled; PostgreSQL portable) |
| **Data Visualization** | Plotly Express & Graph Objects | Dynamic charts with cool-warm color mapping |
| **Authentication** | PBKDF2-HMAC-SHA256 | Cryptographic salt generation, constant-time verification |

---

## Project Hierarchy

```text
devl project/
│
├── app.py                     # Main application entrypoint & horizontal nav router
├── database.py                # Database connection, CRUD operations, & queries
├── auth.py                    # Authentication, PBKDF2 hashing, & role management
├── config.py                  # Cool-warm color system, paths, and constants
├── requirements.txt           # Python package dependencies
├── test_system.py             # Comprehensive automated test suite
├── README.md                  # Complete project documentation
│
├── pages/
│   ├── dashboard.py           # SaaS overview with 6 KPI cards & Quick Operations
│   ├── books.py               # Book catalog inventory (Add, Edit, Delete, Filter)
│   ├── members.py             # Patron & student membership directory
│   ├── transactions.py        # Circulation desk with issue/return workflows
│   ├── analytics.py           # Interactive Plotly charts & circulation trends
│   ├── etl.py                 # ETL data quality pipeline, rejection log, & exports
│   ├── profile.py             # User profile, avatars, security, & role governance
│   └── about.py               # Architectural summary & system documentation
│
├── utils/
│   ├── sql_queries.py         # Table schemas, indexes, & analytical SQL views
│   ├── calculations.py        # Date math, overdue rules, & traceability metadata
│   ├── data_cleaning.py       # ETL pipeline classes, validations, & error logging
│   ├── sample_data.py         # Realistic demo dataset generator & seed loader
│   └── ui_components.py       # Custom cool-warm CSS, SVG outline icons, layouts, & chart themes
│
├── data/
│   ├── books.csv              # 36 academic books dataset
│   ├── members.csv            # 25 library patrons dataset
│   ├── transactions.csv       # 117 circulation transactions dataset
│   └── dirty_test_records.csv # Flawed test records for ETL validation
│
├── database/
│   ├── schema.sql             # Pure SQL creation script for tables & views
│   ├── setup_db.py            # Standalone database provisioning CLI script
│   └── library.db             # SQLite persistent database file
│
└── .streamlit/
    └── config.toml            # Streamlit theme & UI navigation settings
```

---

## Quick Start & Launch

### 1. Launch the Application
```bash
streamlit run app.py
```
Or double-click run.bat on Windows.

Open your browser at: **`http://localhost:8501`**

### 2. Default Login Credentials

| Role | Username / Email | Password | Permissions |
| :--- | :--- | :--- | :--- |
| **Admin** | `admin` *(or `admin@college.edu`)* | `Admin@123` | Full access (CRUD, User Governance, ETL, Analytics) |
| **Librarian** | `librarian` *(or `librarian@college.edu`)* | `Lib@123` | Circulation Desk, Catalog Browser, Reports |

---

## Module Overview

### 1. Main Dashboard
- **6 KPI Cards:**
  1. *Total Titles:* Distinct titles in catalog.
  2. *Active Members:* Active registered patrons.
  3. *Currently Borrowed:* Active loans in circulation.
  4. *Overdue Books:* Volumes past their due date.
  5. *Total Returned:* Completed check-ins.
  6. *Available Physical Copies:* Physical copies currently on shelf.
- **Quick Operations:** Direct shortcuts to Add Book, Register Member, Issue Book, Return Book, View Analytics, and Refresh Dashboard.
- **Data Sections:**
  - Monthly Borrowing Trends (Spline line chart).
  - Category Usage (Minimalist donut chart).
  - Most Borrowed Titles (Ranked horizontal bars).
  - Overdue Summary (Alert list with days overdue and sequential S.No.).
  - Recent Transactions table (with sequential S.No.).

### 2. Books Management
- Search titles, authors, ISBNs, or publishers; filter by category.
- Form validation for 10/13-digit ISBNs, publication year, and inventory copies.
- Referential integrity check prevents deleting titles with active borrowed copies.

### 3. Members Management
- Search patrons across academic departments with status filtering (`Active`, `Suspended`, `Inactive`).
- Active loan protection prevents deleting members with unreturned books.

### 4. Issue & Return Circulation Desk
- Automated 14-day loan period calculation from issue date.
- Instantaneous atomic stock increment/decrement.
- Prevents issuing books when inventory is zero or when patron already holds an active copy.
- Detects on-time vs late returns and computes exact overdue days.

### 5. Analytics & Reports (Plotly)
- Section A: Top 10 Most Borrowed Books with category filtering.
- Section B: Monthly Borrowing Trajectory with year filtering.
- Section C: Category Usage donut chart.
- Section D: Overdue Books table with overdue days calculation.
- Section E: Top Active Patrons ranking.
- Section F: Return Analysis comparing returned, currently borrowed, on-time, and late returns.

### 6. ETL & Data Quality Pipeline
- Extract standard CSVs or user-uploaded files.
- Automated transformations with duplicate detection, ISBN format validation, and referential checks.
- Zero silent drops: all rejected rows are logged in SQLite `ETL_Log`.
- Cleaned CSV and rejection report downloads.

---

## Automated Testing

Run the automated test suite anytime to verify backend integrity:
```bash
python test_system.py
```
*Passes 100% of authentication, CRUD, circulation, calculation, SQL view, and ETL pipeline tests.*
