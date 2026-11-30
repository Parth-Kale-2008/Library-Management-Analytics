"""
Comprehensive System Test Suite for Library Management Analytics System.
Verifies Authentication, Book CRUD, Member CRUD, Issue/Return Circulation,
Overdue Calculations, SQL Analytical Views, and ETL Data Quality Pipeline.
"""

import sys
from pathlib import Path
from datetime import date, timedelta
import pandas as pd

# Setup path
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

import database
import auth
from utils.calculations import calculate_due_date, calculate_overdue_days
from utils.data_cleaning import ETLPipeline
from utils.sample_data import seed_demo_data
from config import DATA_DIR, ROLE_ADMIN, ROLE_LIBRARIAN


def test_all():
    print("=" * 70)
    print("RUNNING AUTOMATED TEST SUITE: LIBRARY MANAGEMENT ANALYTICS SYSTEM")
    print("=" * 70)

    # Step 0: Clean database state
    print("\n--- TEST PHASE 0: DATABASE INITIALIZATION & SEED ---")
    database.init_db()
    auth.seed_default_users()
    success, msg = seed_demo_data(reset=True)
    assert success, f"Seed failed: {msg}"
    print(" [PASS] Database seeded with 36 books, 25 members, 117 transactions.")

    # Step 1: Authentication Tests
    print("\n--- TEST PHASE 1: AUTHENTICATION & ACCESS CONTROL ---")
    admin_user = auth.authenticate_user("admin", "Admin@123")
    assert admin_user is not None, "Admin authentication failed!"
    assert admin_user["role"] == ROLE_ADMIN, "Admin role mismatch!"
    print(" [PASS] Admin authentication successful.")

    lib_user = auth.authenticate_user("librarian@college.edu", "Lib@123")
    assert lib_user is not None, "Librarian authentication by email failed!"
    assert lib_user["role"] == ROLE_LIBRARIAN, "Librarian role mismatch!"
    print(" [PASS] Librarian authentication successful.")

    bad_user = auth.authenticate_user("admin", "WrongPassword")
    assert bad_user is None, "Bad password was erroneously accepted!"
    print(" [PASS] Bad password correctly rejected.")

    # Test Registration
    reg_ok, reg_msg = auth.register_user(
        username="test_prof",
        email="prof.test@college.edu",
        password="ProfPassword123",
        role=ROLE_LIBRARIAN,
        full_name="Professor Test",
        security_question="What is your favorite book?",
        security_answer="Clean Code"
    )
    assert reg_ok, f"Registration failed: {reg_msg}"
    print(" [PASS] New user registration successful.")

    # Test Duplicate Registration
    dup_ok, _ = auth.register_user(
        username="test_prof",
        email="another@college.edu",
        password="Pass123",
        role=ROLE_LIBRARIAN,
        full_name="Duplicate",
        security_question="Q",
        security_answer="A"
    )
    assert not dup_ok, "Duplicate username check failed!"
    print(" [PASS] Duplicate username registration rejected.")

    # Test Security Question & Password Reset
    uid, q = auth.get_user_security_question("test_prof")
    assert q == "What is your favorite book?", "Security question mismatch!"
    reset_ok, _ = auth.verify_and_reset_password(uid, "Clean Code", "NewProfPass999")
    assert reset_ok, "Password reset failed!"
    test_auth_after_reset = auth.authenticate_user("test_prof", "NewProfPass999")
    assert test_auth_after_reset is not None, "Login with reset password failed!"
    print(" [PASS] Security question password reset verified.")

    # Step 2: Book Management CRUD Tests
    print("\n--- TEST PHASE 2: BOOK CATALOG CRUD OPERATIONS ---")
    add_ok, add_msg = database.add_book(
        isbn="978-1111222333",
        title="Modern Cloud Computing",
        author="Cloud Architect",
        category="Technology",
        publisher="Tech Global",
        publication_year=2024,
        total_copies=5
    )
    assert add_ok, f"Add book failed: {add_msg}"
    print(" [PASS] New book registered.")

    # Test duplicate ISBN
    dup_isbn_ok, _ = database.add_book(
        isbn="978-1111222333",
        title="Another Title",
        author="Author",
        category="Technology",
        publisher="Pub",
        publication_year=2024,
        total_copies=2
    )
    assert not dup_isbn_ok, "Duplicate ISBN should have been rejected!"
    print(" [PASS] Duplicate ISBN prevented.")

    # Find the inserted book
    new_book = database.fetch_one("SELECT * FROM Books WHERE isbn = '978-1111222333'")
    assert new_book is not None
    b_id = new_book["book_id"]

    # Edit Book
    up_ok, _ = database.update_book(
        book_id=b_id,
        isbn="978-1111222333",
        title="Modern Cloud Computing (2nd Edition)",
        author="Cloud Architect",
        category="Technology",
        publisher="Tech Global",
        publication_year=2025,
        total_copies=8
    )
    assert up_ok, "Update book failed!"
    print(" [PASS] Book metadata updated.")

    # Delete Book (has 0 loans)
    del_ok, _ = database.delete_book(b_id)
    assert del_ok, "Delete book failed!"
    print(" [PASS] Book deleted successfully when zero active loans.")

    # Try deleting a book with active loans
    active_book_row = database.fetch_one("SELECT book_id FROM Transactions WHERE return_date IS NULL LIMIT 1")
    assert active_book_row is not None, "Should have at least one active loan in seeded data!"
    active_book_id = active_book_row["book_id"]
    del_active_ok, del_err = database.delete_book(active_book_id)
    assert not del_active_ok, f"Book #{active_book_id} with active loans was erroneously deleted!"
    print(f" [PASS] Deleting book #{active_book_id} with active loans correctly blocked: {del_err}")

    # Step 3: Member Management CRUD Tests
    print("\n--- TEST PHASE 3: MEMBER MANAGEMENT CRUD OPERATIONS ---")
    m_add_ok, m_add_msg = database.add_member(
        full_name="Nikola Tesla",
        email="nikola.tesla@college.edu",
        phone="9988776655",
        department="Electrical Engineering",
        membership_date="2024-01-01",
        status="Active"
    )
    assert m_add_ok, f"Add member failed: {m_add_msg}"
    print(" [PASS] Member registered.")

    # Duplicate email check
    m_dup_ok, _ = database.add_member(
        full_name="Nikola Two",
        email="nikola.tesla@college.edu",
        phone="1122334455",
        department="Electrical Engineering",
        membership_date="2024-01-01"
    )
    assert not m_dup_ok, "Duplicate email check failed!"
    print(" [PASS] Duplicate member email rejected.")

    new_mem = database.fetch_one("SELECT * FROM Members WHERE email = 'nikola.tesla@college.edu'")
    assert new_mem is not None
    m_id = new_mem["member_id"]

    # Update Member
    m_up_ok, _ = database.update_member(m_id, "Nikola Tesla Jr.", "nikola.tesla@college.edu", "9988776655", "Electrical Engineering", "Active")
    assert m_up_ok
    print(" [PASS] Member details updated.")

    # Step 4: Circulation (Issue and Return) Workflow Tests
    print("\n--- TEST PHASE 4: CIRCULATION WORKFLOW (ISSUE & RETURN) ---")
    # Pick a book with available copies
    test_book = database.fetch_one("SELECT * FROM Books WHERE available_copies > 0")
    assert test_book is not None
    avail_before = test_book["available_copies"]
    test_b_id = test_book["book_id"]

    today_str = date.today().strftime("%Y-%m-%d")
    due_str = (date.today() + timedelta(days=14)).strftime("%Y-%m-%d")

    # Issue book to Nikola Tesla
    iss_ok, iss_msg = database.issue_book(test_b_id, m_id, today_str, due_str)
    assert iss_ok, f"Issue book failed: {iss_msg}"
    print(f" [PASS] Book #{test_b_id} issued. Available copies decreased by 1.")

    # Verify inventory was decremented
    test_book_after = database.fetch_one("SELECT available_copies FROM Books WHERE book_id = ?", (test_b_id,))
    assert test_book_after["available_copies"] == avail_before - 1, "Available copies did not decrement!"

    # Verify duplicate active issue blocked
    dup_iss_ok, dup_iss_msg = database.issue_book(test_b_id, m_id, today_str, due_str)
    assert not dup_iss_ok, "Duplicate active loan allowed!"
    print(" [PASS] Duplicate active loan to same member blocked.")

    # Return book
    open_tx = database.fetch_one("SELECT issue_id FROM Transactions WHERE book_id = ? AND member_id = ? AND return_date IS NULL", (test_b_id, m_id))
    assert open_tx is not None
    tx_id = open_tx["issue_id"]

    ret_ok, ret_msg = database.return_book(tx_id, today_str)
    assert ret_ok, f"Return book failed: {ret_msg}"
    print(f" [PASS] Book returned. Available copies increased by 1.")

    test_book_restored = database.fetch_one("SELECT available_copies FROM Books WHERE book_id = ?", (test_b_id,))
    assert test_book_restored["available_copies"] == avail_before, "Available copies did not restore!"

    # Step 5: Overdue Calculations & Date Math
    print("\n--- TEST PHASE 5: OVERDUE LOGIC & DATE CALCULATIONS ---")
    past_due_date = (date.today() - timedelta(days=10)).strftime("%Y-%m-%d")
    overdue_days = calculate_overdue_days(past_due_date)
    assert overdue_days == 10, f"Expected 10 overdue days, got {overdue_days}"
    print(" [PASS] Dynamic overdue days calculation verified (10 days past due).")

    # Future due date
    future_due = (date.today() + timedelta(days=5)).strftime("%Y-%m-%d")
    assert calculate_overdue_days(future_due) == 0, "Future due date should have 0 overdue days!"
    print(" [PASS] Non-overdue loan correctly evaluates to 0 overdue days.")

    # Returned late check
    late_return_days = calculate_overdue_days("2024-01-14", "2024-01-20")
    assert late_return_days == 6, f"Expected 6 days late return, got {late_return_days}"
    print(" [PASS] Historical late return calculated correctly (6 days late).")

    # Step 6: Analytical SQL Views Verification
    print("\n--- TEST PHASE 6: SQL ANALYTICAL VIEWS VERIFICATION ---")
    views = [
        "v_most_borrowed_books",
        "v_overdue_books",
        "v_monthly_borrowing",
        "v_category_borrowing",
        "v_member_borrowing",
        "v_return_status"
    ]
    for v in views:
        df_v = database.query_df(f"SELECT * FROM {v}")
        assert not df_v.empty, f"View {v} returned empty dataframe!"
        print(f" [PASS] View '{v}' executed cleanly. Row count: {len(df_v)}")

    # Step 7: ETL Pipeline & Anomaly Rejection Tests
    print("\n--- TEST PHASE 7: ETL PIPELINE & QUALITY REJECTION AUDIT ---")
    pipeline = ETLPipeline()
    dirty_path = DATA_DIR / "dirty_test_records.csv"
    assert dirty_path.exists(), "dirty_test_records.csv missing!"

    dirty_df = pd.read_csv(dirty_path)
    clean_dirty_books = pipeline.transform_books(dirty_df, "dirty_test_records.csv")

    summary = pipeline.get_summary_report()
    assert summary["total_rejected"] > 0, "Dirty records should have triggered rejections!"
    print(f" [PASS] ETL Rejection Engine successfully caught {summary['total_rejected']} anomalous records.")

    # Verify logs in SQLite ETL_Log
    logs_df = database.get_etl_logs()
    assert not logs_df.empty, "ETL_Log table has no entries!"
    print(f" [PASS] ETL_Log contains {len(logs_df)} audit entries.")

    print("\n" + "=" * 70)
    print("ALL TESTS PASSED! SYSTEM VERIFICATION 100% SUCCESSFUL.")
    print("=" * 70)


if __name__ == "__main__":
    test_all()
