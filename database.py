"""
Database management and access layer for Library Management Analytics System.
Thread-safe SQLite connection handling with Foreign Key support and transaction management.
"""

import sqlite3
from datetime import datetime, date
from typing import Any, Dict, List, Optional, Tuple
import pandas as pd
from config import DATABASE_PATH
from utils.sql_queries import (
    CREATE_USERS_TABLE,
    CREATE_BOOKS_TABLE,
    CREATE_MEMBERS_TABLE,
    CREATE_TRANSACTIONS_TABLE,
    CREATE_ETL_LOG_TABLE,
    CREATE_INDEXES,
    ALL_VIEWS
)


def get_connection() -> sqlite3.Connection:
    """Creates a database connection with foreign key support enabled and Row factory."""
    conn = sqlite3.connect(DATABASE_PATH, timeout=15)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Initializes tables, indexes, and analytical views in SQLite."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        # Create core tables
        cursor.execute(CREATE_USERS_TABLE)
        cursor.execute(CREATE_BOOKS_TABLE)
        cursor.execute(CREATE_MEMBERS_TABLE)
        cursor.execute(CREATE_TRANSACTIONS_TABLE)
        cursor.execute(CREATE_ETL_LOG_TABLE)

        # Create indexes
        for idx_sql in CREATE_INDEXES:
            cursor.execute(idx_sql)

        # Create analytical views
        for view_sql in ALL_VIEWS:
            cursor.execute(view_sql)

        conn.commit()
    except Exception as e:
        conn.rollback()
        raise RuntimeError(f"Database initialization error: {e}")
    finally:
        conn.close()


def query_df(sql: str, params: Optional[Tuple] = None) -> pd.DataFrame:
    """Executes a SQL query and returns results as a Pandas DataFrame."""
    conn = get_connection()
    try:
        if params:
            df = pd.read_sql_query(sql, conn, params=params)
        else:
            df = pd.read_sql_query(sql, conn)
        return df
    finally:
        conn.close()


def fetch_one(sql: str, params: Optional[Tuple] = None) -> Optional[Dict[str, Any]]:
    """Fetches a single row as a dictionary."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(sql, params or ())
        row = cursor.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def fetch_all(sql: str, params: Optional[Tuple] = None) -> List[Dict[str, Any]]:
    """Fetches all rows as a list of dictionaries."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(sql, params or ())
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def execute_action(sql: str, params: Optional[Tuple] = None) -> int:
    """Executes an INSERT/UPDATE/DELETE query and returns the last inserted row ID or rowcount."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(sql, params or ())
        conn.commit()
        return cursor.lastrowid if cursor.lastrowid else cursor.rowcount
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# -------------------------------------------------------------
# KPI Calculations & Traceability
# -------------------------------------------------------------
def get_kpis() -> Dict[str, Any]:
    """
    Calculates dynamic KPI metrics from database with full traceability.
    Returns:
        Dictionary of metric values, descriptions, and underlying SQL queries.
    """
    conn = get_connection()
    cursor = conn.cursor()
    try:
        # 1. Total Books (Titles & Physical Copies)
        cursor.execute("SELECT COUNT(*) AS total_titles, COALESCE(SUM(total_copies), 0) AS total_physical_copies FROM Books")
        books_res = cursor.fetchone()

        # 2. Total Registered Members
        cursor.execute("SELECT COUNT(*) AS total_members, SUM(CASE WHEN status = 'Active' THEN 1 ELSE 0 END) AS active_members FROM Members")
        members_res = cursor.fetchone()

        # 3. Total Books Issued (Lifetime Borrowing transactions)
        cursor.execute("SELECT COUNT(*) AS total_issued FROM Transactions")
        issued_res = cursor.fetchone()

        # 4. Currently Borrowed Books (Active loans)
        cursor.execute("SELECT COUNT(*) AS currently_borrowed FROM Transactions WHERE return_date IS NULL")
        borrowed_res = cursor.fetchone()

        # 5. Overdue Books (Currently borrowed past due date)
        cursor.execute("SELECT COUNT(*) AS overdue_books FROM Transactions WHERE return_date IS NULL AND date('now') > date(due_date)")
        overdue_res = cursor.fetchone()

        # 6. Total Books Returned (Completed circulation cycles)
        cursor.execute("SELECT COUNT(*) AS total_returned FROM Transactions WHERE return_date IS NOT NULL")
        returned_res = cursor.fetchone()

        # 7. Available Copies in Library
        cursor.execute("SELECT COALESCE(SUM(available_copies), 0) AS available_copies FROM Books")
        avail_res = cursor.fetchone()

        return {
            "total_book_titles": books_res["total_titles"] or 0,
            "total_physical_copies": books_res["total_physical_copies"] or 0,
            "total_members": members_res["total_members"] or 0,
            "active_members": members_res["active_members"] or 0,
            "total_issued": issued_res["total_issued"] or 0,
            "currently_borrowed": borrowed_res["currently_borrowed"] or 0,
            "overdue_books": overdue_res["overdue_books"] or 0,
            "total_returned": returned_res["total_returned"] or 0,
            "available_copies": avail_res["available_copies"] or 0
        }
    finally:
        conn.close()


def sync_overdue_statuses() -> None:
    """Updates transactions to 'Overdue' if return_date is NULL and current date > due_date."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE Transactions 
            SET status = 'Overdue' 
            WHERE return_date IS NULL 
              AND date('now') > date(due_date)
              AND status != 'Overdue';
        """)
        conn.commit()
    finally:
        conn.close()


# -------------------------------------------------------------
# Book Operations (CRUD)
# -------------------------------------------------------------
def get_all_books(search: Optional[str] = None, category: Optional[str] = None) -> pd.DataFrame:
    """Retrieves books with optional search filtering."""
    sql = """
    SELECT 
        book_id,
        isbn,
        title,
        author,
        category,
        publisher,
        publication_year,
        total_copies,
        available_copies,
        (total_copies - available_copies) AS borrowed_copies
    FROM Books
    WHERE 1=1
    """
    params = []
    if category and category != "All":
        sql += " AND category = ?"
        params.append(category)

    if search:
        search_term = f"%{search.strip()}%"
        sql += " AND (title LIKE ? OR author LIKE ? OR isbn LIKE ? OR publisher LIKE ?)"
        params.extend([search_term, search_term, search_term, search_term])

    sql += " ORDER BY book_id DESC"
    return query_df(sql, tuple(params) if params else None)


def add_book(isbn: str, title: str, author: str, category: str, publisher: str, 
             publication_year: int, total_copies: int) -> Tuple[bool, str]:
    """Adds a new book after validation."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        # Check ISBN uniqueness
        cursor.execute("SELECT book_id FROM Books WHERE isbn = ?", (isbn.strip(),))
        if cursor.fetchone():
            return False, f"A book with ISBN '{isbn}' already exists."

        cursor.execute("""
            INSERT INTO Books (isbn, title, author, category, publisher, publication_year, total_copies, available_copies)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (isbn.strip(), title.strip(), author.strip(), category.strip(), publisher.strip(), 
              int(publication_year), int(total_copies), int(total_copies)))
        conn.commit()
        return True, "Book added successfully!"
    except Exception as e:
        conn.rollback()
        return False, f"Failed to add book: {str(e)}"
    finally:
        conn.close()


def update_book(book_id: int, isbn: str, title: str, author: str, category: str, 
                publisher: str, publication_year: int, total_copies: int) -> Tuple[bool, str]:
    """Updates an existing book record and recalculates available copies."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        # Check existing book
        cursor.execute("SELECT total_copies, available_copies FROM Books WHERE book_id = ?", (book_id,))
        existing = cursor.fetchone()
        if not existing:
            return False, "Book not found."

        # Check unique ISBN excluding current book
        cursor.execute("SELECT book_id FROM Books WHERE isbn = ? AND book_id != ?", (isbn.strip(), book_id))
        if cursor.fetchone():
            return False, f"ISBN '{isbn}' is already used by another book."

        currently_borrowed = existing["total_copies"] - existing["available_copies"]
        if total_copies < currently_borrowed:
            return False, f"Total copies cannot be less than currently borrowed copies ({currently_borrowed})."

        new_available = total_copies - currently_borrowed

        cursor.execute("""
            UPDATE Books 
            SET isbn = ?, title = ?, author = ?, category = ?, publisher = ?, 
                publication_year = ?, total_copies = ?, available_copies = ?
            WHERE book_id = ?
        """, (isbn.strip(), title.strip(), author.strip(), category.strip(), publisher.strip(),
              int(publication_year), int(total_copies), int(new_available), book_id))
        conn.commit()
        return True, "Book updated successfully!"
    except Exception as e:
        conn.rollback()
        return False, f"Failed to update book: {str(e)}"
    finally:
        conn.close()


def delete_book(book_id: int) -> Tuple[bool, str]:
    """Deletes a book if it has no active loans."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        # Check active borrowing
        cursor.execute("SELECT COUNT(*) AS active_loans FROM Transactions WHERE book_id = ? AND return_date IS NULL", (book_id,))
        active_loans = cursor.fetchone()["active_loans"]
        if active_loans > 0:
            return False, f"Cannot delete book: There are {active_loans} active loans currently issued."

        cursor.execute("DELETE FROM Books WHERE book_id = ?", (book_id,))
        conn.commit()
        return True, "Book deleted successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to delete book: {str(e)}"
    finally:
        conn.close()


# -------------------------------------------------------------
# Member Operations (CRUD)
# -------------------------------------------------------------
def get_all_members(search: Optional[str] = None, department: Optional[str] = None, 
                    status: Optional[str] = None) -> pd.DataFrame:
    """Retrieves library members with search and department filters."""
    sql = """
    SELECT 
        m.member_id,
        m.full_name,
        m.email,
        m.phone,
        m.department,
        m.membership_date,
        m.status,
        COUNT(t.issue_id) AS total_borrows,
        SUM(CASE WHEN t.return_date IS NULL THEN 1 ELSE 0 END) AS active_loans
    FROM Members m
    LEFT JOIN Transactions t ON m.member_id = t.member_id
    WHERE 1=1
    """
    params = []
    if department and department != "All":
        sql += " AND m.department = ?"
        params.append(department)

    if status and status != "All":
        sql += " AND m.status = ?"
        params.append(status)

    if search:
        search_term = f"%{search.strip()}%"
        sql += " AND (m.full_name LIKE ? OR m.email LIKE ? OR m.phone LIKE ?)"
        params.extend([search_term, search_term, search_term])

    sql += " GROUP BY m.member_id, m.full_name, m.email, m.phone, m.department, m.membership_date, m.status"
    sql += " ORDER BY m.member_id DESC"
    return query_df(sql, tuple(params) if params else None)


def add_member(full_name: str, email: str, phone: str, department: str, 
               membership_date: str, status: str = "Active") -> Tuple[bool, str]:
    """Adds a new library member."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT member_id FROM Members WHERE email = ?", (email.strip().lower(),))
        if cursor.fetchone():
            return False, f"A member with email '{email}' already exists."

        cursor.execute("""
            INSERT INTO Members (full_name, email, phone, department, membership_date, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (full_name.strip(), email.strip().lower(), phone.strip(), department.strip(), membership_date, status))
        conn.commit()
        return True, "Member registered successfully!"
    except Exception as e:
        conn.rollback()
        return False, f"Failed to register member: {str(e)}"
    finally:
        conn.close()


def update_member(member_id: int, full_name: str, email: str, phone: str, 
                  department: str, status: str) -> Tuple[bool, str]:
    """Updates member details."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT member_id FROM Members WHERE email = ? AND member_id != ?", 
                       (email.strip().lower(), member_id))
        if cursor.fetchone():
            return False, f"Email '{email}' is already in use by another member."

        cursor.execute("""
            UPDATE Members 
            SET full_name = ?, email = ?, phone = ?, department = ?, status = ?
            WHERE member_id = ?
        """, (full_name.strip(), email.strip().lower(), phone.strip(), department.strip(), status, member_id))
        conn.commit()
        return True, "Member updated successfully!"
    except Exception as e:
        conn.rollback()
        return False, f"Failed to update member: {str(e)}"
    finally:
        conn.close()


def delete_member(member_id: int) -> Tuple[bool, str]:
    """Deletes member if they have no active unreturned books."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) AS active_loans FROM Transactions WHERE member_id = ? AND return_date IS NULL", (member_id,))
        active_loans = cursor.fetchone()["active_loans"]
        if active_loans > 0:
            return False, f"Cannot delete member: They currently have {active_loans} unreturned book(s)."

        cursor.execute("DELETE FROM Members WHERE member_id = ?", (member_id,))
        conn.commit()
        return True, "Member deleted successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to delete member: {str(e)}"
    finally:
        conn.close()


# -------------------------------------------------------------
# Circulation & Transaction Operations
# -------------------------------------------------------------
def issue_book(book_id: int, member_id: int, issue_date_str: str, due_date_str: str) -> Tuple[bool, str]:
    """
    Issues a book to a member with strict business rules:
    1. Member must exist and be 'Active'.
    2. Book must exist and have available_copies > 0.
    3. Member cannot borrow the exact same book if already holding an active copy.
    4. Decreases available_copies by 1 atomically.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()

        # Check member
        cursor.execute("SELECT full_name, status FROM Members WHERE member_id = ?", (member_id,))
        member = cursor.fetchone()
        if not member:
            return False, "Selected member does not exist."
        if member["status"] != "Active":
            return False, f"Member '{member['full_name']}' is '{member['status']}' and cannot borrow books."

        # Check book
        cursor.execute("SELECT title, available_copies FROM Books WHERE book_id = ?", (book_id,))
        book = cursor.fetchone()
        if not book:
            return False, "Selected book does not exist."
        if book["available_copies"] <= 0:
            return False, f"Cannot issue '{book['title']}': No copies are currently available in the library."

        # Check for active duplicate loan
        cursor.execute("""
            SELECT issue_id FROM Transactions 
            WHERE book_id = ? AND member_id = ? AND return_date IS NULL
        """, (book_id, member_id))
        if cursor.fetchone():
            return False, f"Member already holds an active borrowed copy of '{book['title']}'."

        # Atomic transaction: Insert issue record & decrement available copies
        cursor.execute("""
            INSERT INTO Transactions (book_id, member_id, issue_date, due_date, return_date, status)
            VALUES (?, ?, ?, ?, NULL, 'Issued')
        """, (book_id, member_id, issue_date_str, due_date_str))

        cursor.execute("""
            UPDATE Books 
            SET available_copies = available_copies - 1 
            WHERE book_id = ?
        """, (book_id,))

        conn.commit()
        return True, f"Book '{book['title']}' issued successfully to {member['full_name']}! Due Date: {due_date_str}"
    except Exception as e:
        conn.rollback()
        return False, f"Failed to issue book: {str(e)}"
    finally:
        conn.close()


def return_book(issue_id: int, return_date_str: str) -> Tuple[bool, str]:
    """
    Processes a book return atomically:
    1. Validates transaction exists and has not already been returned.
    2. Sets return_date and status = 'Returned'.
    3. Increments available_copies of the book by 1.
    4. Calculates whether it was returned late.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT t.issue_id, t.book_id, t.member_id, t.due_date, t.return_date, b.title, m.full_name
            FROM Transactions t
            JOIN Books b ON t.book_id = b.book_id
            JOIN Members m ON t.member_id = m.member_id
            WHERE t.issue_id = ?
        """, (issue_id,))
        record = cursor.fetchone()

        if not record:
            return False, "Issue record not found."
        if record["return_date"]:
            return False, f"Book has already been returned on {record['return_date']}."

        # Atomic transaction: update transaction & increment available copies
        cursor.execute("""
            UPDATE Transactions 
            SET return_date = ?, status = 'Returned'
            WHERE issue_id = ?
        """, (return_date_str, issue_id))

        cursor.execute("""
            UPDATE Books 
            SET available_copies = available_copies + 1 
            WHERE book_id = ?
        """, (record["book_id"],))

        conn.commit()

        # Late return check
        due_d = datetime.strptime(record["due_date"], "%Y-%m-%d").date()
        ret_d = datetime.strptime(return_date_str, "%Y-%m-%d").date()
        delay = (ret_d - due_d).days
        if delay > 0:
            msg = f"'{record['title']}' returned by {record['full_name']}. Note: Returned {delay} day(s) late."
        else:
            msg = f"'{record['title']}' returned successfully on time by {record['full_name']}!"

        return True, msg
    except Exception as e:
        conn.rollback()
        return False, f"Failed to return book: {str(e)}"
    finally:
        conn.close()


def get_transactions_df(filter_type: str = "All") -> pd.DataFrame:
    """
    Fetches detailed transactions with joined book and member data.
    filter_type can be: 'All', 'Currently Issued', 'Overdue', 'Returned'.
    """
    sync_overdue_statuses()
    sql = """
    SELECT 
        t.issue_id,
        t.book_id,
        b.isbn,
        b.title AS book_title,
        b.category,
        t.member_id,
        m.full_name AS member_name,
        m.department,
        m.email AS member_email,
        t.issue_date,
        t.due_date,
        t.return_date,
        t.status,
        CASE 
            WHEN t.return_date IS NOT NULL AND date(t.return_date) > date(t.due_date) 
                THEN CAST((julianday(t.return_date) - julianday(t.due_date)) AS INTEGER)
            WHEN t.return_date IS NULL AND date('now') > date(t.due_date)
                THEN CAST((julianday('now') - julianday(t.due_date)) AS INTEGER)
            ELSE 0
        END AS overdue_days
    FROM Transactions t
    JOIN Books b ON t.book_id = b.book_id
    JOIN Members m ON t.member_id = m.member_id
    WHERE 1=1
    """
    if filter_type == "Currently Issued":
        sql += " AND t.return_date IS NULL"
    elif filter_type == "Overdue":
        sql += " AND t.return_date IS NULL AND date('now') > date(t.due_date)"
    elif filter_type == "Returned":
        sql += " AND t.return_date IS NOT NULL"

    sql += " ORDER BY t.issue_id DESC"
    return query_df(sql)


# -------------------------------------------------------------
# ETL Logs
# -------------------------------------------------------------
def log_etl_rejection(source_file: str, record_id: Any, reason: str, original_data: str) -> None:
    """Logs a rejected record into the ETL_Log table."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO ETL_Log (source_file, record_id, rejection_reason, original_data)
            VALUES (?, ?, ?, ?)
        """, (source_file, str(record_id), reason, original_data))
        conn.commit()
    finally:
        conn.close()


def get_etl_logs() -> pd.DataFrame:
    """Retrieves all ETL rejection log entries."""
    return query_df("SELECT * FROM ETL_Log ORDER BY log_id DESC")


def clear_etl_logs() -> None:
    """Clears the ETL rejection log."""
    execute_action("DELETE FROM ETL_Log")
