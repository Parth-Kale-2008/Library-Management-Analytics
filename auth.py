"""
Authentication and User Management Module for Library Management Analytics System.
Includes cryptographically secure PBKDF2 hashing, session management, and role-based access.
"""

import hashlib
import hmac
import os
import re
from typing import Any, Dict, Optional, Tuple
from database import get_connection, execute_action, fetch_one
from config import ROLE_ADMIN, ROLE_LIBRARIAN


def hash_password(password: str, salt: Optional[str] = None) -> str:
    """Hashes a password using PBKDF2-HMAC-SHA256 with a unique cryptographic salt."""
    if not salt:
        salt = os.urandom(16).hex()
    pwd_hash = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        100_000
    ).hex()
    return f"{salt}${pwd_hash}"


def verify_password(stored_password_hash: str, provided_password: str) -> bool:
    """Verifies a password against the stored salt$hash in constant time."""
    try:
        salt, expected_hash = stored_password_hash.split("$", 1)
        actual_hash = hashlib.pbkdf2_hmac(
            'sha256',
            provided_password.encode('utf-8'),
            salt.encode('utf-8'),
            100_000
        ).hex()
        return hmac.compare_digest(expected_hash, actual_hash)
    except Exception:
        return False


def validate_email(email: str) -> bool:
    """Checks if email format matches standard pattern."""
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return bool(re.match(pattern, email.strip()))


def seed_default_users() -> None:
    """Creates default Admin and Librarian accounts if Users table has no users."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) AS cnt FROM Users")
        if cursor.fetchone()["cnt"] == 0:
            # Create default Admin
            admin_pwd = hash_password("Admin@123")
            admin_ans = hash_password("clean code")
            cursor.execute("""
                INSERT INTO Users (username, email, password_hash, role, full_name, avatar, security_question, security_answer_hash)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, ("admin", "admin@college.edu", admin_pwd, ROLE_ADMIN, "Chief Administrator", "Scholar", 
                  "What is your favorite book?", admin_ans))

            # Create default Librarian
            lib_pwd = hash_password("Lib@123")
            lib_ans = hash_password("pride and prejudice")
            cursor.execute("""
                INSERT INTO Users (username, email, password_hash, role, full_name, avatar, security_question, security_answer_hash)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, ("librarian", "librarian@college.edu", lib_pwd, ROLE_LIBRARIAN, "Senior Librarian", "Bibliophile",
                  "What is your favorite book?", lib_ans))

            conn.commit()
    finally:
        conn.close()


def authenticate_user(username_or_email: str, password: str) -> Optional[Dict[str, Any]]:
    """Authenticates a user by username or email and validates password."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        val = username_or_email.strip().lower()
        cursor.execute("""
            SELECT user_id, username, email, password_hash, role, full_name, avatar, created_at, security_question
            FROM Users 
            WHERE LOWER(username) = ? OR LOWER(email) = ?
        """, (val, val))
        user = cursor.fetchone()
        if user and verify_password(user["password_hash"], password):
            user_dict = dict(user)
            del user_dict["password_hash"]
            return user_dict
        return None
    finally:
        conn.close()


def register_user(username: str, email: str, password: str, role: str, 
                  full_name: str, security_question: str, security_answer: str) -> Tuple[bool, str]:
    """Registers a new user with validation checks."""
    username = username.strip()
    email = email.strip().lower()
    full_name = full_name.strip()

    if len(username) < 3:
        return False, "Username must be at least 3 characters long."
    if not re.match(r"^[a-zA-Z0-9_]+$", username):
        return False, "Username can only contain letters, numbers, and underscores."
    if not validate_email(email):
        return False, "Please enter a valid email address."
    if len(password) < 6:
        return False, "Password must be at least 6 characters long."
    if not full_name:
        return False, "Please enter your full name."
    if not security_answer.strip():
        return False, "Please provide a security answer for password recovery."

    conn = get_connection()
    try:
        cursor = conn.cursor()
        # Check duplicate username
        cursor.execute("SELECT user_id FROM Users WHERE LOWER(username) = ?", (username.lower(),))
        if cursor.fetchone():
            return False, f"Username '{username}' is already taken."

        # Check duplicate email
        cursor.execute("SELECT user_id FROM Users WHERE LOWER(email) = ?", (email,))
        if cursor.fetchone():
            return False, f"Email '{email}' is already registered."

        pwd_hash = hash_password(password)
        ans_hash = hash_password(security_answer.strip().lower())

        cursor.execute("""
            INSERT INTO Users (username, email, password_hash, role, full_name, avatar, security_question, security_answer_hash)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (username, email, pwd_hash, role, full_name, "Scholar", security_question, ans_hash))
        conn.commit()
        return True, "Registration successful! You can now log in."
    except Exception as e:
        conn.rollback()
        return False, f"Registration failed: {str(e)}"
    finally:
        conn.close()


def get_user_security_question(username_or_email: str) -> Optional[Tuple[int, str]]:
    """Returns user_id and security question for a user."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        val = username_or_email.strip().lower()
        cursor.execute("SELECT user_id, security_question FROM Users WHERE LOWER(username) = ? OR LOWER(email) = ?", (val, val))
        row = cursor.fetchone()
        if row:
            return row["user_id"], row["security_question"]
        return None
    finally:
        conn.close()


def verify_and_reset_password(user_id: int, security_answer: str, new_password: str) -> Tuple[bool, str]:
    """Verifies security answer and resets the password."""
    if len(new_password) < 6:
        return False, "New password must be at least 6 characters long."

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT security_answer_hash FROM Users WHERE user_id = ?", (user_id,))
        row = cursor.fetchone()
        if not row:
            return False, "User not found."

        if not verify_password(row["security_answer_hash"], security_answer.strip().lower()):
            return False, "Incorrect security answer."

        new_pwd_hash = hash_password(new_password)
        cursor.execute("UPDATE Users SET password_hash = ? WHERE user_id = ?", (new_pwd_hash, user_id))
        conn.commit()
        return True, "Password has been reset successfully! You can now log in."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to reset password: {str(e)}"
    finally:
        conn.close()


def update_profile(user_id: int, full_name: str, email: str, avatar: str) -> Tuple[bool, str]:
    """Updates profile details for the currently logged in user."""
    full_name = full_name.strip()
    email = email.strip().lower()

    if not full_name:
        return False, "Full name cannot be empty."
    if not validate_email(email):
        return False, "Invalid email address format."

    conn = get_connection()
    try:
        cursor = conn.cursor()
        # Ensure email not taken by another user
        cursor.execute("SELECT user_id FROM Users WHERE LOWER(email) = ? AND user_id != ?", (email, user_id))
        if cursor.fetchone():
            return False, f"Email '{email}' is already used by another account."

        cursor.execute("""
            UPDATE Users 
            SET full_name = ?, email = ?, avatar = ? 
            WHERE user_id = ?
        """, (full_name, email, avatar, user_id))
        conn.commit()
        return True, "Profile updated successfully!"
    except Exception as e:
        conn.rollback()
        return False, f"Failed to update profile: {str(e)}"
    finally:
        conn.close()


def change_password(user_id: int, old_password: str, new_password: str) -> Tuple[bool, str]:
    """Changes password after verifying existing password."""
    if len(new_password) < 6:
        return False, "New password must be at least 6 characters long."

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT password_hash FROM Users WHERE user_id = ?", (user_id,))
        row = cursor.fetchone()
        if not row:
            return False, "User not found."

        if not verify_password(row["password_hash"], old_password):
            return False, "Current password is incorrect."

        new_pwd_hash = hash_password(new_password)
        cursor.execute("UPDATE Users SET password_hash = ? WHERE user_id = ?", (new_pwd_hash, user_id))
        conn.commit()
        return True, "Password changed successfully!"
    except Exception as e:
        conn.rollback()
        return False, f"Failed to change password: {str(e)}"
    finally:
        conn.close()


def update_user_role(admin_user_id: int, target_user_id: int, new_role: str) -> Tuple[bool, str]:
    """Admin privilege to update another user's role."""
    if new_role not in [ROLE_ADMIN, ROLE_LIBRARIAN]:
        return False, "Invalid role specified."

    conn = get_connection()
    try:
        cursor = conn.cursor()
        # Verify executor is admin
        cursor.execute("SELECT role FROM Users WHERE user_id = ?", (admin_user_id,))
        exec_user = cursor.fetchone()
        if not exec_user or exec_user["role"] != ROLE_ADMIN:
            return False, "Permission denied: Only Administrators can modify user roles."

        cursor.execute("UPDATE Users SET role = ? WHERE user_id = ?", (new_role, target_user_id))
        conn.commit()
        return True, f"User role updated to {new_role}."
    except Exception as e:
        conn.rollback()
        return False, f"Failed to update role: {str(e)}"
    finally:
        conn.close()
