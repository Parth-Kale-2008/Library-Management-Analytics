"""
ETL (Extract, Transform, Load) and Data Quality Pipeline for Library Management Analytics.
Provides strict schema validation, anomaly detection, rejection logging, and data cleansing.
"""

import re
from datetime import datetime, date
from typing import Dict, Any, List, Tuple, Optional
import pandas as pd
from database import get_connection, log_etl_rejection, clear_etl_logs
from config import BOOK_CATEGORIES, DEPARTMENTS


def validate_isbn_format(isbn: Any) -> bool:
    """Validates ISBN-10 or ISBN-13 format (allowing hyphens)."""
    if pd.isna(isbn):
        return False
    clean_isbn = str(isbn).replace("-", "").strip()
    if len(clean_isbn) == 10:
        return clean_isbn[:9].isdigit() and (clean_isbn[9].isdigit() or clean_isbn[9].upper() == 'X')
    elif len(clean_isbn) == 13:
        return clean_isbn.isdigit()
    return False


def validate_email_format(email: Any) -> bool:
    """Validates email format using standard regular expression."""
    if pd.isna(email):
        return False
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return bool(re.match(pattern, str(email).strip()))


def parse_and_validate_date(date_val: Any) -> Tuple[bool, Optional[str]]:
    """Attempts to parse a date into standard YYYY-MM-DD format."""
    if pd.isna(date_val) or str(date_val).strip() == "" or str(date_val).lower() == "nan" or str(date_val).lower() == "nat":
        return True, None  # Allowable null for return_date
    try:
        dt = pd.to_datetime(date_val)
        return True, dt.strftime("%Y-%m-%d")
    except Exception:
        return False, None


class ETLPipeline:
    def __init__(self):
        self.stats = {
            "books": {"extracted": 0, "processed": 0, "rejected": 0, "duplicates": 0, "missing": 0, "invalid": 0},
            "members": {"extracted": 0, "processed": 0, "rejected": 0, "duplicates": 0, "missing": 0, "invalid": 0},
            "transactions": {"extracted": 0, "processed": 0, "rejected": 0, "duplicates": 0, "missing": 0, "invalid": 0}
        }
        self.rejections: List[Dict[str, Any]] = []
        self.cleaned_books: List[Dict[str, Any]] = []
        self.cleaned_members: List[Dict[str, Any]] = []
        self.cleaned_transactions: List[Dict[str, Any]] = []

    def log_rejection(self, source_file: str, record_id: Any, reason: str, original_data: Any, error_type: str = "invalid") -> None:
        """Records a rejected record in memory and in the database ETL_Log table."""
        rec_str = str(original_data)
        self.rejections.append({
            "source_file": source_file,
            "record_id": str(record_id),
            "rejection_reason": reason,
            "error_type": error_type,
            "original_data": rec_str,
            "processed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        log_etl_rejection(source_file, record_id, reason, rec_str)

    # ---------------------------------------------------------
    # Books Transformation
    # ---------------------------------------------------------
    def transform_books(self, df: pd.DataFrame, source_name: str = "books.csv") -> pd.DataFrame:
        self.stats["books"]["extracted"] = len(df)
        seen_isbns = set()

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT isbn FROM Books")
        existing_db_isbns = {row["isbn"] for row in cursor.fetchall()}
        conn.close()

        cleaned_rows = []

        for idx, row in df.iterrows():
            row_dict = row.to_dict()
            record_id = row_dict.get("book_id", idx + 1)

            # Check missing essential fields
            if pd.isna(row_dict.get("title")) or pd.isna(row_dict.get("author")) or pd.isna(row_dict.get("isbn")):
                self.stats["books"]["rejected"] += 1
                self.stats["books"]["missing"] += 1
                self.log_rejection(source_name, record_id, "Missing essential fields (Title, Author, or ISBN)", row_dict, "missing")
                continue

            isbn = str(row_dict.get("isbn")).strip()
            if not validate_isbn_format(isbn):
                self.stats["books"]["rejected"] += 1
                self.stats["books"]["invalid"] += 1
                self.log_rejection(source_name, record_id, f"Invalid ISBN format: '{isbn}'", row_dict, "invalid")
                continue

            # Duplicate check in batch
            if isbn in seen_isbns:
                self.stats["books"]["rejected"] += 1
                self.stats["books"]["duplicates"] += 1
                self.log_rejection(source_name, record_id, f"Duplicate ISBN in file: '{isbn}'", row_dict, "duplicates")
                continue

            # Duplicate check in existing DB
            if isbn in existing_db_isbns:
                self.stats["books"]["rejected"] += 1
                self.stats["books"]["duplicates"] += 1
                self.log_rejection(source_name, record_id, f"ISBN already exists in database: '{isbn}'", row_dict, "duplicates")
                continue

            # Numerical validation
            try:
                pub_year = int(row_dict.get("publication_year", 2020))
                total_copies = int(row_dict.get("total_copies", 1))
                avail_copies = int(row_dict.get("available_copies", total_copies))
            except Exception:
                self.stats["books"]["rejected"] += 1
                self.stats["books"]["invalid"] += 1
                self.log_rejection(source_name, record_id, "Invalid numeric format in year or copies", row_dict, "invalid")
                continue

            if pub_year < 1500 or pub_year > datetime.now().year + 1:
                self.stats["books"]["rejected"] += 1
                self.stats["books"]["invalid"] += 1
                self.log_rejection(source_name, record_id, f"Unrealistic publication year: {pub_year}", row_dict, "invalid")
                continue

            if total_copies < 1:
                self.stats["books"]["rejected"] += 1
                self.stats["books"]["invalid"] += 1
                self.log_rejection(source_name, record_id, f"Total copies must be at least 1, found {total_copies}", row_dict, "invalid")
                continue

            if avail_copies < 0 or avail_copies > total_copies:
                self.stats["books"]["rejected"] += 1
                self.stats["books"]["invalid"] += 1
                self.log_rejection(source_name, record_id, f"Available copies ({avail_copies}) cannot be negative or exceed total copies ({total_copies})", row_dict, "invalid")
                continue

            # Normalized record
            seen_isbns.add(isbn)
            clean_record = {
                "isbn": isbn,
                "title": str(row_dict.get("title")).strip(),
                "author": str(row_dict.get("author")).strip(),
                "category": str(row_dict.get("category", "General")).strip(),
                "publisher": str(row_dict.get("publisher", "Academic Press")).strip(),
                "publication_year": pub_year,
                "total_copies": total_copies,
                "available_copies": avail_copies
            }
            if "book_id" in row_dict and pd.notna(row_dict["book_id"]):
                clean_record["book_id"] = int(row_dict["book_id"])

            cleaned_rows.append(clean_record)
            self.stats["books"]["processed"] += 1

        self.cleaned_books = cleaned_rows
        return pd.DataFrame(cleaned_rows)

    # ---------------------------------------------------------
    # Members Transformation
    # ---------------------------------------------------------
    def transform_members(self, df: pd.DataFrame, source_name: str = "members.csv") -> pd.DataFrame:
        self.stats["members"]["extracted"] = len(df)
        seen_emails = set()

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT email FROM Members")
        existing_db_emails = {row["email"].lower() for row in cursor.fetchall()}
        conn.close()

        cleaned_rows = []

        for idx, row in df.iterrows():
            row_dict = row.to_dict()
            record_id = row_dict.get("member_id", idx + 1)

            if pd.isna(row_dict.get("full_name")) or pd.isna(row_dict.get("email")):
                self.stats["members"]["rejected"] += 1
                self.stats["members"]["missing"] += 1
                self.log_rejection(source_name, record_id, "Missing full name or email", row_dict, "missing")
                continue

            email = str(row_dict.get("email")).strip().lower()
            if not validate_email_format(email):
                self.stats["members"]["rejected"] += 1
                self.stats["members"]["invalid"] += 1
                self.log_rejection(source_name, record_id, f"Invalid email format: '{email}'", row_dict, "invalid")
                continue

            if email in seen_emails:
                self.stats["members"]["rejected"] += 1
                self.stats["members"]["duplicates"] += 1
                self.log_rejection(source_name, record_id, f"Duplicate email in file: '{email}'", row_dict, "duplicates")
                continue

            if email in existing_db_emails:
                self.stats["members"]["rejected"] += 1
                self.stats["members"]["duplicates"] += 1
                self.log_rejection(source_name, record_id, f"Email already registered in database: '{email}'", row_dict, "duplicates")
                continue

            # Validate date
            valid_date, parsed_date = parse_and_validate_date(row_dict.get("membership_date"))
            if not valid_date or not parsed_date:
                parsed_date = date.today().strftime("%Y-%m-%d")

            status = str(row_dict.get("status", "Active")).strip().capitalize()
            if status not in ["Active", "Suspended", "Inactive"]:
                status = "Active"

            phone = str(row_dict.get("phone", "9876543210")).strip()

            seen_emails.add(email)
            clean_record = {
                "full_name": str(row_dict.get("full_name")).strip(),
                "email": email,
                "phone": phone,
                "department": str(row_dict.get("department", "General Studies")).strip(),
                "membership_date": parsed_date,
                "status": status
            }
            if "member_id" in row_dict and pd.notna(row_dict["member_id"]):
                clean_record["member_id"] = int(row_dict["member_id"])

            cleaned_rows.append(clean_record)
            self.stats["members"]["processed"] += 1

        self.cleaned_members = cleaned_rows
        return pd.DataFrame(cleaned_rows)

    # ---------------------------------------------------------
    # Transactions Transformation
    # ---------------------------------------------------------
    def transform_transactions(self, df: pd.DataFrame, source_name: str = "transactions.csv") -> pd.DataFrame:
        self.stats["transactions"]["extracted"] = len(df)

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT book_id FROM Books")
        valid_books = {row["book_id"] for row in cursor.fetchall()}
        cursor.execute("SELECT member_id FROM Members")
        valid_members = {row["member_id"] for row in cursor.fetchall()}
        conn.close()

        # Also permit book/member IDs loaded in this ETL batch
        for b in self.cleaned_books:
            if "book_id" in b:
                valid_books.add(b["book_id"])
        for m in self.cleaned_members:
            if "member_id" in m:
                valid_members.add(m["member_id"])

        cleaned_rows = []
        seen_txs = set()

        for idx, row in df.iterrows():
            row_dict = row.to_dict()
            record_id = row_dict.get("issue_id", idx + 1)

            try:
                b_id = int(row_dict.get("book_id"))
                m_id = int(row_dict.get("member_id"))
            except Exception:
                self.stats["transactions"]["rejected"] += 1
                self.stats["transactions"]["invalid"] += 1
                self.log_rejection(source_name, record_id, "Non-integer Book ID or Member ID", row_dict, "invalid")
                continue

            # Referential integrity check
            if b_id not in valid_books:
                self.stats["transactions"]["rejected"] += 1
                self.stats["transactions"]["invalid"] += 1
                self.log_rejection(source_name, record_id, f"Foreign Key violation: Book ID {b_id} does not exist", row_dict, "invalid")
                continue

            if m_id not in valid_members:
                self.stats["transactions"]["rejected"] += 1
                self.stats["transactions"]["invalid"] += 1
                self.log_rejection(source_name, record_id, f"Foreign Key violation: Member ID {m_id} does not exist", row_dict, "invalid")
                continue

            # Dates validation
            valid_issue, issue_date_str = parse_and_validate_date(row_dict.get("issue_date"))
            if not valid_issue or not issue_date_str:
                self.stats["transactions"]["rejected"] += 1
                self.stats["transactions"]["invalid"] += 1
                self.log_rejection(source_name, record_id, "Invalid issue date format", row_dict, "invalid")
                continue

            valid_due, due_date_str = parse_and_validate_date(row_dict.get("due_date"))
            if not valid_due or not due_date_str:
                due_date_str = (pd.to_datetime(issue_date_str) + pd.Timedelta(days=14)).strftime("%Y-%m-%d")

            valid_return, return_date_str = parse_and_validate_date(row_dict.get("return_date"))
            if not valid_return:
                return_date_str = None

            # Date consistency check: return cannot be before issue
            if return_date_str and return_date_str < issue_date_str:
                self.stats["transactions"]["rejected"] += 1
                self.stats["transactions"]["invalid"] += 1
                self.log_rejection(source_name, record_id, f"Inconsistent dates: Return date ({return_date_str}) is earlier than issue date ({issue_date_str})", row_dict, "invalid")
                continue

            # Duplicate transaction check
            tx_key = (b_id, m_id, issue_date_str)
            if tx_key in seen_txs:
                self.stats["transactions"]["rejected"] += 1
                self.stats["transactions"]["duplicates"] += 1
                self.log_rejection(source_name, record_id, f"Duplicate loan transaction for Book {b_id} and Member {m_id} on {issue_date_str}", row_dict, "duplicates")
                continue

            seen_txs.add(tx_key)

            # Determine status
            today_str = date.today().strftime("%Y-%m-%d")
            if return_date_str:
                status = "Returned"
            elif today_str > due_date_str:
                status = "Overdue"
            else:
                status = "Issued"

            clean_record = {
                "book_id": b_id,
                "member_id": m_id,
                "issue_date": issue_date_str,
                "due_date": due_date_str,
                "return_date": return_date_str,
                "status": status
            }
            if "issue_id" in row_dict and pd.notna(row_dict["issue_id"]):
                clean_record["issue_id"] = int(row_dict["issue_id"])

            cleaned_rows.append(clean_record)
            self.stats["transactions"]["processed"] += 1

        self.cleaned_transactions = cleaned_rows
        return pd.DataFrame(cleaned_rows)

    # ---------------------------------------------------------
    # Load into SQLite Database
    # ---------------------------------------------------------
    def load_to_database(self) -> Tuple[bool, str]:
        """Loads cleaned DataFrames into SQLite tables with atomic transaction."""
        conn = get_connection()
        try:
            cursor = conn.cursor()

            # Load Books
            for b in self.cleaned_books:
                if "book_id" in b:
                    cursor.execute("""
                        INSERT OR REPLACE INTO Books (book_id, isbn, title, author, category, publisher, publication_year, total_copies, available_copies)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (b["book_id"], b["isbn"], b["title"], b["author"], b["category"], b["publisher"], b["publication_year"], b["total_copies"], b["available_copies"]))
                else:
                    cursor.execute("""
                        INSERT INTO Books (isbn, title, author, category, publisher, publication_year, total_copies, available_copies)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (b["isbn"], b["title"], b["author"], b["category"], b["publisher"], b["publication_year"], b["total_copies"], b["available_copies"]))

            # Load Members
            for m in self.cleaned_members:
                if "member_id" in m:
                    cursor.execute("""
                        INSERT OR REPLACE INTO Members (member_id, full_name, email, phone, department, membership_date, status)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (m["member_id"], m["full_name"], m["email"], m["phone"], m["department"], m["membership_date"], m["status"]))
                else:
                    cursor.execute("""
                        INSERT INTO Members (full_name, email, phone, department, membership_date, status)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (m["full_name"], m["email"], m["phone"], m["department"], m["membership_date"], m["status"]))

            # Load Transactions
            for t in self.cleaned_transactions:
                if "issue_id" in t:
                    cursor.execute("""
                        INSERT OR REPLACE INTO Transactions (issue_id, book_id, member_id, issue_date, due_date, return_date, status)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (t["issue_id"], t["book_id"], t["member_id"], t["issue_date"], t["due_date"], t["return_date"], t["status"]))
                else:
                    cursor.execute("""
                        INSERT INTO Transactions (book_id, member_id, issue_date, due_date, return_date, status)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (t["book_id"], t["member_id"], t["issue_date"], t["due_date"], t["return_date"], t["status"]))

            # Recalculate available copies in Books based on currently unreturned transactions
            cursor.execute("""
                UPDATE Books 
                SET available_copies = total_copies - (
                    SELECT COUNT(*) 
                    FROM Transactions 
                    WHERE Transactions.book_id = Books.book_id 
                      AND Transactions.return_date IS NULL
                );
            """)

            conn.commit()
            return True, "All cleaned records successfully loaded into SQLite!"
        except Exception as e:
            conn.rollback()
            return False, f"ETL Load failed: {str(e)}"
        finally:
            conn.close()

    def get_summary_report(self) -> Dict[str, Any]:
        """Generates summary report dictionary."""
        total_extracted = sum(s["extracted"] for s in self.stats.values())
        total_processed = sum(s["processed"] for s in self.stats.values())
        total_rejected = sum(s["rejected"] for s in self.stats.values())
        return {
            "total_extracted": total_extracted,
            "total_processed": total_processed,
            "total_rejected": total_rejected,
            "table_stats": self.stats,
            "rejections": self.rejections
        }
