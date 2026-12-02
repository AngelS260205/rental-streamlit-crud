# 2647208_P10 : Streamlit web application for CRUD operations using DB-API
# Residential Property Rental Price Analysis and Prediction
# Continuation of Lab 9: same rental_property table, same CRUD logic, SQLite + MySQL.

import re
import sqlite3
from contextlib import contextmanager

import pandas as pd
import streamlit as st

try:
    import mysql.connector
    MYSQL_OK = True
except ImportError:
    MYSQL_OK = False

DB_ERRORS = (sqlite3.Error, mysql.connector.Error) if MYSQL_OK else (sqlite3.Error,)

SQLITE_FILE = "rental.db"
CITIES = ["Mumbai", "Bangalore", "New Delhi", "Pune", "Nagpur"]
FURNISHING = ["Furnished", "Semi-Furnished", "Unfurnished"]
COLUMNS = ["property_id", "locality", "city", "area", "bhk", "bathrooms", "furnishing", "rent"]
PH = {"SQLite": "?", "MySQL": "%s"}          # DB-API placeholder of each database

# Sample records from the rental dataset (same records as Lab 9)
SAMPLE = {
    "SQLite": [(101, "Goregaon East", "Mumbai", 897, 2, 2, "Semi-Furnished", 120000),
               (102, "Powai", "Mumbai", 490, 1, 1, "Semi-Furnished", 40000),
               (103, "Mundhwa", "Pune", 550, 1, 1, "Unfurnished", 12000),
               (104, "Hingna", "Nagpur", 1000, 2, 2, "Unfurnished", 8000),
               (105, "Jakkur", "Bangalore", 600, 1, 1, "Unfurnished", 16000),
               (106, "Chittaranjan Park", "New Delhi", 1260, 3, 3, "Unfurnished", 60000)],
    "MySQL": [(201, "Soami Nagar South", "New Delhi", 2700, 3, 3, "Semi-Furnished", 200000),
              (202, "Hadapsar", "Pune", 650, 1, 1, "Unfurnished", 11000),
              (203, "Indira Nagar", "Bangalore", 2000, 4, 3, "Semi-Furnished", 80000),
              (204, "Mohan Nagar", "Nagpur", 400, 1, 1, "Unfurnished", 10000),
              (205, "Powai", "Mumbai", 490, 1, 1, "Semi-Furnished", 40000)],
}


# ---------------------------------------------------------------- connection
def secret(key, default=""):
    """Read a MySQL setting from .streamlit/secrets.toml (optional)."""
    try:
        return st.secrets["mysql"][key]
    except Exception:
        return default


def connect_sqlite():
    return sqlite3.connect(SQLITE_FILE)


def connect_mysql(cfg):
    if not MYSQL_OK:
        raise RuntimeError("mysql-connector-python is not installed")
    if not re.fullmatch(r"\w+", cfg["database"]):
        raise ValueError("Database name can contain only letters, digits and _")
    conn = mysql.connector.connect(host=cfg["host"], port=cfg["port"], user=cfg["user"],
                                   password=cfg["password"], connection_timeout=5)
    cursor = conn.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS " + cfg["database"])
    cursor.execute("USE " + cfg["database"])
    cursor.close()
    return conn


def create_table(conn):
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rental_property (
            property_id INT PRIMARY KEY,
            locality    VARCHAR(100),
            city        VARCHAR(50),
            area        INT,
            bhk         INT,
            bathrooms   INT,
            furnishing  VARCHAR(20),
            rent        INT
        )""")
    conn.commit()
    cursor.close()


@contextmanager
def open_db(db, cfg):
    """Open a connection, make sure the table exists and always close the connection."""
    conn = connect_sqlite() if db == "SQLite" else connect_mysql(cfg)
    try:
        create_table(conn)
        yield conn
    finally:
        conn.close()


# ---------------------------------------------------------------- CRUD functions
def insert_property(conn, db, rec):                                   # CREATE
    cursor = conn.cursor()
    try:
        cursor.execute(f"INSERT INTO rental_property VALUES ({', '.join([PH[db]] * 8)})", rec)
        conn.commit()
        return True, f"Property {rec[0]} added successfully."
    except DB_ERRORS as e:
        conn.rollback()
        return False, f"Insert failed and rolled back: {e}"
    finally:
        cursor.close()


def read_all(conn, db):                                               # READ all
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM rental_property ORDER BY property_id")
        return cursor.fetchall()
    finally:
        cursor.close()


def read_conditional(conn, db, city, furnishing, bhk, min_rent, max_rent, text):   # READ with conditions
    p = PH[db]
    sql = f"SELECT * FROM rental_property WHERE rent >= {p} AND rent <= {p}"
    args = [min_rent, max_rent]
    if city != "All":
        sql += f" AND city = {p}"
        args.append(city)
    if furnishing != "All":
        sql += f" AND furnishing = {p}"
        args.append(furnishing)
    if bhk != "All":
        sql += f" AND bhk = {p}"
        args.append(bhk)
    if text:                                                          # search by locality or ID
        sql += f" AND (locality LIKE {p} OR CAST(property_id AS CHAR) = {p})"
        args += [f"%{text}%", text]
    cursor = conn.cursor()
    try:
        cursor.execute(sql + " ORDER BY property_id", args)
        return cursor.fetchall()
    finally:
        cursor.close()


def get_property(conn, db, pid):
    cursor = conn.cursor()
    try:
        cursor.execute(f"SELECT * FROM rental_property WHERE property_id = {PH[db]}", (pid,))
        return cursor.fetchone()
    finally:
        cursor.close()


def update_property(conn, db, pid, v):                                # UPDATE
    p = PH[db]
    cursor = conn.cursor()
    try:
        cursor.execute(f"UPDATE rental_property SET locality = {p}, city = {p}, area = {p}, bhk = {p}, "
                       f"bathrooms = {p}, furnishing = {p}, rent = {p} WHERE property_id = {p}", (*v, pid))
        conn.commit()
        if cursor.rowcount == 0:                                       # MySQL counts only changed rows
            if get_property(conn, db, pid) is None:
                return False, f"No property found with ID {pid}."
            return True, f"Property {pid} saved (no values were changed)."
        return True, f"Property {pid} updated successfully."
    except DB_ERRORS as e:
        conn.rollback()
        return False, f"Update failed and rolled back: {e}"
    finally:
        cursor.close()


def delete_property(conn, db, pid):                                   # DELETE
    cursor = conn.cursor()
    try:
        cursor.execute(f"DELETE FROM rental_property WHERE property_id = {PH[db]}", (pid,))
        conn.commit()
        if cursor.rowcount == 0:
            return False, f"No property found with ID {pid}."
        return True, f"Property {pid} deleted successfully."
    except DB_ERRORS as e:
        conn.rollback()
        return False, f"Delete failed and rolled back: {e}"
    finally:
        cursor.close()


# ---------------------------------------------------------------- validation
def validate_property(locality, area, bhk, bathrooms, rent):
    errors = []
    if not locality.strip():
        errors.append("Locality cannot be empty.")
    elif not re.fullmatch(r"[A-Za-z0-9 .,'-]{2,100}", locality.strip()):
        errors.append("Locality must have 2-100 characters (letters, digits, space, . , ' -).")
    if not 100 <= area <= 10000:
        errors.append("Area must be between 100 and 10,000 sq ft.")
    if not 1 <= bhk <= 5:
        errors.append("BHK must be between 1 and 5.")
    if not 1 <= bathrooms <= 7:
        errors.append("Bathrooms must be between 1 and 7.")
    if not 1000 <= rent <= 1_000_000:
        errors.append("Rent must be between Rs. 1,000 and Rs. 10,00,000.")
    return errors


def next_id(rows):
    return max((r[0] for r in rows), default=100) + 1


# ---------------------------------------------------------------- interface helpers
def flash(kind, text):
    """Keep a message across the page reload that follows every change."""
    st.session_state["flash"] = (kind, text)
    st.rerun()


def show_flash():
    if "flash" in st.session_state:
        kind, text = st.session_state.pop("flash")
        getattr(st, kind)(text)


def clamp(value, low, high):
    return max(low, min(high, int(value)))


def property_fields(key, rec):
    """Input widgets shared by the Create and Update forms. Returns the entered values."""
    c1, c2 = st.columns(2)
    locality = c1.text_input("Locality", rec["locality"], key=f"{key}_loc")
    city = c2.selectbox("City", CITIES, CITIES.index(rec["city"]) if rec["city"] in CITIES else 0, key=f"{key}_city")
    area = c1.number_input("Area (sq ft)", 100, 10000, clamp(rec["area"], 100, 10000), 10, key=f"{key}_area")
    bhk = c2.number_input("BHK", 1, 5, clamp(rec["bhk"], 1, 5), key=f"{key}_bhk")
    baths = c1.number_input("Bathrooms", 1, 7, clamp(rec["bathrooms"], 1, 7), key=f"{key}_bath")
    furnishing = c2.selectbox("Furnishing", FURNISHING,
                              FURNISHING.index(rec["furnishing"]) if rec["furnishing"] in FURNISHING else 0,
                              key=f"{key}_furn")
    rent = st.number_input("Monthly rent (Rs.)", 1000, 1_000_000, clamp(rec["rent"], 1000, 1_000_000), 500,
                           key=f"{key}_rent")
    return locality.strip(), city, int(area), int(bhk), int(baths), furnishing, int(rent)


def to_table(rows):
    df = pd.DataFrame(rows, columns=COLUMNS)
    return df.rename(columns={"property_id": "ID", "locality": "Locality", "city": "City",
                              "area": "Area (sq ft)", "bhk": "BHK", "bathrooms": "Bathrooms",
                              "furnishing": "Furnishing", "rent": "Rent (Rs.)"})


def choose_property(rows, label, key):
    names = {r[0]: f"{r[0]} - {r[1]}, {r[2]}" for r in rows}
    if st.session_state.get(key) not in names:                         # selected record was deleted
        st.session_state.pop(key, None)
    pid = st.selectbox(label, list(names), format_func=names.get, key=key)
    return pid, next(r for r in rows if r[0] == pid)


# ---------------------------------------------------------------- pages
def page_create(db, cfg):
    st.subheader("Add New Property")
    with open_db(db, cfg) as conn:
        suggested = next_id(read_all(conn, db))
    n = st.session_state.get("create_n", 0)                            # new keys = empty form after success
    default = {"locality": "", "city": "Mumbai", "area": 800, "bhk": 2, "bathrooms": 2,
               "furnishing": "Semi-Furnished", "rent": 25000}
    with st.form(f"create_form_{n}"):
        pid = st.number_input("Property ID", 1, 10_000_000, suggested, 1, key=f"create{n}_id{suggested}")
        values = property_fields(f"create{n}", default)
        submitted = st.form_submit_button("Insert Record", type="primary")
    if not submitted:
        return
    errors = validate_property(values[0], *values[2:5], values[6])
    for e in errors:
        st.error(e)
    if errors:
        return
    with open_db(db, cfg) as conn:
        if get_property(conn, db, int(pid)):
            ok, msg = False, f"Property ID {int(pid)} already exists. Use a different ID."
        else:
            ok, msg = insert_property(conn, db, (int(pid), *values))
    if ok:
        st.session_state["create_n"] = n + 1
    flash("success" if ok else "error", msg)


def page_read(db, cfg):
    st.subheader("View and Search Properties")
    c1, c2, c3, c4 = st.columns(4)
    city = c1.selectbox("City", ["All"] + CITIES)
    furnishing = c2.selectbox("Furnishing", ["All"] + FURNISHING)
    bhk = c3.selectbox("BHK", ["All", 1, 2, 3, 4, 5])
    text = c4.text_input("Search locality or ID").strip()
    c5, c6, _, _ = st.columns(4)
    min_rent = c5.number_input("Minimum rent (Rs.)", 0, 1_000_000, 0, 1000)
    max_rent = c6.number_input("Maximum rent (Rs.)", 0, 1_000_000, 1_000_000, 1000)
    with open_db(db, cfg) as conn:
        rows = read_conditional(conn, db, city, furnishing, bhk, int(min_rent), int(max_rent), text)
    if not rows:
        st.warning("No records found for the selected criteria.")
        return
    st.dataframe(to_table(rows), hide_index=True,
                 column_config={"Rent (Rs.)": st.column_config.NumberColumn(format="%d")})
    st.caption(f"{len(rows)} record(s) found")


def page_update(db, cfg):
    st.subheader("Update Property")
    with open_db(db, cfg) as conn:
        rows = read_all(conn, db)
    if not rows:
        st.info("No records available to update.")
        return
    pid, row = choose_property(rows, "Select the property to update", "update_pid")
    rec = dict(zip(COLUMNS, row))
    st.caption(f"Editing property ID {pid} (the ID cannot be changed). Change the details and save.")
    key = f"upd{pid}_{abs(hash(row))}"                                 # form refreshes when the data changes
    with st.form(f"update_form_{key}"):
        values = property_fields(key, rec)
        submitted = st.form_submit_button("Update Record", type="primary")
    if not submitted:
        return
    errors = validate_property(values[0], *values[2:5], values[6])
    for e in errors:
        st.error(e)
    if errors:
        return
    with open_db(db, cfg) as conn:
        ok, msg = update_property(conn, db, pid, values)
    flash("success" if ok else "error", msg)


def page_delete(db, cfg):
    st.subheader("Delete Property")
    with open_db(db, cfg) as conn:
        rows = read_all(conn, db)
    if not rows:
        st.info("No records available to delete.")
        return
    pid, row = choose_property(rows, "Select the property to delete", "delete_pid")
    st.dataframe(to_table([row]), hide_index=True,
                 column_config={"Rent (Rs.)": st.column_config.NumberColumn(format="%d")})
    sure = st.checkbox(f"Yes, I want to permanently delete property {pid}", key=f"confirm_{pid}")
    if st.button("Delete Record", type="primary", disabled=not sure):
        with open_db(db, cfg) as conn:
            ok, msg = delete_property(conn, db, pid)
        st.session_state.pop(f"confirm_{pid}", None)
        flash("success" if ok else "error", msg)


# ---------------------------------------------------------------- main
def main():
    st.set_page_config(page_title="Rental Property Manager", layout="wide")
    st.title("Rental Property Management System")
    st.caption("Residential Property Rental Price Analysis | Streamlit + Python DB-API | SQLite and MySQL")

    st.sidebar.header("Database Selection")
    db = st.sidebar.radio("Database", ["SQLite", "MySQL"])
    cfg = {}
    if db == "SQLite":
        st.sidebar.caption(f"File: {SQLITE_FILE}")
    else:
        cfg = {"host": st.sidebar.text_input("Host", secret("host", "127.0.0.1")),
               "port": int(st.sidebar.number_input("Port", 1, 65535, int(secret("port", 3306)))),
               "user": st.sidebar.text_input("User", secret("user", "root")),
               "password": st.sidebar.text_input("Password", secret("password"), type="password"),
               "database": st.sidebar.text_input("Database name", secret("database", "rental_db"))}

    try:                                                               # connection check
        with open_db(db, cfg) as conn:
            rows = read_all(conn, db)
    except Exception as e:
        st.error(f"Could not connect to {db}: {e}")
        if db == "MySQL":
            st.info("Start the MySQL server and enter the correct host, user and password in the sidebar. "
                    "A MySQL server on your own computer cannot be reached from a deployed web app.")
        st.stop()
    st.sidebar.success(f"Connected to {db}")

    if st.sidebar.button("Load sample records"):
        with open_db(db, cfg) as conn:
            added = sum(insert_property(conn, db, rec)[0] for rec in SAMPLE[db])
        flash("success", f"{added} sample record(s) added (existing IDs are skipped).")

    m1, m2, m3 = st.columns(3)
    m1.metric("Properties", len(rows))
    m2.metric("Average rent (Rs.)", f"{sum(r[7] for r in rows) / len(rows):,.0f}" if rows else "-")
    m3.metric("Cities", len({r[2] for r in rows}))

    pages = {"Create": page_create, "Read": page_read, "Update": page_update, "Delete": page_delete}
    choice = st.radio("Operation", list(pages), horizontal=True)
    show_flash()                                                       # result of the last operation
    try:
        pages[choice](db, cfg)
    except DB_ERRORS as e:
        st.error(f"Database error: {e}")


main()
