from flask import Flask, render_template, request, redirect
import mysql.connector
from flask import jsonify

app = Flask(__name__)

# DATABASE CONNECTION
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root111",
    database="muscle_villa"
)
cursor = db.cursor()

# HOME
@app.route("/")
def home():
    return render_template("home.html")

# STATIC PAGES
@app.route("/gallery")
def gallery():
    return render_template("gallery.html")

@app.route("/products")
def products():
    return render_template("products.html")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/contact")
def contact():
    return render_template("contact.html")

# FEEDBACK
@app.route("/feedback", methods=["GET", "POST"])
def feedback():

    # ---------- SAVE FEEDBACK ----------
    if request.method == "POST":
        cursor.execute(
            """
            INSERT INTO feedback (client_name, email, message, stars)
            VALUES (%s, %s, %s, %s)
            """,
            (
                request.form["client_name"],
                request.form["email"],
                request.form["message"],
                request.form["stars"]
            )
        )
        db.commit()

        # stay on feedback page after submit
        return redirect("/feedback")

    # ---------- FETCH FEEDBACK ----------
    cursor.execute(
    """
    SELECT client_name, message, stars
    FROM feedback
    ORDER BY feedback_id DESC
    """
    )
    reviews = cursor.fetchall()

    return render_template("feedback.html", reviews=reviews)

# CLIENT REGISTRATION
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        cursor.execute("""
            INSERT INTO client
            (name, age, weight, height, goal, contact_number, address, email, joining_date)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (
            request.form["name"],
            request.form["age"],
            request.form["weight"],
            request.form["height"],
            request.form["goal"],
            request.form["contact_number"],
            request.form["address"],
            request.form["email"],
            request.form["joining_date"]
        ))
        db.commit()
        # ✅ GET AUTO GENERATED CLIENT ID
        client_id = cursor.lastrowid
        # ✅ SEND IT TO TEMPLATE
        return render_template("register.html", client_id=client_id)
    return render_template("register.html")

# MEMBERSHIP
@app.route("/membership", methods=["GET", "POST"])
def membership():
    if request.method == "POST":
        cursor.execute("""
            INSERT INTO membership (client_id, plan, amount, membership_date)
            VALUES (%s,%s,%s,%s)
        """, (
            request.form["client_id"],
            request.form["plan"],
            request.form["amount"],
            request.form["membership_date"]
        ))
        db.commit()
        return redirect("/")
    return render_template("membership.html")

@app.route("/get-client-id", methods=["POST"])
def get_client_id():
    data = request.get_json()
    contact = data["contact_number"]

    cursor.execute(
        "SELECT client_id FROM client WHERE contact_number=%s",
        (contact,)
    )
    row = cursor.fetchone()

    if row:
        return jsonify(success=True, client_id=row[0])
    return jsonify(success=False)

# ADMIN LOGIN
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        cursor.execute(
            "SELECT * FROM admin WHERE email=%s AND password=%s",
            (request.form["email"], request.form["password"])
        )
        if cursor.fetchone():
            return redirect("/admin/dashboard")
        return "Invalid Admin Login"
    return render_template("admin_login.html")

# ADMIN DASHBOARD
@app.route("/admin/dashboard")
def admin_dashboard():

    cursor.execute("SELECT COUNT(*) FROM client")
    total_clients = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM membership")
    total_memberships = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(quantity) FROM purchase")
    total_products_sold = cursor.fetchone()[0] or 0

    cursor.execute("SELECT SUM(price) FROM purchase")
    product_revenue = cursor.fetchone()[0] or 0

    cursor.execute("SELECT SUM(amount) FROM membership")
    membership_revenue = cursor.fetchone()[0] or 0

    total_revenue = product_revenue + membership_revenue

    cursor.execute("""
        SELECT month, SUM(total) FROM (
            SELECT MONTH(purchase_date) AS month, SUM(price) AS total
            FROM purchase
            GROUP BY MONTH(purchase_date)

            UNION ALL

            SELECT MONTH(membership_date) AS month, SUM(amount) AS total
            FROM membership
            GROUP BY MONTH(membership_date)
        ) AS combined
        GROUP BY month
        ORDER BY month
    """)

    rev = cursor.fetchall()
    revenue_labels = [f"Month {r[0]}" for r in rev]
    revenue_values = [r[1] for r in rev]

    cursor.execute("SELECT plan, COUNT(*) FROM membership GROUP BY plan")
    plans = cursor.fetchall()
    plan_labels = [p[0] for p in plans]
    plan_values = [p[1] for p in plans]

    return render_template(
        "admin_dashboard.html",
        total_clients=total_clients,
        total_memberships=total_memberships,
        total_products_sold=total_products_sold,
        total_revenue=total_revenue,
        revenue_labels=revenue_labels,
        revenue_values=revenue_values,
        plan_labels=plan_labels,
        plan_values=plan_values
    )

# STAFF
@app.route("/admin/staff")
def admin_staff():
    cursor.execute("SELECT * FROM staff")
    data = cursor.fetchall()
    return render_template("admin_staff.html", data=data)

@app.route("/admin/add_staff", methods=["POST"])
def add_staff():
    cursor.execute("""
        INSERT INTO staff (name, role, salary, contact, email, address)
        VALUES (%s,%s,%s,%s,%s,%s)
    """, (
        request.form["name"],
        request.form["role"],
        request.form["salary"],
        request.form["contact"],
        request.form["email"],
        request.form["address"]
    ))
    db.commit()
    return redirect("/admin/staff")

# SUPPLIER
@app.route("/admin/supplier")
def admin_supplier():
    cursor.execute("SELECT * FROM supplier")
    data = cursor.fetchall()
    return render_template("admin_supplier.html", data=data)

@app.route("/admin/add_supplier", methods=["POST"])
def add_supplier():
    cursor.execute("""
        INSERT INTO supplier
        (supplier_name, product, contact_number, location)
        VALUES (%s,%s,%s,%s)
    """, (
        request.form["supplier_name"],
        request.form["product"],
        request.form["contact_number"],
        request.form["location"]
    ))
    db.commit()
    return redirect("/admin/supplier")

# PRODUCT
@app.route("/admin/product")
def admin_product():
    cursor.execute("SELECT * FROM product")
    data = cursor.fetchall()
    return render_template("add_product.html", data=data)

@app.route("/admin/add_product", methods=["POST"])
def add_product():
    cursor.execute("""
        INSERT INTO product (name, price, stock, supplier_id, added_date)
        VALUES (%s, %s, %s, %s, %s)
    """, (
        request.form["name"],
        request.form["price"],
        request.form["stock"],
        request.form["supplier_id"],
        request.form["added_date"]
    ))
    db.commit()
    return redirect("/admin/product")

# PURCHASE
@app.route("/purchase", methods=["POST"])
def purchase():
    cursor.execute("""
        INSERT INTO purchase
        (client_name, product_name, quantity, price, contact_number, purchase_date)
        VALUES (%s,%s,%s,%s,%s,%s)
    """, (
        request.form["client_name"],
        request.form["product_name"],
        request.form["quantity"],
        request.form["price"],
        request.form["contact_number"],
        request.form["purchase_date"]
    ))
    db.commit()
    return redirect("/admin/dashboard")

# REPORTS
@app.route("/admin/reports/client")
def client_report():
    cursor.execute("SELECT * FROM client")
    return render_template("reports/client_report.html", data=cursor.fetchall())

@app.route("/admin/reports/membership")
def membership_report():
    cursor.execute("SELECT * FROM membership")
    return render_template("reports/membership_report.html", data=cursor.fetchall())

@app.route("/admin/reports/staff")
def staff_report():
    cursor.execute("SELECT * FROM staff")
    return render_template("reports/staff_report.html", data=cursor.fetchall())

@app.route("/admin/reports/supplier")
def supplier_report():
    cursor.execute("SELECT * FROM supplier")
    return render_template("reports/supplier_report.html", data=cursor.fetchall())

@app.route("/admin/reports/inventory")
def inventory_report():
    cursor.execute("SELECT * FROM product")
    return render_template("reports/inventory_report.html", data=cursor.fetchall())

@app.route("/admin/reports/purchase")
def purchase_report():
    cursor.execute("SELECT * FROM purchase")
    return render_template("reports/purchase_report.html", data=cursor.fetchall())

@app.route("/admin/reports/feedback")
def feedback_report():
    cursor.execute("SELECT * FROM feedback")
    return render_template("reports/feedback_report.html", data=cursor.fetchall())

# RUN SERVER
if __name__ == "__main__":
    app.run(debug=True)
