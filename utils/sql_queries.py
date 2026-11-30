"""
SQL Queries, Schema Definitions, and Views for Library Management Analytics.
Engineered to be SQLite-compliant and seamlessly adaptable to PostgreSQL.
"""

# Schema Creation Queries
CREATE_USERS_TABLE = """
CREATE TABLE IF NOT EXISTS Users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('Admin', 'Librarian')),
    full_name TEXT NOT NULL,
    avatar TEXT DEFAULT 'Scholar',
    security_question TEXT DEFAULT 'What is your favorite book?',
    security_answer_hash TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

CREATE_BOOKS_TABLE = """
CREATE TABLE IF NOT EXISTS Books (
    book_id INTEGER PRIMARY KEY AUTOINCREMENT,
    isbn TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    category TEXT NOT NULL,
    publisher TEXT NOT NULL,
    publication_year INTEGER NOT NULL,
    total_copies INTEGER NOT NULL CHECK(total_copies >= 0),
    available_copies INTEGER NOT NULL CHECK(available_copies >= 0 AND available_copies <= total_copies)
);
"""

CREATE_MEMBERS_TABLE = """
CREATE TABLE IF NOT EXISTS Members (
    member_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    phone TEXT NOT NULL,
    department TEXT NOT NULL,
    membership_date DATE NOT NULL,
    status TEXT NOT NULL DEFAULT 'Active' CHECK(status IN ('Active', 'Suspended', 'Inactive'))
);
"""

CREATE_TRANSACTIONS_TABLE = """
CREATE TABLE IF NOT EXISTS Transactions (
    issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER NOT NULL,
    member_id INTEGER NOT NULL,
    issue_date DATE NOT NULL,
    due_date DATE NOT NULL,
    return_date DATE,
    status TEXT NOT NULL DEFAULT 'Issued' CHECK(status IN ('Issued', 'Returned', 'Overdue')),
    FOREIGN KEY (book_id) REFERENCES Books(book_id) ON DELETE CASCADE,
    FOREIGN KEY (member_id) REFERENCES Members(member_id) ON DELETE CASCADE
);
"""

CREATE_ETL_LOG_TABLE = """
CREATE TABLE IF NOT EXISTS ETL_Log (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_file TEXT NOT NULL,
    record_id TEXT,
    rejection_reason TEXT NOT NULL,
    original_data TEXT,
    processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

# Indexes
CREATE_INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_books_isbn ON Books(isbn);",
    "CREATE INDEX IF NOT EXISTS idx_books_category ON Books(category);",
    "CREATE INDEX IF NOT EXISTS idx_members_email ON Members(email);",
    "CREATE INDEX IF NOT EXISTS idx_trans_book ON Transactions(book_id);",
    "CREATE INDEX IF NOT EXISTS idx_trans_member ON Transactions(member_id);",
    "CREATE INDEX IF NOT EXISTS idx_trans_status ON Transactions(status);",
    "CREATE INDEX IF NOT EXISTS idx_trans_issue_date ON Transactions(issue_date);"
]

# SQL Analytical Views
VIEW_MOST_BORROWED_BOOKS = """
CREATE VIEW IF NOT EXISTS v_most_borrowed_books AS
SELECT 
    b.book_id,
    b.isbn,
    b.title,
    b.author,
    b.category,
    b.total_copies,
    b.available_copies,
    COUNT(t.issue_id) AS borrow_count
FROM Books b
LEFT JOIN Transactions t ON b.book_id = t.book_id
GROUP BY b.book_id, b.isbn, b.title, b.author, b.category, b.total_copies, b.available_copies
ORDER BY borrow_count DESC;
"""

VIEW_OVERDUE_BOOKS = """
CREATE VIEW IF NOT EXISTS v_overdue_books AS
SELECT 
    t.issue_id,
    t.book_id,
    b.title AS book_title,
    b.category AS book_category,
    t.member_id,
    m.full_name AS member_name,
    m.email AS member_email,
    m.phone AS member_phone,
    m.department AS member_dept,
    t.issue_date,
    t.due_date,
    CAST((julianday(date('now')) - julianday(date(t.due_date))) AS INTEGER) AS overdue_days
FROM Transactions t
JOIN Books b ON t.book_id = b.book_id
JOIN Members m ON t.member_id = m.member_id
WHERE t.return_date IS NULL 
  AND date('now') > date(t.due_date)
ORDER BY overdue_days DESC;
"""

VIEW_MONTHLY_BORROWING = """
CREATE VIEW IF NOT EXISTS v_monthly_borrowing AS
SELECT 
    strftime('%Y-%m', issue_date) AS month_year,
    strftime('%Y', issue_date) AS issue_year,
    strftime('%m', issue_date) AS issue_month,
    COUNT(issue_id) AS total_borrows,
    COUNT(DISTINCT book_id) AS unique_books_borrowed,
    COUNT(DISTINCT member_id) AS active_borrowers
FROM Transactions
GROUP BY strftime('%Y-%m', issue_date), strftime('%Y', issue_date), strftime('%m', issue_date)
ORDER BY month_year ASC;
"""

VIEW_CATEGORY_BORROWING = """
CREATE VIEW IF NOT EXISTS v_category_borrowing AS
SELECT 
    b.category,
    COUNT(t.issue_id) AS total_borrows,
    COUNT(DISTINCT b.book_id) AS distinct_books_circulated
FROM Books b
JOIN Transactions t ON b.book_id = t.book_id
GROUP BY b.category
ORDER BY total_borrows DESC;
"""

VIEW_MEMBER_BORROWING = """
CREATE VIEW IF NOT EXISTS v_member_borrowing AS
SELECT 
    m.member_id,
    m.full_name,
    m.email,
    m.department,
    m.status AS membership_status,
    COUNT(t.issue_id) AS total_borrows,
    SUM(CASE WHEN t.return_date IS NULL THEN 1 ELSE 0 END) AS currently_borrowed,
    SUM(CASE WHEN t.return_date IS NULL AND date('now') > date(t.due_date) THEN 1 ELSE 0 END) AS overdue_count
FROM Members m
LEFT JOIN Transactions t ON m.member_id = t.member_id
GROUP BY m.member_id, m.full_name, m.email, m.department, m.status
ORDER BY total_borrows DESC;
"""

VIEW_RETURN_STATUS = """
CREATE VIEW IF NOT EXISTS v_return_status AS
SELECT 
    t.issue_id,
    t.book_id,
    b.title AS book_title,
    t.member_id,
    m.full_name AS member_name,
    t.issue_date,
    t.due_date,
    t.return_date,
    CASE 
        WHEN t.return_date IS NULL AND date('now') > date(t.due_date) THEN 'Overdue'
        WHEN t.return_date IS NULL THEN 'Currently Borrowed'
        WHEN date(t.return_date) <= date(t.due_date) THEN 'Returned On-Time'
        ELSE 'Returned Late'
    END AS circulation_status,
    CASE
        WHEN t.return_date IS NOT NULL AND date(t.return_date) > date(t.due_date) 
            THEN CAST((julianday(t.return_date) - julianday(t.due_date)) AS INTEGER)
        WHEN t.return_date IS NULL AND date('now') > date(t.due_date)
            THEN CAST((julianday('now') - julianday(t.due_date)) AS INTEGER)
        ELSE 0
    END AS delay_days
FROM Transactions t
JOIN Books b ON t.book_id = b.book_id
JOIN Members m ON t.member_id = m.member_id;
"""

ALL_VIEWS = [
    VIEW_MOST_BORROWED_BOOKS,
    VIEW_OVERDUE_BOOKS,
    VIEW_MONTHLY_BORROWING,
    VIEW_CATEGORY_BORROWING,
    VIEW_MEMBER_BORROWING,
    VIEW_RETURN_STATUS
]
