# Rental Property Manager (Lab 10)

Streamlit web application for **Create, Read, Update and Delete (CRUD)** operations on the
`rental_property` table of the Residential Property Rental Price Analysis project.
It continues Lab 9: same table, same CRUD logic, and the same two databases
(**SQLite** `rental.db` and **MySQL** `rental_db`), accessed through the Python **DB-API**.

Register No: 2647208

## Features
- Choose the database (SQLite or MySQL) in the sidebar.
- **Create**: form with validation, duplicate-ID check, success / error message.
- **Read**: table of all records, filters (city, furnishing, BHK, rent range), search by locality or ID, "no records found" message.
- **Update**: select a property by ID, edit the existing details in a form, save.
- **Delete**: select a property by ID, tick the confirmation box, delete.
- Parameterized SQL everywhere, `commit()` / `rollback()`, cursors and connections always closed.

## Files
| File | Purpose |
|---|---|
| `2647208_P10.py` | Streamlit application (all code) |
| `rental.db` | SQLite database with sample records |
| `schema.sql` | MySQL database and table (schema + sample data) |
| `requirements.txt` | Python packages |
| `secrets_example.toml` | Optional template for MySQL connection details |

## Table: `rental_property`
| Column | Type |
|---|---|
| property_id | INT, PRIMARY KEY |
| locality | VARCHAR(100) |
| city | VARCHAR(50) |
| area | INT (sq ft) |
| bhk | INT |
| bathrooms | INT |
| furnishing | VARCHAR(20) |
| rent | INT (Rs. per month) |

## Run on your computer
1. Install Python 3.9 or newer.
2. Open a terminal in this folder and install the packages:
   ```
   pip install -r requirements.txt
   ```
3. Start the app:
   ```
   streamlit run 2647208_P10.py
   ```
4. The browser opens at http://localhost:8501. SQLite works immediately.

### Using MySQL
1. Start the MySQL server. The database and table are created automatically, or run `schema.sql` in MySQL Workbench.
2. In the app sidebar choose **MySQL** and type host, port, user, password and database name
   (or copy `secrets_example.toml` to `.streamlit/secrets.toml` and fill it in).

To use the same data as Lab 9, keep `2647208_P10.py` in the same folder as the Lab 9 notebook (it uses the same `rental.db`)
and use the same MySQL database name `rental_db`.

## Deploy on Streamlit Community Cloud
1. Upload these files to a public GitHub repository.
2. Go to https://share.streamlit.io, sign in with GitHub, click **Create app**, select the repository, branch `main`, main file `2647208_P10.py`, and click **Deploy**.
3. The deployed app uses SQLite. Changes made on the cloud are temporary (the file resets when the app restarts).
4. A MySQL server on your own computer cannot be reached from the cloud. To use MySQL online, host the database on
   an online MySQL service and put its details in the app's **Secrets** (same format as `secrets_example.toml`).
