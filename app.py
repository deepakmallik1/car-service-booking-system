from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

DATABASE = "car_service.db"


# Service Prices
SERVICE_PRICES = {
    "General Service": 1499,
    "All services": 5100,
    "Oil Change": 999,
    "AC Service": 1299,
    "Brake Service": 1799
}


def calculate_amount(service):
    """
    Multiple services ka total amount calculate karta hai.
    """
    services = [s.strip() for s in service.split(",")]
    total = 0

    for s in services:
        total += SERVICE_PRICES.get(s, 0)

    return total


def init_db():
    conn = sqlite3.connect(DATABASE)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            car_model TEXT NOT NULL,
            service TEXT NOT NULL,
            booking_date TEXT NOT NULL,
            booking_time TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/booking", methods=["GET", "POST"])
def booking():

    if request.method == "POST":

        name = request.form["name"]
        phone = request.form["phone"]
        car_model = request.form["car_model"]

        services = request.form.getlist("services")
        service = ", ".join(services)

        booking_date = request.form["booking_date"]
        booking_time = request.form["booking_time"]

        conn = sqlite3.connect(DATABASE)

        conn.execute("""
            INSERT INTO bookings
            (name, phone, car_model, service, booking_date, booking_time)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            name,
            phone,
            car_model,
            service,
            booking_date,
            booking_time
        ))

        conn.commit()
        conn.close()

        return redirect(url_for("bookings"))

    return render_template("booking.html")


@app.route("/bookings")
def bookings():

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    data = conn.execute("""
        SELECT * FROM bookings
        ORDER BY booking_date, booking_time
    """).fetchall()

    conn.close()

    # Calculate amount for every booking
    bookings_with_amount = []

    for booking in data:

        booking_dict = dict(booking)

        booking_dict["amount"] = calculate_amount(
            booking_dict["service"]
        )

        bookings_with_amount.append(booking_dict)

    # Calculate grand total
    total_amount = sum(
        booking["amount"]
        for booking in bookings_with_amount
    )

    return render_template(
        "bookings.html",
        bookings=bookings_with_amount,
        total_amount=total_amount
    )


@app.route("/delete/<int:id>")
def delete_booking(id):

    conn = sqlite3.connect(DATABASE)

    conn.execute(
        "DELETE FROM bookings WHERE id = ?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("bookings"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)