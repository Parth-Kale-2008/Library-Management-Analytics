"""
Books Management View - Library Management Analytics System.
Clean, modern inventory interface with search, filters, full CRUD operations,
working sub-navigation, and sequential row numbering (S.No.).
"""

import streamlit as st
import pandas as pd
from datetime import datetime
import database
from utils.ui_components import render_header, add_serial_number
from config import BOOK_CATEGORIES, ROLE_ADMIN


def show():
    user = st.session_state.get("user", {})
    is_admin = user.get("role") == ROLE_ADMIN

    render_header(
        title="Book Inventory",
        subtitle="Catalog records, physical volumes, and real-time availability."
    )

    tab_options = ["Catalog Directory", "Add Book", "Edit Record", "Delete Book"]
    target_tab = st.session_state.pop("books_target_tab", None)
    if "books_active_tab" not in st.session_state:
        st.session_state["books_active_tab"] = "Catalog Directory"
    if target_tab in tab_options:
        st.session_state["books_active_tab"] = target_tab

    chosen_tab = st.segmented_control(
        "Book Views",
        options=tab_options,
        default=st.session_state["books_active_tab"],
        label_visibility="collapsed",
        key="books_view_segmented"
    )
    if chosen_tab:
        st.session_state["books_active_tab"] = chosen_tab

    active_view = st.session_state["books_active_tab"]

    # =========================================================
    # TAB 1: BROWSE & SEARCH CATALOG
    # =========================================================
    if active_view == "Catalog Directory":
        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        col_s1, col_s2, col_s3, col_s4 = st.columns([2.5, 1.5, 0.8, 0.8])

        with col_s1:
            search_query = st.text_input(
                "Search catalog",
                placeholder="Search by title, author, ISBN, publisher...",
                label_visibility="collapsed"
            )

        with col_s2:
            cat_options = ["All Categories"] + BOOK_CATEGORIES
            selected_category = st.selectbox(
                "Category filter",
                options=cat_options,
                label_visibility="collapsed"
            )

        with col_s3:
            if st.button("Refresh", key="btn_refresh_books", use_container_width=True):
                st.toast("Catalog records reloaded.")
                st.rerun()

        with col_s4:
            if st.button("Add Book", key="btn_switch_add_book", use_container_width=True):
                st.session_state["books_active_tab"] = "Add Book"
                st.rerun()

        # Query books
        books_df = database.get_all_books(
            search=search_query if search_query else None,
            category=selected_category if selected_category != "All Categories" else None
        )

        st.caption(f"Showing **{len(books_df)}** registered titles in collection (Numbered sequentially)")

        if not books_df.empty:
            # Sequential S.No. calculation based on visible records
            books_df_numbered = add_serial_number(books_df)

            st.dataframe(
                books_df_numbered,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "S.No.": st.column_config.NumberColumn("S.No.", width="small"),
                    "book_id": st.column_config.NumberColumn("Book ID", width="small"),
                    "isbn": st.column_config.TextColumn("ISBN", width="medium"),
                    "title": st.column_config.TextColumn("Title", width="large"),
                    "author": st.column_config.TextColumn("Author", width="medium"),
                    "category": st.column_config.TextColumn("Category", width="small"),
                    "publisher": st.column_config.TextColumn("Publisher", width="medium"),
                    "publication_year": st.column_config.NumberColumn("Year", format="%d", width="small"),
                    "total_copies": st.column_config.NumberColumn("Total", width="small"),
                    "available_copies": st.column_config.NumberColumn("Available", width="small"),
                    "borrowed_copies": st.column_config.NumberColumn("Borrowed", width="small"),
                }
            )

            col_exp1, col_exp2 = st.columns([1.5, 4])
            with col_exp1:
                csv_data = books_df_numbered.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="Export Catalog CSV",
                    data=csv_data,
                    file_name="library_books_catalog.csv",
                    mime="text/csv",
                    use_container_width=True
                )
        else:
            st.info("No books match the selected search criteria.")

    # =========================================================
    # TAB 2: ADD BOOK
    # =========================================================
    elif active_view == "Add Book":
        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        st.markdown("""
            <div style="font-weight: 600; color: #292D2C; font-size: 1.05rem; margin-bottom: 0.5rem;">
                Register New Book Title
            </div>
        """, unsafe_allow_html=True)

        with st.form("add_book_form", clear_on_submit=True):
            col_b1, col_b2 = st.columns(2)

            with col_b1:
                new_title = st.text_input("Title *", placeholder="Book title")
                new_author = st.text_input("Author(s) *", placeholder="Primary author(s)")
                new_isbn = st.text_input("ISBN *", placeholder="10 or 13-digit ISBN")
                new_category = st.selectbox("Category *", options=BOOK_CATEGORIES)

            with col_b2:
                new_publisher = st.text_input("Publisher *", placeholder="Publishing house")
                new_year = st.number_input("Publication Year *", min_value=1800, max_value=datetime.now().year + 1, value=2023, step=1)
                new_copies = st.number_input("Total Physical Copies *", min_value=1, max_value=500, value=5, step=1)

            st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
            col_btn1, col_btn2 = st.columns([1, 1])
            with col_btn1:
                submit_add = st.form_submit_button("Save Book Record", type="primary", use_container_width=True)

            if submit_add:
                if not new_title.strip() or not new_author.strip() or not new_isbn.strip() or not new_publisher.strip():
                    st.error("Please fill in all required fields marked with *.")
                else:
                    success, message = database.add_book(
                        isbn=new_isbn,
                        title=new_title,
                        author=new_author,
                        category=new_category,
                        publisher=new_publisher,
                        publication_year=int(new_year),
                        total_copies=int(new_copies)
                    )
                    if success:
                        st.success(message)
                        st.session_state["books_active_tab"] = "Catalog Directory"
                        st.rerun()
                    else:
                        st.error(message)

    # =========================================================
    # TAB 3: EDIT BOOK
    # =========================================================
    elif active_view == "Edit Record":
        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        all_books_raw = database.fetch_all("SELECT book_id, isbn, title, author, category, publisher, publication_year, total_copies, available_copies FROM Books ORDER BY title ASC")

        if not all_books_raw:
            st.info("No books found in catalog.")
        else:
            book_choices = {f"#{b['book_id']} - {b['title']} ({b['isbn']})": b for b in all_books_raw}
            selected_choice = st.selectbox("Select Book to Edit", options=list(book_choices.keys()), key="edit_book_sel")
            book_to_edit = book_choices[selected_choice]

            with st.form("edit_book_form"):
                col_e1, col_e2 = st.columns(2)
                with col_e1:
                    edit_title = st.text_input("Title", value=book_to_edit["title"])
                    edit_author = st.text_input("Author(s)", value=book_to_edit["author"])
                    edit_isbn = st.text_input("ISBN", value=book_to_edit["isbn"])
                    cat_idx = BOOK_CATEGORIES.index(book_to_edit["category"]) if book_to_edit["category"] in BOOK_CATEGORIES else 0
                    edit_category = st.selectbox("Category", options=BOOK_CATEGORIES, index=cat_idx)

                with col_e2:
                    edit_publisher = st.text_input("Publisher", value=book_to_edit["publisher"])
                    edit_year = st.number_input("Year", min_value=1800, max_value=datetime.now().year + 1, value=int(book_to_edit["publication_year"]))
                    edit_copies = st.number_input("Total Copies", min_value=1, max_value=500, value=int(book_to_edit["total_copies"]))
                    currently_borrowed = book_to_edit["total_copies"] - book_to_edit["available_copies"]
                    st.caption(f"Currently Borrowed: **{currently_borrowed}** | Projected Available: **{max(0, edit_copies - currently_borrowed)}**")

                st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
                col_eb1, col_eb2 = st.columns([1, 1])
                with col_eb1:
                    submit_edit = st.form_submit_button("Update Record", type="primary", use_container_width=True)

                if submit_edit:
                    success, message = database.update_book(
                        book_id=book_to_edit["book_id"],
                        isbn=edit_isbn,
                        title=edit_title,
                        author=edit_author,
                        category=edit_category,
                        publisher=edit_publisher,
                        publication_year=int(edit_year),
                        total_copies=int(edit_copies)
                    )
                    if success:
                        st.success(message)
                        st.session_state["books_active_tab"] = "Catalog Directory"
                        st.rerun()
                    else:
                        st.error(message)

    # =========================================================
    # TAB 4: DELETE BOOK
    # =========================================================
    elif active_view == "Delete Book":
        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        if not is_admin:
            st.warning("Book removal is restricted to Administrators.")

        all_books_raw = database.fetch_all("SELECT book_id, isbn, title, total_copies, available_copies FROM Books ORDER BY title ASC")
        if not all_books_raw:
            st.info("No books in catalog.")
        else:
            del_choices = {f"#{b['book_id']} - {b['title']} ({b['isbn']})": b for b in all_books_raw}
            chosen_del = st.selectbox("Select Book to Delete", options=list(del_choices.keys()), key="del_book_select")
            book_del = del_choices[chosen_del]
            active_loans = book_del["total_copies"] - book_del["available_copies"]

            st.markdown(f"""
                <div style="background: rgba(186, 60, 42, 0.08); border: 1px solid rgba(186, 60, 42, 0.25); padding: 1.1rem; border-radius: 12px; margin: 1rem 0;">
                    <div style="font-weight: 600; color: #BA3C2A; margin-bottom: 0.25rem;">Confirm Book Removal</div>
                    <div style="color: #292D2C; font-size: 0.92rem;">Permanently remove <b>{book_del['title']}</b> (Book ID: {book_del['book_id']})?</div>
                    <div style="color: #77736D; font-size: 0.82rem; margin-top: 0.25rem;">Active loans: <b>{active_loans}</b>. (Deletion is safely blocked by database integrity rules if active copies remain on loan).</div>
                </div>
            """, unsafe_allow_html=True)

            confirm_check = st.checkbox(f"I confirm permanent deletion of book #{book_del['book_id']}", key="chk_confirm_del_book")
            col_db1, col_db2 = st.columns([1, 3])
            with col_db1:
                if st.button("Delete Book", type="primary", disabled=not confirm_check or not is_admin, key="btn_exec_del_book", use_container_width=True):
                    success, msg = database.delete_book(book_del["book_id"])
                    if success:
                        st.success(msg)
                        st.session_state["books_active_tab"] = "Catalog Directory"
                        st.rerun()
                    else:
                        st.error(msg)
