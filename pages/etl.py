"""
ETL & Data Quality Module View - Library Management Analytics System.
Extract, Transform, and Load pipeline with anomaly detection, rejection logging, and exportable artifacts.
"""

import streamlit as st
import pandas as pd
import json
from datetime import datetime
from config import DATA_DIR
import database
from utils.data_cleaning import ETLPipeline
from utils.ui_components import render_header, add_serial_number


def show():
    render_header(
        title="ETL & Data Quality",
        subtitle="Automated extraction, strict schema transformation, and persistent rejection audit logs."
    )

    tab_run, tab_rejections, tab_schema_rules = st.tabs([
        "Run Pipeline",
        "Rejection Audit Log",
        "Quality Rules"
    ])

    # =========================================================
    # TAB 1: RUN ETL PIPELINE
    # =========================================================
    with tab_run:
        source_mode = st.radio(
            "Extraction Source:",
            options=[
                "Standard Datasets (data/books.csv, members.csv, transactions.csv)",
                "Anomaly Test Dataset (Deliberately flawed records to test rejection engine)",
                "Custom File Upload"
            ],
            index=0
        )

        books_df_raw = None
        members_df_raw = None
        trans_df_raw = None

        if "Standard" in source_mode:
            books_path = DATA_DIR / "books.csv"
            members_path = DATA_DIR / "members.csv"
            trans_path = DATA_DIR / "transactions.csv"

            if books_path.exists() and members_path.exists() and trans_path.exists():
                books_df_raw = pd.read_csv(books_path)
                members_df_raw = pd.read_csv(members_path)
                trans_df_raw = pd.read_csv(trans_path)
                st.caption(f"Loaded: **{len(books_df_raw)}** books, **{len(members_df_raw)}** members, **{len(trans_df_raw)}** transactions.")
            else:
                st.warning("Sample CSV files missing. Use 'Reload Demo Data' on the Dashboard.")

        elif "Anomaly" in source_mode:
            anomaly_path = DATA_DIR / "dirty_test_records.csv"
            if anomaly_path.exists():
                books_df_raw = pd.read_csv(anomaly_path)
                st.caption(f"Loaded **{len(books_df_raw)}** flawed test records (invalid ISBN, duplicate ISBN, negative copies, invalid year, null title).")
            else:
                st.warning("Anomaly test file not found.")

        else:
            col_u1, col_u2, col_u3 = st.columns(3)
            with col_u1:
                up_books = st.file_uploader("Upload Books CSV", type=["csv"], key="etl_up_books")
                if up_books:
                    books_df_raw = pd.read_csv(up_books)
            with col_u2:
                up_members = st.file_uploader("Upload Members CSV", type=["csv"], key="etl_up_members")
                if up_members:
                    members_df_raw = pd.read_csv(up_members)
            with col_u3:
                up_trans = st.file_uploader("Upload Transactions CSV", type=["csv"], key="etl_up_trans")
                if up_trans:
                    trans_df_raw = pd.read_csv(up_trans)

        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)

        if st.button("Execute ETL Pipeline", type="primary", use_container_width=True):
            if books_df_raw is None and members_df_raw is None and trans_df_raw is None:
                st.error("Please provide at least one dataset to process.")
            else:
                with st.spinner("Processing ETL pipeline..."):
                    pipeline = ETLPipeline()

                    if books_df_raw is not None:
                        pipeline.transform_books(books_df_raw, "books.csv")
                    if members_df_raw is not None:
                        pipeline.transform_members(members_df_raw, "members.csv")
                    if trans_df_raw is not None:
                        pipeline.transform_transactions(trans_df_raw, "transactions.csv")

                    load_success, load_msg = pipeline.load_to_database()

                    st.session_state["last_etl_summary"] = pipeline.get_summary_report()
                    st.session_state["last_clean_books"] = pipeline.cleaned_books
                    st.session_state["last_clean_members"] = pipeline.cleaned_members
                    st.session_state["last_clean_trans"] = pipeline.cleaned_transactions

                    if load_success:
                        st.success(f"ETL Execution Finished: {load_msg}")
                    else:
                        st.warning(f"ETL completed with warning: {load_msg}")

        # Summary Metrics
        if "last_etl_summary" in st.session_state:
            summary = st.session_state["last_etl_summary"]

            st.markdown("<div style='height: 1.2rem;'></div>", unsafe_allow_html=True)
            st.markdown("""
                <div style="font-weight: 700; color: #292C2B; font-size: 1.05rem; margin-bottom: 0.5rem;">
                    Pipeline Execution Results
                </div>
            """, unsafe_allow_html=True)

            m1, m2, m3 = st.columns(3)
            with m1:
                st.markdown(f"""
                    <div style="background: rgba(255, 255, 255, 0.90); border: 1px solid #E2E8F0; border-radius: 12px; padding: 1rem; box-shadow: 0 2px 8px rgba(51, 65, 85, 0.04);">
                        <div style="font-size: 0.78rem; text-transform: uppercase; color: #64748B; font-weight: 600;">Extracted</div>
                        <div style="font-size: 1.8rem; font-weight: 800; color: #1E293B; margin-top: 0.2rem;">{summary['total_extracted']:,}</div>
                    </div>
                """, unsafe_allow_html=True)
            with m2:
                st.markdown(f"""
                    <div style="background: rgba(255, 255, 255, 0.90); border: 1px solid #E2E8F0; border-radius: 12px; padding: 1rem; box-shadow: 0 2px 8px rgba(51, 65, 85, 0.04);">
                        <div style="font-size: 0.78rem; text-transform: uppercase; color: #64748B; font-weight: 600;">Cleaned & Loaded</div>
                        <div style="font-size: 1.8rem; font-weight: 800; color: #10B981; margin-top: 0.2rem;">{summary['total_processed']:,}</div>
                    </div>
                """, unsafe_allow_html=True)
            with m3:
                st.markdown(f"""
                    <div style="background: rgba(255, 255, 255, 0.90); border: 1px solid #E2E8F0; border-radius: 12px; padding: 1rem; box-shadow: 0 2px 8px rgba(51, 65, 85, 0.04);">
                        <div style="font-size: 0.78rem; text-transform: uppercase; color: #64748B; font-weight: 600;">Rejected Anomalies</div>
                        <div style="font-size: 1.8rem; font-weight: 800; color: #EF4444; margin-top: 0.2rem;">{summary['total_rejected']:,}</div>
                    </div>
                """, unsafe_allow_html=True)

            st.markdown("<div style='height: 0.8rem;'></div>", unsafe_allow_html=True)
            stats_rows = []
            for tbl, data in summary["table_stats"].items():
                stats_rows.append({
                    "Dataset": tbl.capitalize(),
                    "Extracted": data["extracted"],
                    "Cleaned": data["processed"],
                    "Rejected": data["rejected"],
                    "Duplicates": data["duplicates"],
                    "Missing Fields": data["missing"],
                    "Invalid Format": data["invalid"]
                })
            stats_df_numbered = add_serial_number(pd.DataFrame(stats_rows))
            st.dataframe(stats_df_numbered, use_container_width=True, hide_index=True)

            # Downloads
            st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
            d1, d2, d3 = st.columns(3)
            with d1:
                if st.session_state.get("last_clean_books"):
                    df_cb = add_serial_number(pd.DataFrame(st.session_state["last_clean_books"]))
                    st.download_button(
                        label="Cleaned Books CSV",
                        data=df_cb.to_csv(index=False).encode('utf-8'),
                        file_name="cleaned_books.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
            with d2:
                if summary["rejections"]:
                    df_rej = add_serial_number(pd.DataFrame(summary["rejections"]))
                    st.download_button(
                        label="Rejected Records CSV",
                        data=df_rej.to_csv(index=False).encode('utf-8'),
                        file_name="etl_rejected_records.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
                else:
                    st.caption("Zero rejections in this batch.")
            with d3:
                report_text = f"""LIBRARY MANAGEMENT ANALYTICS - ETL AUDIT REPORT
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Total Extracted: {summary['total_extracted']}
Cleaned & Loaded: {summary['total_processed']}
Total Rejected: {summary['total_rejected']}

QUALITY BREAKDOWN:
{json.dumps(summary['table_stats'], indent=2)}

REJECTION LOG ENTRIES:
{json.dumps(summary['rejections'], indent=2)}
"""
                st.download_button(
                    label="Download Audit Report",
                    data=report_text.encode('utf-8'),
                    file_name="etl_audit_summary.txt",
                    mime="text/plain",
                    use_container_width=True
                )

    # =========================================================
    # TAB 2: REJECTION AUDIT LOG
    # =========================================================
    with tab_rejections:
        logs_df = database.get_etl_logs()
        c_l1, c_l2 = st.columns([3, 1])
        with c_l1:
            st.caption(f"Total logged anomalies: **{len(logs_df)}** (Stored persistently in SQLite `ETL_Log`, numbered sequentially)")
        with c_l2:
            if st.button("Clear Audit Log", use_container_width=True):
                database.clear_etl_logs()
                st.success("Rejection log cleared.")
                st.rerun()

        if not logs_df.empty:
            display_logs = logs_df[["log_id", "source_file", "record_id", "rejection_reason", "original_data", "processed_at"]]
            display_logs_numbered = add_serial_number(display_logs)
            st.dataframe(
                display_logs_numbered,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "S.No.": st.column_config.NumberColumn("S.No.", width="small"),
                    "log_id": st.column_config.NumberColumn("Log ID", width="small"),
                    "source_file": st.column_config.TextColumn("Source", width="small"),
                    "record_id": st.column_config.TextColumn("Record ID", width="small"),
                    "rejection_reason": st.column_config.TextColumn("Rejection Reason", width="medium"),
                    "original_data": st.column_config.TextColumn("Raw Payload", width="large"),
                    "processed_at": st.column_config.TextColumn("Timestamp", width="small"),
                }
            )
            csv_logs = display_logs_numbered.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="Export Full Rejection Log CSV",
                data=csv_logs,
                file_name="library_etl_rejection_log.csv",
                mime="text/csv"
            )
        else:
            st.info("No records are currently logged in the rejection audit table.")

    # =========================================================
    # TAB 3: QUALITY RULES
    # =========================================================
    with tab_schema_rules:
        st.markdown("""
        | Entity | Applied Quality Validations | Action on Failure |
        | :--- | :--- | :--- |
        | **Books** | • ISBN-10 / ISBN-13 format validation<br>• Duplicate ISBN prevention against file and database<br>• Required fields: Title, Author, Publisher<br>• Realistic publication year (1500 to current+1)<br>• Total copies >= 1<br>• 0 <= Available copies <= Total copies | Row discarded and recorded in `ETL_Log` with precise error description |
        | **Members** | • RFC-compliant email syntax validation<br>• Duplicate email check against file and database<br>• Phone length >= 7 digits<br>• Standardized YYYY-MM-DD date parsing<br>• Status restricted to: `Active`, `Suspended`, `Inactive` | Row recorded in `ETL_Log` and omitted from insertion |
        | **Transactions** | • Foreign key referential integrity for Book ID and Member ID<br>• Chronological check: Return Date >= Issue Date<br>• Duplicate active loan prevention | Row recorded in `ETL_Log` and omitted from database |
        """)
