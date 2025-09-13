from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "isakmerchandise"  # change this for production!
users = {
    "admin": "123"
}
# Initialize DB
def init_db():
    conn = sqlite3.connect("inventory.db")
    c = conn.cursor()

    # Products
    c.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            color TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL
        )
    """)

    # Users (for login)
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if username in users and users[username] == password:
            session["username"] = username
            return redirect(url_for("index"))
        else:
            flash("Invalid username or password")
        print("Login attempt:", username, password)
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("username", None)
    return redirect(url_for("login"))
# ---------------- ADMIN INVENTORY ----------------
@app.route("/")
def index():
    if "username" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("inventory.db")
    c = conn.cursor()
    c.execute("SELECT * FROM products ORDER BY name, color")
    products = c.fetchall()
    conn.close()
    return render_template("index.html", products=products, user=session["username"])

@app.route("/add", methods=["POST"])
def add():
    if "username" not in session:
        return redirect(url_for("login"))

    name = request.form["name"]
    color = request.form["color"]
    price = int(request.form["price"])
    quantity = int(request.form["quantity"])

    conn = sqlite3.connect("inventory.db")
    c = conn.cursor()
    c.execute("INSERT INTO products (name, color, price, quantity) VALUES (?, ?, ?, ?)",
              (name, color, price, quantity))
    conn.commit()
    conn.close()
    return redirect("/")

@app.route("/update/<int:product_id>", methods=["POST"])
def update(product_id):
    if "username" not in session:
        return redirect(url_for("login"))

    new_quantity = int(request.form["quantity"])
    conn = sqlite3.connect("inventory.db")
    c = conn.cursor()
    c.execute("UPDATE products SET quantity=? WHERE id=?", (new_quantity, product_id))
    conn.commit()
    conn.close()
    return redirect("/")

# ---------------- PUBLIC SHOP ----------------
@app.route("/shop")
def shop():
    conn = sqlite3.connect("inventory.db")
    c = conn.cursor()
    c.execute("SELECT * FROM products ORDER BY name, color")
    products = c.fetchall()
    conn.close()
    return render_template("shop.html", products=products)

