"""
Sample Data Generator and Initializer for Library Management Analytics System.
Generates realistic college library books, registered members, and circulation transactions.
Saves CSV files to data/ and provides idempotent database seeding.
"""

import os
from datetime import datetime, date, timedelta
import random
from typing import Tuple, List, Dict
import pandas as pd
from config import DATA_DIR, BOOK_CATEGORIES, DEPARTMENTS
from database import get_connection, init_db, sync_overdue_statuses
from auth import seed_default_users

# -------------------------------------------------------------
# 36 Realistic Academic Books
# -------------------------------------------------------------
SAMPLE_BOOKS_DATA = [
    # Programming
    {"isbn": "978-0132350884", "title": "Clean Code: A Handbook of Agile Software Craftsmanship", "author": "Robert C. Martin", "category": "Programming", "publisher": "Prentice Hall", "year": 2008, "copies": 8},
    {"isbn": "978-0201633610", "title": "Design Patterns: Elements of Reusable Object-Oriented Software", "author": "Erich Gamma, Richard Helm", "category": "Programming", "publisher": "Addison-Wesley", "year": 1994, "copies": 6},
    {"isbn": "978-1491957660", "title": "Fluent Python: Clear, Concise, and Effective Programming", "author": "Luciano Ramalho", "category": "Programming", "publisher": "O'Reilly Media", "year": 2022, "copies": 5},
    {"isbn": "978-0262033848", "title": "Introduction to Algorithms (CLRS 3rd Edition)", "author": "Thomas H. Cormen, Charles E. Leiserson", "category": "Programming", "publisher": "MIT Press", "year": 2009, "copies": 10},
    {"isbn": "978-1449355739", "title": "Learning Python: Powerful Object-Oriented Programming", "author": "Mark Lutz", "category": "Programming", "publisher": "O'Reilly Media", "year": 2013, "copies": 7},
    {"isbn": "978-0131103627", "title": "The C Programming Language (2nd Edition)", "author": "Brian W. Kernighan, Dennis M. Ritchie", "category": "Programming", "publisher": "Prentice Hall", "year": 1988, "copies": 6},

    # Database
    {"isbn": "978-0133970777", "title": "Fundamentals of Database Systems (7th Edition)", "author": "Ramez Elmasri, Shamkant B. Navathe", "category": "Database", "publisher": "Pearson", "year": 2016, "copies": 8},
    {"isbn": "978-0078022159", "title": "Database System Concepts (6th Edition)", "author": "Abraham Silberschatz, Henry F. Korth", "category": "Database", "publisher": "McGraw-Hill", "year": 2010, "copies": 7},
    {"isbn": "978-1449373320", "title": "Designing Data-Intensive Applications", "author": "Martin Kleppmann", "category": "Database", "publisher": "O'Reilly Media", "year": 2017, "copies": 9},
    {"isbn": "978-1593278274", "title": "Practical SQL: A Beginner's Guide to Storytelling with Data", "author": "Anthony DeBarros", "category": "Database", "publisher": "No Starch Press", "year": 2018, "copies": 5},
    {"isbn": "978-1491956830", "title": "High Performance MySQL (4th Edition)", "author": "Silvia Botros, Jeremy Tinley", "category": "Database", "publisher": "O'Reilly Media", "year": 2021, "copies": 4},

    # Mathematics
    {"isbn": "978-0073383095", "title": "Discrete Mathematics and Its Applications", "author": "Kenneth H. Rosen", "category": "Mathematics", "publisher": "McGraw-Hill", "year": 2012, "copies": 9},
    {"isbn": "978-0980232714", "title": "Linear Algebra and Its Applications", "author": "Gilbert Strang", "category": "Mathematics", "publisher": "Wellesley-Cambridge", "year": 2016, "copies": 6},
    {"isbn": "978-0471433323", "title": "Advanced Engineering Mathematics", "author": "Erwin Kreyszig", "category": "Mathematics", "publisher": "John Wiley & Sons", "year": 2011, "copies": 8},
    {"isbn": "978-0387953854", "title": "Introductory Combinatorics", "author": "Richard A. Brualdi", "category": "Mathematics", "publisher": "Springer", "year": 2004, "copies": 4},
    {"isbn": "978-0134437774", "title": "Probability and Statistics for Engineers & Scientists", "author": "Ronald E. Walpole", "category": "Mathematics", "publisher": "Pearson", "year": 2017, "copies": 7},

    # Science
    {"isbn": "978-0134092508", "title": "University Physics with Modern Physics", "author": "Hugh D. Young, Roger A. Freedman", "category": "Science", "publisher": "Pearson", "year": 2019, "copies": 8},
    {"isbn": "978-1464126147", "title": "Molecular Biology of the Cell", "author": "Bruce Alberts, Alexander Johnson", "category": "Science", "publisher": "Garland Science", "year": 2015, "copies": 5},
    {"isbn": "978-0199204632", "title": "Physical Chemistry: Thermodynamics, Structure, and Change", "author": "Peter Atkins, Julio de Paula", "category": "Science", "publisher": "Oxford University Press", "year": 2014, "copies": 6},
    {"isbn": "978-0470879528", "title": "Principles of Neural Science", "author": "Eric R. Kandel, James H. Schwartz", "category": "Science", "publisher": "McGraw-Hill", "year": 2013, "copies": 4},

    # Technology
    {"isbn": "978-0133594140", "title": "Computer Networks (5th Edition)", "author": "Andrew S. Tanenbaum, David J. Wetherall", "category": "Technology", "publisher": "Pearson", "year": 2010, "copies": 7},
    {"isbn": "978-0132126953", "title": "Operating Systems: Internals and Design Principles", "author": "William Stallings", "category": "Technology", "publisher": "Prentice Hall", "year": 2014, "copies": 6},
    {"isbn": "978-0128114070", "title": "Computer Architecture: A Quantitative Approach", "author": "John L. Hennessy, David A. Patterson", "category": "Technology", "publisher": "Morgan Kaufmann", "year": 2017, "copies": 5},
    {"isbn": "978-0262035613", "title": "Deep Learning (Adaptive Computation and Machine Learning)", "author": "Ian Goodfellow, Yoshua Bengio", "category": "Technology", "publisher": "MIT Press", "year": 2016, "copies": 8},
    {"isbn": "978-1492032649", "title": "Hands-On Machine Learning with Scikit-Learn, Keras, & TensorFlow", "author": "Aurélien Géron", "category": "Technology", "publisher": "O'Reilly Media", "year": 2022, "copies": 9},

    # History
    {"isbn": "978-0062316097", "title": "Sapiens: A Brief History of Humankind", "author": "Yuval Noah Harari", "category": "History", "publisher": "Harper", "year": 2015, "copies": 6},
    {"isbn": "978-0393317558", "title": "Guns, Germs, and Steel: The Fates of Human Societies", "author": "Jared Diamond", "category": "History", "publisher": "W. W. Norton", "year": 1999, "copies": 5},
    {"isbn": "978-0143127741", "title": "The Silk Roads: A New History of the World", "author": "Peter Frankopan", "category": "History", "publisher": "Vintage", "year": 2016, "copies": 4},
    {"isbn": "978-0679767640", "title": "A History of the Modern World", "author": "R. R. Palmer, Joel Colton", "category": "History", "publisher": "Knopf", "year": 2002, "copies": 5},

    # Fiction & Literature
    {"isbn": "978-0451524935", "title": "1984 (Centennial Edition)", "author": "George Orwell", "category": "Fiction", "publisher": "Signet Classic", "year": 1950, "copies": 7},
    {"isbn": "978-0060935467", "title": "To Kill a Mockingbird", "author": "Harper Lee", "category": "Fiction", "publisher": "Harper Perennial", "year": 1960, "copies": 6},
    {"isbn": "978-0743273565", "title": "The Great Gatsby", "author": "F. Scott Fitzgerald", "category": "Fiction", "publisher": "Scribner", "year": 1925, "copies": 6},
    {"isbn": "978-0547928227", "title": "The Hobbit", "author": "J.R.R. Tolkien", "category": "Fiction", "publisher": "Mariner Books", "year": 1937, "copies": 5},

    # Economics & Management
    {"isbn": "978-0143115266", "title": "Thinking, Fast and Slow", "author": "Daniel Kahneman", "category": "Economics", "publisher": "Farrar, Straus and Giroux", "year": 2011, "copies": 6},
    {"isbn": "978-0679772897", "title": "The Wealth of Nations", "author": "Adam Smith", "category": "Economics", "publisher": "Modern Library", "year": 1994, "copies": 4},
    {"isbn": "978-0321278654", "title": "Extreme Programming Explained: Embrace Change", "author": "Kent Beck", "category": "Engineering", "publisher": "Addison-Wesley", "year": 2004, "copies": 5}
]

# -------------------------------------------------------------
# 25 Realistic Library Members
# -------------------------------------------------------------
SAMPLE_MEMBERS_DATA = [
    {"name": "Aarav Sharma", "email": "aarav.sharma@college.edu", "phone": "9811223344", "dept": "Computer Science & Engineering", "date": "2023-08-15", "status": "Active"},
    {"name": "Ananya Iyer", "email": "ananya.iyer@college.edu", "phone": "9822334455", "dept": "Information Technology", "date": "2023-08-16", "status": "Active"},
    {"name": "Rohan Patel", "email": "rohan.patel@college.edu", "phone": "9833445566", "dept": "Computer Science & Engineering", "date": "2023-08-20", "status": "Active"},
    {"name": "Priya Nair", "email": "priya.nair@college.edu", "phone": "9844556677", "dept": "Electrical Engineering", "date": "2023-09-01", "status": "Active"},
    {"name": "Vikram Malhotra", "email": "vikram.m@college.edu", "phone": "9855667788", "dept": "Mechanical Engineering", "date": "2023-09-05", "status": "Active"},
    {"name": "Sneha Kulkarni", "email": "sneha.k@college.edu", "phone": "9866778899", "dept": "Mathematics & Computing", "date": "2023-09-10", "status": "Active"},
    {"name": "Aditya Verma", "email": "aditya.v@college.edu", "phone": "9877889900", "dept": "Computer Science & Engineering", "date": "2023-09-12", "status": "Active"},
    {"name": "Meera Joshi", "email": "meera.joshi@college.edu", "phone": "9888990011", "dept": "Physics & Applied Sciences", "date": "2023-09-15", "status": "Active"},
    {"name": "Karthik Menon", "email": "karthik.m@college.edu", "phone": "9899001122", "dept": "Civil Engineering", "date": "2023-09-20", "status": "Active"},
    {"name": "Divya Reddy", "email": "divya.reddy@college.edu", "phone": "9812345678", "dept": "Information Technology", "date": "2023-10-01", "status": "Active"},
    {"name": "Arjun Singhania", "email": "arjun.s@college.edu", "phone": "9823456789", "dept": "Business Administration", "date": "2023-10-05", "status": "Active"},
    {"name": "Pooja Hegde", "email": "pooja.hegde@college.edu", "phone": "9834567890", "dept": "Computer Science & Engineering", "date": "2023-10-10", "status": "Active"},
    {"name": "Rahul Deshmukh", "email": "rahul.d@college.edu", "phone": "9845678901", "dept": "Mechanical Engineering", "date": "2023-11-01", "status": "Active"},
    {"name": "Neha Choudhury", "email": "neha.c@college.edu", "phone": "9856789012", "dept": "Mathematics & Computing", "date": "2023-11-05", "status": "Active"},
    {"name": "Siddharth Sen", "email": "siddharth.s@college.edu", "phone": "9867890123", "dept": "Electrical Engineering", "date": "2023-11-12", "status": "Active"},
    {"name": "Tanvi Bhatt", "email": "tanvi.bhatt@college.edu", "phone": "9878901234", "dept": "Computer Science & Engineering", "date": "2023-12-01", "status": "Active"},
    {"name": "Gaurav Kapoor", "email": "gaurav.k@college.edu", "phone": "9889012345", "dept": "Civil Engineering", "date": "2024-01-10", "status": "Active"},
    {"name": "Ishita Saxena", "email": "ishita.s@college.edu", "phone": "9890123456", "dept": "Physics & Applied Sciences", "date": "2024-01-15", "status": "Active"},
    {"name": "Varun Banerjee", "email": "varun.b@college.edu", "phone": "9811122233", "dept": "Information Technology", "date": "2024-02-01", "status": "Active"},
    {"name": "Riya Ghosh", "email": "riya.ghosh@college.edu", "phone": "9822233344", "dept": "Business Administration", "date": "2024-02-10", "status": "Active"},
    {"name": "Dr. Ramesh Gupta", "email": "ramesh.gupta@college.edu", "phone": "9833344455", "dept": "Computer Science & Engineering", "date": "2022-01-15", "status": "Active"},
    {"name": "Dr. Sunita Rao", "email": "sunita.rao@college.edu", "phone": "9844455566", "dept": "Mathematics & Computing", "date": "2022-03-20", "status": "Active"},
    {"name": "Prof. Alok Mathur", "email": "alok.mathur@college.edu", "phone": "9855566677", "dept": "Electrical Engineering", "date": "2022-07-01", "status": "Active"},
    {"name": "Kabir Das", "email": "kabir.das@college.edu", "phone": "9866677788", "dept": "Mechanical Engineering", "date": "2023-01-10", "status": "Suspended"},
    {"name": "Simran Kaur", "email": "simran.kaur@college.edu", "phone": "9877788899", "dept": "Information Technology", "date": "2023-05-18", "status": "Inactive"}
]


def generate_sample_csv_files() -> Tuple[str, str, str]:
    """Generates clean CSV files for Books, Members, and Transactions."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    books_file = DATA_DIR / "books.csv"
    members_file = DATA_DIR / "members.csv"
    transactions_file = DATA_DIR / "transactions.csv"

    # Books DataFrame
    books_records = []
    for i, b in enumerate(SAMPLE_BOOKS_DATA, 1):
        books_records.append({
            "book_id": i,
            "isbn": b["isbn"],
            "title": b["title"],
            "author": b["author"],
            "category": b["category"],
            "publisher": b["publisher"],
            "publication_year": b["year"],
            "total_copies": b["copies"],
            "available_copies": b["copies"]  # Will adjust after transactions
        })
    df_books = pd.DataFrame(books_records)
    df_books.to_csv(books_file, index=False)

    # Members DataFrame
    members_records = []
    for i, m in enumerate(SAMPLE_MEMBERS_DATA, 1):
        members_records.append({
            "member_id": i,
            "full_name": m["name"],
            "email": m["email"],
            "phone": m["phone"],
            "department": m["dept"],
            "membership_date": m["date"],
            "status": m["status"]
        })
    df_members = pd.DataFrame(members_records)
    df_members.to_csv(members_file, index=False)

    # Generate 115+ realistic Transactions
    random.seed(42)  # Deterministic generation
    today = date.today()
    transactions_records = []
    active_borrows_per_book = {b["book_id"]: 0 for b in books_records}

    # 1. Historical Returned On-Time (65 transactions)
    for t_id in range(1, 66):
        b_id = random.randint(1, len(books_records))
        m_id = random.randint(1, 23)  # active members
        # Issued between 40 and 200 days ago
        days_ago = random.randint(40, 220)
        issue_d = today - timedelta(days=days_ago)
        due_d = issue_d + timedelta(days=14)
        # Returned within 5 to 13 days (on-time)
        return_d = issue_d + timedelta(days=random.randint(4, 13))

        transactions_records.append({
            "issue_id": t_id,
            "book_id": b_id,
            "member_id": m_id,
            "issue_date": issue_d.strftime("%Y-%m-%d"),
            "due_date": due_d.strftime("%Y-%m-%d"),
            "return_date": return_d.strftime("%Y-%m-%d"),
            "status": "Returned"
        })

    # 2. Historical Returned Late (25 transactions)
    for t_id in range(66, 91):
        b_id = random.randint(1, len(books_records))
        m_id = random.randint(1, 23)
        days_ago = random.randint(30, 180)
        issue_d = today - timedelta(days=days_ago)
        due_d = issue_d + timedelta(days=14)
        # Returned 16 to 32 days after issue (2 to 18 days late)
        return_d = issue_d + timedelta(days=random.randint(16, 32))

        transactions_records.append({
            "issue_id": t_id,
            "book_id": b_id,
            "member_id": m_id,
            "issue_date": issue_d.strftime("%Y-%m-%d"),
            "due_date": due_d.strftime("%Y-%m-%d"),
            "return_date": return_d.strftime("%Y-%m-%d"),
            "status": "Returned"
        })

    # 3. Currently Borrowed (On schedule, 15 transactions)
    for t_id in range(91, 106):
        b_id = random.randint(1, len(books_records))
        m_id = random.randint(1, 23)
        # Issued within last 12 days
        days_ago = random.randint(1, 11)
        issue_d = today - timedelta(days=days_ago)
        due_d = issue_d + timedelta(days=14)

        transactions_records.append({
            "issue_id": t_id,
            "book_id": b_id,
            "member_id": m_id,
            "issue_date": issue_d.strftime("%Y-%m-%d"),
            "due_date": due_d.strftime("%Y-%m-%d"),
            "return_date": None,
            "status": "Issued"
        })
        active_borrows_per_book[b_id] += 1

    # 4. Currently Overdue (12 transactions)
    for t_id in range(106, 118):
        b_id = random.randint(1, len(books_records))
        m_id = random.randint(1, 23)
        # Issued 20 to 45 days ago, due was 6 to 31 days ago
        days_ago = random.randint(20, 50)
        issue_d = today - timedelta(days=days_ago)
        due_d = issue_d + timedelta(days=14)

        transactions_records.append({
            "issue_id": t_id,
            "book_id": b_id,
            "member_id": m_id,
            "issue_date": issue_d.strftime("%Y-%m-%d"),
            "due_date": due_d.strftime("%Y-%m-%d"),
            "return_date": None,
            "status": "Overdue"
        })
        active_borrows_per_book[b_id] += 1

    df_trans = pd.DataFrame(transactions_records)
    df_trans.to_csv(transactions_file, index=False)

    # Adjust available copies in books.csv to reflect active loans
    for b in books_records:
        borrowed = active_borrows_per_book[b["book_id"]]
        b["available_copies"] = max(0, b["total_copies"] - borrowed)
    df_books_updated = pd.DataFrame(books_records)
    df_books_updated.to_csv(books_file, index=False)

    # Also generate a test dirty CSV for ETL evaluation
    generate_etl_dirty_sample_file()

    return str(books_file), str(members_file), str(transactions_file)


def generate_etl_dirty_sample_file() -> str:
    """Generates an ETL testing CSV containing deliberate formatting and data quality anomalies."""
    dirty_file = DATA_DIR / "dirty_test_records.csv"
    dirty_data = [
        {"book_id": 901, "isbn": "INVALID_ISBN_123", "title": "Dirty Record 1 - Bad ISBN", "author": "John Doe", "category": "Programming", "publisher": "Test Press", "publication_year": 2021, "total_copies": 5, "available_copies": 5},
        {"book_id": 902, "isbn": "978-0132350884", "title": "Dirty Record 2 - Duplicate ISBN", "author": "Duplicate Author", "category": "Programming", "publisher": "Test Press", "publication_year": 2020, "total_copies": 3, "available_copies": 3},
        {"book_id": 903, "isbn": "978-9999999991", "title": "Dirty Record 3 - Negative Copies", "author": "Error Maker", "category": "Science", "publisher": "Void Press", "publication_year": 2019, "total_copies": -4, "available_copies": -4},
        {"book_id": 904, "isbn": "978-9999999992", "title": "Dirty Record 4 - Future Year", "author": "Time Traveler", "category": "Technology", "publisher": "Future Books", "publication_year": 2999, "total_copies": 5, "available_copies": 5},
        {"book_id": 905, "isbn": "978-9999999993", "title": None, "author": "Missing Title", "category": "Fiction", "publisher": "Ghost Press", "publication_year": 2018, "total_copies": 2, "available_copies": 2},
    ]
    pd.DataFrame(dirty_data).to_csv(dirty_file, index=False)
    return str(dirty_file)


def seed_demo_data(reset: bool = False) -> Tuple[bool, str]:
    """
    Populates SQLite database with comprehensive demo dataset.
    If reset=True, clears existing books, members, transactions, and reloads.
    """
    init_db()
    seed_default_users()

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) AS cnt FROM Books")
        books_count = cursor.fetchone()["cnt"]

        if books_count > 0 and not reset:
            return True, "Database already contains data. Use 'Reset Demo Data' if you wish to reload."

        # Clear existing tables if reset is requested
        if reset:
            cursor.execute("DELETE FROM Transactions")
            cursor.execute("DELETE FROM Books")
            cursor.execute("DELETE FROM Members")
            cursor.execute("DELETE FROM ETL_Log")
            cursor.execute("DELETE FROM Users")
            conn.commit()
            seed_default_users()

        # Generate fresh CSV files
        books_path, members_path, trans_path = generate_sample_csv_files()

        # Read CSVs into DataFrames
        df_books = pd.read_csv(books_path)
        df_members = pd.read_csv(members_path)
        df_trans = pd.read_csv(trans_path)

        # Insert Books
        for _, b in df_books.iterrows():
            cursor.execute("""
                INSERT OR REPLACE INTO Books (book_id, isbn, title, author, category, publisher, publication_year, total_copies, available_copies)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (int(b["book_id"]), str(b["isbn"]), str(b["title"]), str(b["author"]), str(b["category"]), 
                  str(b["publisher"]), int(b["publication_year"]), int(b["total_copies"]), int(b["available_copies"])))

        # Insert Members
        for _, m in df_members.iterrows():
            cursor.execute("""
                INSERT OR REPLACE INTO Members (member_id, full_name, email, phone, department, membership_date, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (int(m["member_id"]), str(m["full_name"]), str(m["email"]), str(m["phone"]), 
                  str(m["department"]), str(m["membership_date"]), str(m["status"])))

        # Insert Transactions
        for _, t in df_trans.iterrows():
            ret_val = str(t["return_date"]) if pd.notna(t["return_date"]) and str(t["return_date"]).strip() != "" else None
            cursor.execute("""
                INSERT OR REPLACE INTO Transactions (issue_id, book_id, member_id, issue_date, due_date, return_date, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (int(t["issue_id"]), int(t["book_id"]), int(t["member_id"]), str(t["issue_date"]), 
                  str(t["due_date"]), ret_val, str(t["status"])))

        # Ensure available copies accurately reflect unreturned loans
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
        sync_overdue_statuses()
        return True, f"Demo dataset successfully seeded! Loaded {len(df_books)} books, {len(df_members)} members, and {len(df_trans)} transactions."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to seed demo data: {str(e)}"
    finally:
        conn.close()
