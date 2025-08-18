# dashboard_sqlite.py
"""
Streamlit + SQLite construction dashboard
Features:
 - Projects, Employees, Business Costs, Time Entries stored in SQLite
 - Editable tables using Streamlit data editor
 - Add / Edit / Delete operations persisted to DB
 - Payroll summaries and project profit analytics
"""

import os
import sqlite3
from datetime import date, datetime, timedelta
import pandas as pd
import streamlit as st
import pytz


# -----------------------
# Config
# -----------------------
st.set_page_config(page_title="Nunez Dashboard (SQLite)", layout="wide")
DB_PATH = "nunez_dashboard.db"


# -----------------------
# DB: helpers & init
# -----------------------
def get_conn():
    """Return a sqlite3 connection (row as dict)"""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(conn):
    """Create tables if they don't exist"""
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project TEXT,
        status TEXT,
        deadline TEXT,
        cost REAL DEFAULT 0.0,
        revenue REAL DEFAULT 0.0
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS employees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        hourly_rate REAL DEFAULT 0.0
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS business_costs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category TEXT,
        description TEXT,
        amount REAL DEFAULT 0.0,
        date TEXT
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS time_entries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        employee TEXT,
        hours REAL DEFAULT 0.0
    )
    """)
    conn.commit()

# -----------------------
# CRUD helpers
# -----------------------
def df_from_query(conn, query, params=()):
    """Run query and return pandas DataFrame"""
    return pd.read_sql_query(query, conn, params=params)

def upsert_table(conn, table_name, df, key_col="id"):
    """
    Persist edits from a DataFrame to the DB.
    Logic:
     - For each row in df:
       - if key_col exists and not null -> UPDATE row by id
       - else -> INSERT new row
    """
    cur = conn.cursor()
    cols = [c for c in df.columns if c != key_col]
    for _, row in df.iterrows():
        row_dict = row.to_dict()
        row_id = row_dict.get(key_col, None)
        # prepare values in order of cols
        vals = [row_dict.get(c, None) for c in cols]
        if row_id is None or (pd.isna(row_id)):
            # INSERT
            placeholders = ",".join("?" for _ in cols)
            cur.execute(f"INSERT INTO {table_name} ({','.join(cols)}) VALUES ({placeholders})", vals)
        else:
            # UPDATE
            set_clause = ",".join([f"{c}=?" for c in cols])
            cur.execute(f"UPDATE {table_name} SET {set_clause} WHERE {key_col} = ?", vals + [row_id])
    conn.commit()

def delete_rows(conn, table_name, ids):
    """Delete rows by id list"""
    if not ids:
        return
    cur = conn.cursor()
    placeholders = ",".join("?" for _ in ids)
    cur.execute(f"DELETE FROM {table_name} WHERE id IN ({placeholders})", ids)
    conn.commit()

# -----------------------
# App start
# -----------------------
conn = get_conn()
init_db(conn)

st.title("🏗️ Nunez Home Development — SQLite Dashboard")
# Get Pacific Time (Portland/Hood River = US/Pacific)
pacific = pytz.timezone("US/Pacific")
now_pnw = datetime.now(pacific)

# Show at the top of every page
st.sidebar.markdown(
    f"**Today (PNW):** {now_pnw.strftime('%A, %B %d, %Y — %I:%M %p')}"
)

menu = st.sidebar.selectbox("Navigate", ["Projects", "Employees", "Time Entries", "Business Costs", "Analytics", "Save / Backup"])

# -----------------------
# Projects Tab
# -----------------------
if menu == "Projects":
    st.header("Projects — add / edit / delete")
    projects_df = df_from_query(conn, "SELECT * FROM projects")

    st.write("**Edit projects inline**. After editing, click 'Save edits' to persist changes to the database.")
    # editable editor (data_editor fallback handled by Streamlit version)
    try:
        edited = st.data_editor(projects_df, num_rows="dynamic", key="projects_editor")
    except Exception:
        edited = st.experimental_data_editor(projects_df, num_rows="dynamic", key="projects_editor")

    if st.button("Save edits to Projects"):
        # convert blank id -> NaN to None
        edited["id"] = edited["id"].where(edited["id"].notnull(), None)
        upsert_table(conn, "projects", edited, key_col="id")
        st.success("Saved edits to Projects.")
        projects_df = df_from_query(conn, "SELECT * FROM projects")

    st.markdown("---")
    st.subheader("Add new project")
    with st.form("add_project_form"):
        p_name = st.text_input("Project name")
        p_status = st.selectbox("Status", ["Not Started", "In Progress", "Completed"])
        p_deadline = st.date_input("Deadline", value=date.today())
        p_cost = st.number_input("Cost ($)", min_value=0.0, value=0.0, step=100.0)
        p_revenue = st.number_input("Revenue ($)", min_value=0.0, value=0.0, step=100.0)
        add = st.form_submit_button("Add project")
        if add and p_name.strip():
            cur = conn.cursor()
            cur.execute("INSERT INTO projects (project, status, deadline, cost, revenue) VALUES (?, ?, ?, ?, ?)",
                        (p_name.strip(), p_status, p_deadline.strftime("%Y-%m-%d"), p_cost, p_revenue))
            conn.commit()
            st.success(f"Added project: {p_name.strip()}")
            projects_df = df_from_query(conn, "SELECT * FROM projects")

    st.markdown("### Delete projects")
    if not projects_df.empty:
        ids = list(projects_df["id"])
        to_delete = st.multiselect("Select project IDs to delete", ids)
        if st.button("Delete selected projects"):
            delete_rows(conn, "projects", to_delete)
            st.success(f"Deleted {len(to_delete)} project(s).")
            projects_df = df_from_query(conn, "SELECT * FROM projects")

    st.markdown("Current projects in DB:")
    st.dataframe(df_from_query(conn, "SELECT * FROM projects"))

# -----------------------
# Employees Tab
# -----------------------
elif menu == "Employees":
    st.header("Employees — add / edit / delete")
    emps_df = df_from_query(conn, "SELECT * FROM employees")
    st.write("Edit wages or names directly, then Save edits.")

    try:
        edited = st.data_editor(emps_df, num_rows="dynamic", key="emps_editor")
    except Exception:
        edited = st.experimental_data_editor(emps_df, num_rows="dynamic", key="emps_editor")

    if st.button("Save edits to Employees"):
        edited["id"] = edited["id"].where(edited["id"].notnull(), None)
        upsert_table(conn, "employees", edited, key_col="id")
        st.success("Saved edits to Employees.")
        emps_df = df_from_query(conn, "SELECT * FROM employees")

    st.markdown("---")
    st.subheader("Add new employee")
    with st.form("add_emp_form"):
        name = st.text_input("Name")
        rate = st.number_input("Hourly rate ($)", min_value=0.0, value=20.0)
        add = st.form_submit_button("Add employee")
        if add and name.strip():
            cur = conn.cursor()
            cur.execute("INSERT INTO employees (name, hourly_rate) VALUES (?, ?)", (name.strip(), rate))
            conn.commit()
            st.success(f"Added employee: {name.strip()}")
            emps_df = df_from_query(conn, "SELECT * FROM employees")

    st.markdown("### Delete employees")
    if not emps_df.empty:
        ids = list(emps_df["id"])
        to_delete = st.multiselect("Select employee IDs to delete", ids)
        if st.button("Delete selected employees"):
            delete_rows(conn, "employees", to_delete)
            st.success(f"Deleted {len(to_delete)} employee(s).")
            emps_df = df_from_query(conn, "SELECT * FROM employees")

    st.dataframe(df_from_query(conn, "SELECT * FROM employees"))

# -----------------------
# Time Entries Tab
# -----------------------
elif menu == "Time Entries":
    st.header("Time Entries — log hours, edit, delete")
    te_df = df_from_query(conn, "SELECT * FROM time_entries")
    st.write("Add new entries or edit existing ones. Save edits to persist.")

    try:
        edited = st.data_editor(te_df, num_rows="dynamic", key="time_entries_editor")
    except Exception:
        edited = st.experimental_data_editor(te_df, num_rows="dynamic", key="time_entries_editor")

    if st.button("Save edits to Time Entries"):
        edited["id"] = edited["id"].where(edited["id"].notnull(), None)
        # ensure date column string format
        if "date" in edited.columns:
            edited["date"] = edited["date"].astype(str)
        upsert_table(conn, "time_entries", edited, key_col="id")
        st.success("Saved edits to Time Entries.")
        te_df = df_from_query(conn, "SELECT * FROM time_entries")

    st.markdown("---")
    st.subheader("Add time entry")
    with st.form("add_time_form"):
        emp_names = [r["name"] for r in df_from_query(conn, "SELECT * FROM employees").to_dict("records")]
        emp = st.selectbox("Employee", [""] + emp_names)
        ent_date = st.date_input("Date", value=date.today())
        hours = st.number_input("Hours", min_value=0.0, value=8.0)
        add = st.form_submit_button("Add time")
        if add and emp:
            cur = conn.cursor()
            cur.execute("INSERT INTO time_entries (date, employee, hours) VALUES (?, ?, ?)",
                        (ent_date.strftime("%Y-%m-%d"), emp, hours))
            conn.commit()
            st.success(f"Added {hours} hrs for {emp} on {ent_date.isoformat()}")
            te_df = df_from_query(conn, "SELECT * FROM time_entries")

    st.markdown("### Delete time entries")
    if not te_df.empty:
        ids = list(te_df["id"])
        to_delete = st.multiselect("Select time entry IDs to delete", ids)
        if st.button("Delete selected time entries"):
            delete_rows(conn, "time_entries", to_delete)
            st.success(f"Deleted {len(to_delete)} time entry(s).")
            te_df = df_from_query(conn, "SELECT * FROM time_entries")

    st.dataframe(df_from_query(conn, "SELECT * FROM time_entries"))

# -----------------------
# Business Costs Tab
# -----------------------
elif menu == "Business Costs":
    st.header("Business Costs — add / edit / delete")
    bc_df = df_from_query(conn, "SELECT * FROM business_costs")

    try:
        edited = st.data_editor(bc_df, num_rows="dynamic", key="bc_editor")
    except Exception:
        edited = st.experimental_data_editor(bc_df, num_rows="dynamic", key="bc_editor")

    if st.button("Save edits to Business Costs"):
        # Validation for edited rows
        if edited.isnull().any().any():
            st.error("Please fill in all fields before saving edits.")
        elif (edited["amount"] < 0).any():
            st.error("Amount cannot be negative.")
        else:
            edited["id"] = edited["id"].where(edited["id"].notnull(), None)
            edited["date"] = edited["date"].astype(str)
            upsert_table(conn, "business_costs", edited, key_col="id")
            st.success("Saved edits to Business Costs.")
            bc_df = df_from_query(conn, "SELECT * FROM business_costs")

    st.markdown("---")
    st.subheader("Add new business cost")
    with st.form("add_cost_form"):
        cat = st.text_input("Category (e.g., Food, Tools)")
        desc = st.text_input("Description")
        amt = st.number_input("Amount ($)", min_value=0.0, value=0.0)
        cdate = st.date_input("Date", value=date.today())
        add = st.form_submit_button("Add cost")

        if add:
            errors = []
            if not cat.strip():
                errors.append("Category is required.")
            if not desc.strip():
                errors.append("Description is required.")
            if amt <= 0:
                errors.append("Amount must be greater than zero.")
            if not cdate:
                errors.append("Date is required.")

            if errors:
                for e in errors:
                    st.error(e)
            else:
                cur = conn.cursor()
                cur.execute(
                    "INSERT INTO business_costs (category, description, amount, date) VALUES (?, ?, ?, ?)",
                    (cat.strip(), desc.strip(), amt, cdate.strftime("%Y-%m-%d"))
                )
                conn.commit()
                st.success("Added business cost")
                bc_df = df_from_query(conn, "SELECT * FROM business_costs")

    st.markdown("### Delete business costs")
    if not bc_df.empty:
        ids = list(bc_df["id"])
        to_delete = st.multiselect("Select business cost IDs to delete", ids)
        if st.button("Delete selected business costs"):
            delete_rows(conn, "business_costs", to_delete)
            st.success(f"Deleted {len(to_delete)} cost(s).")
            bc_df = df_from_query(conn, "SELECT * FROM business_costs")

    st.dataframe(df_from_query(conn, "SELECT * FROM business_costs"))
# -----------------------
# Analytics Tab
# -----------------------
elif menu == "Analytics":
    st.header("Analytics & KPIs")
    # Profit from completed projects

    proj_df = df_from_query(conn, "SELECT * FROM projects")
    #under maintanence 
    
    #buscost_df =  df_from_query(conn, "SELECT * FROM business_costs")

    if not proj_df.empty:
        proj_df["cost"] = pd.to_numeric(proj_df["cost"], errors="coerce").fillna(0.0)
        proj_df["revenue"] = pd.to_numeric(proj_df["revenue"], errors="coerce").fillna(0.0)
        completed = proj_df[proj_df["status"] == "Completed"].copy()
        if not completed.empty:
            completed["profit"] = completed["revenue"] - completed["cost"]
            st.subheader("Profit by Completed Project")
            st.bar_chart(completed.set_index("project")["profit"])
            total_profit = completed["profit"].sum()
            st.metric("Total Profit (Completed)", f"${total_profit:,.2f}")
        else:
            st.info("No completed projects to analyze yet.")

    # Payroll summary (week)
    te = df_from_query(conn, "SELECT * FROM time_entries")
    emps = df_from_query(conn, "SELECT * FROM employees")
    if not te.empty and not emps.empty:
        te["date"] = pd.to_datetime(te["date"]).dt.date
        today = date.today()
        week_start = today - timedelta(days=today.weekday())
        weekly = te[(te["date"] >= week_start) & (te["date"] <= today)]
        if weekly.empty:
            st.info("No time entries this week.")
        else:
            # sum hours per employee and multiply by hourly_rate
            hours_per = weekly.groupby("employee")["hours"].sum().reset_index()
            merged = hours_per.merge(emps, left_on="employee", right_on="name", how="left")
            merged["pay"] = merged["hours"] * merged["hourly_rate"]
            st.subheader("Payroll This Week")
            st.dataframe(merged[["employee", "hours", "hourly_rate", "pay"]])
            st.metric("Total Payroll This Week", f"${merged['pay'].sum():,.2f}")
    else:
        st.info("Add employees and time entries to see payroll analytics.")

# -----------------------
# Save / Backup Tab
# -----------------------
elif menu == "Save / Backup":
    st.header("Save / Backup")
    st.write("Database file is stored locally: " + os.path.abspath(DB_PATH))
    if st.button("Download DB file"):
        with open(DB_PATH, "rb") as f:
            st.download_button("Download SQLite DB", f, file_name=os.path.basename(DB_PATH))
    st.markdown("You can copy this file for backup or move it to your boss's computer.")

# End app
