"""
UI Components, Custom CSS, and Modern Visual Elements for Streamlit.
Crafted with Premium Cool-Warm Theme: Warm Ivory, Soft Sand, Muted Teal, Terracotta, Charcoal.
Completely emoji-free with clean, minimal Lucide-style outline SVG icons.
Zero neon, zero gradients, subtle glassmorphism, and balanced contrast.
"""

import streamlit as st
import pandas as pd
from typing import Optional, Any, Dict, List
import plotly.graph_objects as go

try:
    from config import THEME_COLORS, NAV_ITEMS
except ImportError:
    import config
    import importlib
    importlib.reload(config)
    THEME_COLORS = getattr(config, "THEME_COLORS", {})
    NAV_ITEMS = getattr(config, "NAV_ITEMS", [
        "Dashboard", "Books", "Members", "Transactions", "Analytics", "ETL", "Profile"
    ])


# -------------------------------------------------------------------------
# Minimal Lucide-Style Outline SVG Icons (Completely Emoji-Free)
# -------------------------------------------------------------------------
SVG_ICONS = {
    "book": '<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1-2.5-2.5Z"/><path d="M6 6h10"/><path d="M6 10h10"/></svg>',
    "users": '<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    "clipboard": '<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="8" height="4" x="8" y="2" rx="1" ry="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="m9 14 2 2 4-4"/></svg>',
    "tag": '<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2H2v10l9.29 9.29c.94.94 2.48.94 3.42 0l6.58-6.58c.94-.94.94-2.48 0-3.42L12 2Z"/><circle cx="7" cy="7" r=".5" fill="{color}"/></svg>',
    "alert": '<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>',
    "check": '<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>',
    "plus": '<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>',
    "user-plus": '<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><line x1="19" y1="8" x2="19" y2="14"/><line x1="22" y1="11" x2="16" y2="11"/></svg>',
    "arrow-up-right": '<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="7" y1="17" x2="17" y2="7"/><polyline points="7 7 17 7 17 17"/></svg>',
    "arrow-down-left": '<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="17" y1="7" x2="7" y2="17"/><polyline points="17 17 7 17 7 7"/></svg>',
    "chart": '<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>',
    "refresh": '<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a9 9 0 0 0-9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/><path d="M3 12a9 9 0 0 0 9 9 9.75 9.75 0 0 0 6.74-2.74L21 16"/><path d="M16 21h5v-5"/></svg>',
    "database": '<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></svg>',
    "shield": '<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
    "user": '<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>',
    "info": '<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>',
    "download": '<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>'
}


def get_svg_icon(name: str, size: int = 18, color: str = "#477F7A") -> str:
    """Returns clean inline SVG markup for a requested outline icon."""
    template = SVG_ICONS.get(name, SVG_ICONS["book"])
    return template.format(size=size, color=color)


def inject_custom_css():
    """Injects responsive, modern glassmorphic CSS with premium cool-warm balanced palette."""
    custom_css = """
    <style>
    /* Google Fonts: Plus Jakarta Sans for UI & JetBrains Mono for Data */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    :root {
        /* Cool-Warm Palette Variables */
        --warm-ivory: #F6F1E9;
        --soft-sand: #E9DED0;
        --muted-teal: #477F7A;
        --muted-teal-hover: #3B6965;
        --terracotta: #C47C60;
        --terracotta-hover: #B06B52;
        --dusty-blue: #6689A5;
        --deep-slate: #334155;
        --soft-sage: #A3B7A3;
        --muted-copper: #B87355;
        --charcoal: #292D2C;
        --warm-grey: #77736D;
        --white: #FFFFFF;
        --border-clean: #E2D9CC;
        --border-subtle: rgba(41, 45, 44, 0.08);
        --glass-bg: rgba(255, 255, 255, 0.90);
    }

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #292D2C;
    }

    /* Main background: Warm Ivory */
    .stApp {
        background-color: #F6F1E9;
        background-image: 
            radial-gradient(rgba(41, 45, 44, 0.035) 1px, transparent 1px);
        background-size: 24px 24px;
        background-attachment: fixed;
    }

    /* Main Container Spacing */
    .main .block-container {
        padding-top: 1rem;
        padding-bottom: 3rem;
        max-width: 1320px;
        animation: pageFadeIn 0.25s cubic-bezier(0.16, 1, 0.3, 1);
    }

    @keyframes pageFadeIn {
        from {
            opacity: 0;
            transform: translateY(3px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    /* Hide standard sidebar */
    [data-testid="stSidebar"] {
        display: none !important;
    }

    /* Horizontal Top Navigation Bar Container */
    .top-nav-wrapper {
        position: sticky;
        top: 0;
        z-index: 999;
        background: #FFFFFF;
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        border: 1px solid #E2D9CC;
        border-bottom: 2px solid #E9DED0;
        padding: 0.65rem 1.25rem;
        margin-bottom: 1.5rem;
        border-radius: 14px;
        box-shadow: 0 2px 10px rgba(41, 45, 44, 0.03);
    }

    /* Navigation Segmented Control Styling */
    [data-testid="stSegmentedControl"] {
        display: flex !important;
        justify-content: center !important;
        gap: 6px !important;
        background: #E9DED0 !important;
        padding: 4px !important;
        border-radius: 10px !important;
        border: 1px solid #E2D9CC !important;
    }

    [data-testid="stSegmentedControl"] button {
        border-radius: 8px !important;
        border: none !important;
        font-weight: 600 !important;
        font-size: 0.88rem !important;
        padding: 0.4rem 0.95rem !important;
        color: #77736D !important;
        background: transparent !important;
        box-shadow: none !important;
        transition: all 0.18s ease !important;
    }

    [data-testid="stSegmentedControl"] button:hover {
        color: #292D2C !important;
        background: rgba(255, 255, 255, 0.7) !important;
    }

    [data-testid="stSegmentedControl"] button[aria-checked="true"],
    [data-testid="stSegmentedControl"] button[data-checked="true"] {
        background-color: #477F7A !important;
        color: #FFFFFF !important;
        box-shadow: 0 2px 6px rgba(71, 127, 122, 0.25) !important;
    }

    /* Page Header Presentation */
    .page-header-box {
        background: #FFFFFF;
        border: 1px solid #E2D9CC;
        border-radius: 14px;
        padding: 1.3rem 1.8rem;
        margin-bottom: 1.4rem;
        box-shadow: 0 2px 8px rgba(41, 45, 44, 0.03);
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.8rem;
    }

    .page-header-title {
        color: #292D2C;
        font-size: 1.65rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        margin: 0;
    }

    .page-header-subtitle {
        color: #77736D;
        font-size: 0.92rem;
        margin-top: 0.2rem;
        margin-bottom: 0;
        font-weight: 400;
    }

    /* KPI Cards (Clean White with subtle colored outline accent) */
    .kpi-card-saas {
        background: #FFFFFF;
        border: 1px solid #E2D9CC;
        border-radius: 14px;
        padding: 1.25rem 1.3rem;
        box-shadow: 0 2px 8px rgba(41, 45, 44, 0.03);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }

    .kpi-card-saas:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(41, 45, 44, 0.06);
    }

    .kpi-top-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.45rem;
    }

    .kpi-label {
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #77736D;
    }

    .kpi-icon-pill {
        width: 34px;
        height: 34px;
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
    }

    /* Icon color roles with soft background accents */
    .icon-teal { background: rgba(71, 127, 122, 0.12); color: #477F7A; }
    .icon-terracotta { background: rgba(196, 124, 96, 0.14); color: #C47C60; }
    .icon-slate { background: rgba(51, 65, 85, 0.10); color: #334155; }
    .icon-blue { background: rgba(102, 137, 165, 0.14); color: #6689A5; }
    .icon-sage { background: rgba(163, 183, 163, 0.22); color: #436543; }
    .icon-copper { background: rgba(184, 115, 85, 0.14); color: #B87355; }
    .icon-amber { background: rgba(184, 115, 85, 0.14); color: #B87355; }
    .icon-green { background: rgba(163, 183, 163, 0.22); color: #386641; }
    .icon-red { background: rgba(186, 60, 42, 0.12); color: #BA3C2A; }

    .kpi-num {
        font-size: 2rem;
        font-weight: 800;
        color: #292D2C;
        line-height: 1.1;
        letter-spacing: -0.02em;
        margin-bottom: 0.25rem;
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    .kpi-sub {
        font-size: 0.8rem;
        color: #77736D;
        display: flex;
        align-items: center;
        gap: 0.35rem;
    }

    /* Quick Operations Card Design */
    .quick-op-card {
        background: #FFFFFF;
        border: 1px solid #E2D9CC;
        border-radius: 12px;
        padding: 1.1rem;
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        box-shadow: 0 2px 6px rgba(41, 45, 44, 0.03);
        transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    }

    .quick-op-card:hover {
        transform: translateY(-2px);
        border-color: #477F7A;
        box-shadow: 0 6px 14px rgba(71, 127, 122, 0.08);
    }

    .quick-op-header {
        display: flex;
        align-items: center;
        gap: 0.65rem;
        margin-bottom: 0.4rem;
    }

    .quick-op-title {
        font-weight: 700;
        font-size: 0.95rem;
        color: #292D2C;
    }

    .quick-op-desc {
        font-size: 0.8rem;
        color: #77736D;
        line-height: 1.4;
        margin-bottom: 0.8rem;
        min-height: 2.2rem;
    }

    /* Badges & Pills (Emoji-Free) */
    .badge-pill {
        display: inline-block;
        padding: 0.2rem 0.6rem;
        font-size: 0.72rem;
        font-weight: 600;
        border-radius: 9999px;
        text-transform: capitalize;
    }

    .badge-teal { background: rgba(71, 127, 122, 0.12); color: #477F7A; }
    .badge-terracotta { background: rgba(196, 124, 96, 0.14); color: #C47C60; }
    .badge-slate { background: rgba(51, 65, 85, 0.10); color: #334155; }
    .badge-blue { background: rgba(102, 137, 165, 0.14); color: #6689A5; }
    .badge-sage { background: rgba(163, 183, 163, 0.22); color: #386641; }
    .badge-copper { background: rgba(184, 115, 85, 0.14); color: #B87355; }
    .badge-red { background: rgba(186, 60, 42, 0.12); color: #BA3C2A; }

    /* Button Styling (Muted Teal Primary) */
    .stButton > button {
        background-color: #477F7A !important;
        color: #FFFFFF !important;
        border: 1px solid #477F7A !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        padding: 0.45rem 1rem !important;
        transition: all 0.18s ease !important;
        box-shadow: 0 1px 3px rgba(71, 127, 122, 0.2) !important;
    }

    .stButton > button:hover {
        background-color: #3B6965 !important;
        border-color: #3B6965 !important;
        transform: translateY(-1px) !important;
        box-shadow: 0 4px 8px rgba(71, 127, 122, 0.25) !important;
    }

    .stButton > button:active {
        transform: translateY(0) !important;
    }

    /* Form Inputs and Select Boxes */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div > div,
    .stDateInput > div > div > input,
    .stTextArea > div > div > textarea {
        background-color: #FFFFFF !important;
        border: 1px solid #E2D9CC !important;
        border-radius: 8px !important;
        color: #292D2C !important;
        font-size: 0.9rem !important;
        transition: border-color 0.18s ease, box-shadow 0.18s ease !important;
    }

    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus,
    .stDateInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #477F7A !important;
        outline: none !important;
        box-shadow: 0 0 0 2px rgba(71, 127, 122, 0.15) !important;
    }

    /* Streamlit Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background-color: #E9DED0;
        padding: 4px;
        border-radius: 10px;
        border: 1px solid #E2D9CC;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 7px;
        padding: 0.4rem 0.9rem;
        font-weight: 600;
        font-size: 0.88rem;
        color: #77736D;
        border: none !important;
        transition: all 0.18s ease;
    }

    .stTabs [aria-selected="true"] {
        background-color: #FFFFFF !important;
        color: #292D2C !important;
        box-shadow: 0 2px 6px rgba(41, 45, 44, 0.05);
    }

    /* Dataframe Clean Border */
    [data-testid="stDataFrame"] {
        border: 1px solid #E2D9CC;
        border-radius: 10px;
        overflow: hidden;
        background: #FFFFFF;
    }

    /* Minimalist Footer */
    .saas-footer {
        margin-top: 3rem;
        padding-top: 1.2rem;
        border-top: 1px solid #E2D9CC;
        display: flex;
        justify-content: space-between;
        align-items: center;
        color: #77736D;
        font-size: 0.82rem;
    }

    /* Respect reduced motion */
    @media (prefers-reduced-motion: reduce) {
        *, ::before, ::after {
            animation-duration: 0.01ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: 0.01ms !important;
            scroll-behavior: auto !important;
        }
    }

    /* Hide default streamlit decorations */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    </style>
    """
    st.markdown(custom_css, unsafe_allow_html=True)


def add_serial_number(df: pd.DataFrame, col_name: str = "S.No.") -> pd.DataFrame:
    """
    Adds a separate sequential serial number (1, 2, 3...) as the first column.
    Ensures sequential numbering reflects the current filtered/sorted view.
    Does not replace original database IDs.
    """
    if df is None or df.empty:
        return df
    df_copy = df.copy()
    if col_name in df_copy.columns:
        df_copy = df_copy.drop(columns=[col_name])
    df_copy.insert(0, col_name, range(1, len(df_copy) + 1))
    return df_copy


def render_header(title: str, subtitle: str, badge: Optional[str] = None):
    """Renders clean, cool-warm themed page banner without emojis."""
    badge_markup = f'<span class="badge-pill badge-teal">{badge}</span>' if badge else ""
    st.markdown(f"""
        <div class="page-header-box">
            <div>
                <h1 class="page-header-title">{title}</h1>
                <p class="page-header-subtitle">{subtitle}</p>
            </div>
            <div>
                {badge_markup}
            </div>
        </div>
    """, unsafe_allow_html=True)


def render_kpi_card(col, title: str, value: Any, subtitle: str, icon_name: str = "book", theme_role: str = "teal"):
    """
    Renders an elegant SaaS KPI card with clean outline SVG icons.
    theme_role: teal | terracotta | slate | blue | sage | copper | amber | green | red
    """
    icon_colors = {
        "teal": "#477F7A",
        "terracotta": "#C47C60",
        "slate": "#334155",
        "blue": "#6689A5",
        "sage": "#386641",
        "copper": "#B87355",
        "amber": "#B87355",
        "green": "#386641",
        "red": "#BA3C2A"
    }
    svg_color = icon_colors.get(theme_role, "#477F7A")
    svg_markup = get_svg_icon(icon_name, size=18, color=svg_color)

    with col:
        st.markdown(f"""
            <div class="kpi-card-saas">
                <div>
                    <div class="kpi-top-row">
                        <span class="kpi-label">{title}</span>
                        <div class="kpi-icon-pill icon-{theme_role}">{svg_markup}</div>
                    </div>
                    <div class="kpi-num">{value:,}</div>
                </div>
                <div class="kpi-sub">
                    <span>{subtitle}</span>
                </div>
            </div>
        """, unsafe_allow_html=True)


def render_sql_traceability(title: str, sql_query: str, explanation: Optional[str] = None):
    """
    Renders an expandable SQL traceability component with clean styling and query syntax highlighting (no emojis).
    """
    with st.expander(f"SQL Traceability: {title}", expanded=False):
        if explanation:
            st.caption(explanation)
        st.code(sql_query.strip(), language="sql")


def get_plotly_layout(height: int = 300, title: Optional[str] = None) -> Dict[str, Any]:
    """Returns a unified Plotly layout matching the cool-warm SaaS aesthetic."""
    return dict(
        title=dict(
            text=f"<b>{title}</b>" if title else "",
            font=dict(family="Plus Jakarta Sans, sans-serif", size=13, color="#292D2C"),
            x=0.02,
            y=0.96
        ) if title else None,
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, sans-serif", size=12, color="#292D2C"),
        margin=dict(l=15, r=15, t=30 if title else 15, b=20),
        xaxis=dict(
            showgrid=True,
            gridcolor="rgba(119, 115, 109, 0.14)",
            tickfont=dict(color="#77736D", size=11),
            title_font=dict(color="#77736D", size=11),
            zeroline=False
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="rgba(119, 115, 109, 0.14)",
            tickfont=dict(color="#77736D", size=11),
            title_font=dict(color="#77736D", size=11),
            zeroline=False
        ),
        legend=dict(
            font=dict(color="#77736D", size=11),
            orientation="h",
            yanchor="bottom",
            y=-0.22,
            xanchor="center",
            x=0.5
        )
    )


# Unified Plotly Palette: Muted Teal, Terracotta, Dusty Blue, Muted Copper, Soft Sage, Deep Slate
PLOTLY_COLOR_SCALE = ["#477F7A", "#C47C60", "#6689A5", "#B87355", "#A3B7A3", "#334155"]

__all__ = [
    "inject_custom_css",
    "get_svg_icon",
    "add_serial_number",
    "render_header",
    "render_kpi_card",
    "render_sql_traceability",
    "get_plotly_layout",
    "PLOTLY_COLOR_SCALE",
]
