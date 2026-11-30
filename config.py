import os
from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent
DATABASE_DIR = BASE_DIR / "database"
DATA_DIR = BASE_DIR / "data"
DATABASE_PATH = DATABASE_DIR / "library.db"

# Ensure essential directories exist
DATABASE_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)

# App Info
APP_TITLE = "Library Management Analytics"
APP_SUBTITLE = "Your library activity at a glance."
APP_VERSION = "2.1.0"
COLLEGE_NAME = "Apex Institute of Technology & Science"

# Top Navigation Items (used by app.py and horizontal navbar)
NAV_ITEMS = [
    "Dashboard",
    "Books",
    "Members",
    "Transactions",
    "Analytics",
    "ETL",
    "Profile"
]
NAVIGATION_ITEMS = NAV_ITEMS

# Roles
ROLE_ADMIN = "Admin"
ROLE_LIBRARIAN = "Librarian"
ROLES = [ROLE_ADMIN, ROLE_LIBRARIAN]

# Circulation Rules
LOAN_PERIOD_DAYS = 14
FINE_PER_DAY = 2.0

# -------------------------------------------------------------------------
# COLOR PALETTE: Premium Cool-Warm Theme
# Balanced combination of cool (Deep Slate, Muted Teal, Dusty Blue, Soft Sage)
# and warm (Warm Ivory, Soft Sand, Terracotta, Muted Copper) tones.
# Completely emoji-free, zero neon, zero gradients.
# -------------------------------------------------------------------------
THEME_COLORS = {
    # Cool Tones
    "deep_slate": "#334155",
    "muted_teal": "#477F7A",
    "dusty_blue": "#6689A5",
    "soft_sage": "#A3B7A3",

    # Warm Tones
    "warm_ivory": "#F6F1E9",
    "soft_sand": "#E9DED0",
    "terracotta": "#C47C60",
    "muted_copper": "#B87355",

    # Neutral Tones
    "charcoal": "#292D2C",
    "warm_grey": "#77736D",
    "white": "#FFFFFF",

    # Semantic Mappings
    "background": "#F6F1E9",
    "navigation": "#FFFFFF",
    "primary": "#477F7A",           # Muted Teal for primary actions
    "primary_hover": "#3B6965",
    "secondary": "#C47C60",         # Terracotta for secondary actions
    "secondary_hover": "#B06B52",
    "accent_blue": "#6689A5",
    "success": "#A3B7A3",           # Soft Sage
    "warning": "#B87355",           # Muted Copper
    "danger": "#BA3C2A",            # Muted Red
    "card_bg": "#FFFFFF",
    "border_clean": "#E2D9CC",
    "border_subtle": "rgba(41, 45, 44, 0.08)",
}

# Avatar Presets (Completely Emoji-Free)
DEFAULT_AVATARS = [
    "Scholar",
    "Bibliophile",
    "Tech Lead",
    "Researcher",
    "Analyst",
    "Dean",
    "Navigator",
    "Fellow"
]

# Book Categories
BOOK_CATEGORIES = [
    "Programming",
    "Database",
    "Mathematics",
    "Science",
    "Technology",
    "History",
    "Fiction",
    "Economics",
    "Literature",
    "Engineering"
]

# Member Departments
DEPARTMENTS = [
    "Computer Science & Engineering",
    "Information Technology",
    "Electrical Engineering",
    "Mechanical Engineering",
    "Civil Engineering",
    "Mathematics & Computing",
    "Physics & Applied Sciences",
    "Business Administration"
]

# Top Navigation Tabs
NAV_ITEMS = [
    "Dashboard",
    "Books",
    "Members",
    "Transactions",
    "Analytics",
    "ETL",
    "Profile"
]
