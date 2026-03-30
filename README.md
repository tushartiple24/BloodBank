# Blood Bank Management System 🩸

A full-stack web application developed as a DBMS mini-project to streamline blood bank operations. This system handles donor registration, hospital blood requests, and utilizes database-level automation for real-time inventory tracking.

## 🚀 Features
* **Automated Inventory Tracking:** Uses PostgreSQL `TRIGGERS` to automatically update master blood stock whenever a donation is logged or a request is fulfilled.
* **Redundancy Prevention:** Backend logic prevents duplicate donor and hospital registrations.
* **Asynchronous UI (AJAX):** Forms submit data dynamically using the JavaScript `fetch` API, providing instant pop-up notifications without reloading the page.
* **Master Records Dashboard:** A centralized view of all database tables with one-click approval for pending hospital blood requests.

## 📁 Project Structure
```text
BloodBankProject/
│
├── app.py                 # Core Python/Flask backend and API routes
└── templates/             # Frontend HTML files (Jinja2 templates)
    ├── index.html         # Main dashboard, AJAX scripts, and registration forms
    ├── inventory.html     # Live blood group quantities table
    └── records.html       # Master database view and request fulfillment logic
🔗 Database Connectivity
This application connects to a PostgreSQL database using the psycopg2 adapter.

⚠️ Necessary Changes Before Running
Before launching the app, you must update the database credentials in the backend.

Open app.py.

Locate the db_config dictionary at the top of the file.

Change the 'password': '12345' value to your actual local PostgreSQL password.

💻 How to Run the Project
1. Prerequisites:
Ensure you have Python and PostgreSQL installed on your machine. You will also need to create a database named bloodbankdb and execute the provided SQL schema to build the tables and triggers.
see the Database Schema file for databse creation.

2. Install Dependencies:
Open your terminal in the project directory and run:

Bash
pip install Flask psycopg2-binary
3. Start the Server:
Run the Flask application:

Bash
python app.py
4. Access the Front-End:
Open your web browser and navigate to:
http://127.0.0.1:5000/

🛠️ How to Read and Edit
To edit the Backend/Database queries: Open app.py. Every route (e.g., @app.route('/add_donor')) contains the SQL queries and logic for that specific action.

To edit the Frontend (UI/UX): Open the files inside the templates/ folder. The layout is built with standard HTML/CSS, and the form submission logic is handled by the <script> tag at the bottom of index.html and records.html.
