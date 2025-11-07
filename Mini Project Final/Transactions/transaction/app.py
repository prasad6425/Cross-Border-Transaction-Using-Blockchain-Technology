from flask import Flask, render_template, request, redirect, url_for, flash, session
import mysql.connector

app = Flask(__name__)
app.secret_key = "secret123"  # For flash messages

# Database Connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="rjrohan",
    database="blockchain_db"
)
cursor = db.cursor()

# Conversion Rates to USDT
conversion_rates = {
    "INR": 0.012,  # Example: 1 INR = 0.012 USDT
    "USD": 1.0,    # 1 USD = 1 USDT
    "EUR": 1.08    # 1 EUR = 1.08 USDT
}

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form["name"]
        govt_id = request.form["govt_id"]
        country = request.form["country"]
        currency = request.form["currency"]
        amount = float(request.form["amount"])

        # Convert to USDT
        usdt_amount = amount * conversion_rates[currency]

        # Insert into MySQL
        cursor.execute("INSERT INTO users (name, govt_id, country, currency, amount, usdt) VALUES (%s, %s, %s, %s, %s, %s)",
                       (name, govt_id, country, currency, amount, usdt_amount))
        db.commit()

        # Store govt_id in session
        session['govt_id'] = govt_id

        flash("User created successfully!", "success")
        return redirect(url_for("index"))

    return render_template("index.html")

@app.route("/dashboard", methods=["POST"])
def dashboard():
    govt_id = request.form["govt_id"]
    cursor.execute("SELECT * FROM users WHERE govt_id = %s", (govt_id,))
    user = cursor.fetchone()

    if user:
        return render_template("dashboard.html", user=user)
    else:
        flash("User not found!", "danger")
        return redirect(url_for("index"))

@app.route("/deposit", methods=["POST"])
def deposit():
    govt_id = request.form["govt_id"]
    deposit_amount = request.form["amount"]
    currency = request.form["currency"]

    if not govt_id or not deposit_amount or not currency:
        flash("Missing form data! Please fill all fields.", "danger")
        return redirect(url_for("index"))

    try:
        deposit_amount = float(deposit_amount)
        
        # Fetch the user from the database
        cursor.execute("SELECT amount, usdt FROM users WHERE govt_id = %s", (govt_id,))
        user = cursor.fetchone()

        if user:
            # Convert deposit to USDT (Example conversion rates)
            usdt_deposit = deposit_amount * conversion_rates.get(currency, 1.0)

            new_amount = user[0] + deposit_amount
            new_usdt = user[1] + usdt_deposit

            cursor.execute("UPDATE users SET amount = %s, usdt = %s WHERE govt_id = %s", 
                           (new_amount, new_usdt, govt_id))
            db.commit()

            flash(f"Deposit successful! New Balance: {new_amount} {currency}, USDT: {new_usdt}", "success")
        else:
            flash("User not found! Please register before depositing.", "danger")

    except ValueError:
        flash("Invalid deposit amount.", "danger")

    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=5000)
