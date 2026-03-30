from flask import Flask, render_template, request, jsonify
import psycopg2

app = Flask(__name__)

# Database connection configuration
db_config = {
    'host': 'localhost',
    'database': 'bloodbankdb',  
    'user': 'postgres',
    'password': '12345'
}

def get_db_connection():
    return psycopg2.connect(**db_config)

# --- 1. MAIN NAVIGATION ---
@app.route('/')
def index():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT Donor_ID, Name, Blood_Grp FROM DONOR")
    donors = cursor.fetchall()
    cursor.execute("SELECT Hosp_ID, Name FROM HOSPITAL")
    hospitals = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('index.html', donors=donors, hospitals=hospitals)

# --- 2. CREATE OPERATIONS (AJAX JSON RESPONSES) ---
@app.route('/add_donor', methods=['POST'])
def add_donor():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM DONOR WHERE Contact = %s", (request.form['contact'],))
        if cursor.fetchone():
            return jsonify({"status": "error", "message": "Error: A donor with this contact number is already registered!"})
        
        # Handle the optional date (if they leave it blank, insert SQL NULL)
        last_date = request.form['last_date']
        if last_date == '':
            last_date = None

        query = "INSERT INTO DONOR (Name, Age, Blood_Grp, Contact, Last_Date) VALUES (%s, %s, %s, %s, %s)"
        values = (request.form['name'], request.form['age'], request.form['blood_group'], request.form['contact'], last_date)
        
        cursor.execute(query, values)
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"status": "success", "message": "Donor Registered Successfully!"})
    except Exception as e:
        return jsonify({"status": "error", "message": f"Error: {e}"})

@app.route('/log_donation', methods=['POST'])
def log_donation():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        query = "INSERT INTO DONATION_RECORD (Donor_ID, Date, Qty_ml) VALUES (%s, CURRENT_DATE, %s)"
        values = (request.form['donor_id'], request.form['qty'])
        cursor.execute(query, values)
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"status": "success", "message": "Donation Logged! Inventory Updated Automatically."})
    except Exception as e:
        return jsonify({"status": "error", "message": f"Error: {e}"})

@app.route('/add_hospital', methods=['POST'])
def add_hospital():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM HOSPITAL WHERE Name = %s AND City = %s", (request.form['name'], request.form['city']))
        if cursor.fetchone():
            return jsonify({"status": "error", "message": "Error: This hospital is already registered in this city!"})
        
        query = "INSERT INTO HOSPITAL (Name, City, Contact) VALUES (%s, %s, %s)"
        values = (request.form['name'], request.form['city'], request.form['contact'])
        cursor.execute(query, values)
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"status": "success", "message": "Hospital Registered Successfully!"})
    except Exception as e:
        return jsonify({"status": "error", "message": f"Error: {e}"})

@app.route('/request_blood', methods=['POST'])
def request_blood():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        query = "INSERT INTO BLOOD_REQUEST (Hosp_ID, Date, Grp_Needed, Qty_ml, Status) VALUES (%s, CURRENT_DATE, %s, %s, 'Pending')"
        values = (request.form['hosp_id'], request.form['blood_group'], request.form['qty'])
        cursor.execute(query, values)
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"status": "success", "message": "Blood Request Submitted Successfully!"})
    except Exception as e:
        return jsonify({"status": "error", "message": f"Error: {e}"})

# --- 3. READ & UPDATE OPERATIONS ---
@app.route('/inventory')
def view_inventory():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT Blood_Grp, Total_Qty FROM BLOOD_INVENTORY ORDER BY Blood_Grp")
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('inventory.html', inventory=data)

@app.route('/records')
def view_records():
    conn = get_db_connection()
    cursor = conn.cursor()
    # Explicitly select all 6 columns, including Last_Date
    cursor.execute("SELECT Donor_ID, Name, Age, Blood_Grp, Contact, Last_Date FROM DONOR ORDER BY Donor_ID DESC")
    donors = cursor.fetchall()
    
    cursor.execute("SELECT * FROM DONATION_RECORD ORDER BY Donation_ID DESC")
    donations = cursor.fetchall()
    cursor.execute("SELECT * FROM HOSPITAL ORDER BY Hosp_ID DESC")
    hospitals = cursor.fetchall()
    cursor.execute("SELECT * FROM BLOOD_REQUEST ORDER BY Req_ID DESC")
    requests = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('records.html', donors=donors, donations=donations, hospitals=hospitals, requests=requests)

@app.route('/fulfill_request/<int:req_id>', methods=['POST'])
def fulfill_request(req_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT Grp_Needed, Qty_ml FROM BLOOD_REQUEST WHERE Req_ID = %s", (req_id,))
        request_data = cursor.fetchone()
        grp_needed = request_data[0]
        qty_needed = request_data[1]
        
        cursor.execute("SELECT Total_Qty FROM BLOOD_INVENTORY WHERE Blood_Grp = %s", (grp_needed,))
        current_stock = cursor.fetchone()[0]
        
        if current_stock >= qty_needed:
            cursor.execute("UPDATE BLOOD_INVENTORY SET Total_Qty = Total_Qty - %s WHERE Blood_Grp = %s", (qty_needed, grp_needed))
            cursor.execute("UPDATE BLOOD_REQUEST SET Status = 'Fulfilled' WHERE Req_ID = %s", (req_id,))
            conn.commit()
            message = f"Success! {qty_needed}ml of {grp_needed} was sent to the hospital."
            status = "success"
        else:
            message = f"Error: Not enough {grp_needed} blood! (Need {qty_needed}ml, have {current_stock}ml)"
            status = "error"
            
        cursor.close()
        conn.close()
        return jsonify({"status": status, "message": message})
    except Exception as e:
        return jsonify({"status": "error", "message": f"Error: {e}"})

if __name__ == '__main__':
    app.run(debug=True)