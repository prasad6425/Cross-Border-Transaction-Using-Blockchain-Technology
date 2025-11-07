from flask import Flask, render_template, request, jsonify
import mysql.connector

app = Flask(__name__)

# MySQL Database Configuration
db_config = {
    "host": "localhost",
    "user": "root",
    "password": "rjrohan",
    "database": "blockchain_db"
}

# Establish MySQL Connection
def get_db_connection():
    conn = mysql.connector.connect(**db_config)
    return conn

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/transactions', methods=['GET'])
def get_transactions():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM transactions")
    transactions = cursor.fetchall()
    conn.close()
    return jsonify(transactions)

@app.route('/add_transaction', methods=['POST'])
def add_transaction():
    data = request.get_json()
    tx_type = data.get('type', 'ETH')  # Default to ETH if not specified

    conn = get_db_connection()
    cursor = conn.cursor()
    query = "INSERT INTO transactions (tx_hash, sender, receiver, amount, type) VALUES (%s, %s, %s, %s, %s)"
    values = (data['txHash'], data['from'], data['to'], data['value'], tx_type)
    
    cursor.execute(query, values)
    conn.commit()
    conn.close()
    
    return jsonify({'status': 'success', 'type': tx_type})

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=5001)
