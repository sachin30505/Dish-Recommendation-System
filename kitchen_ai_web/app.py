from flask import Flask, render_template, request, redirect, session, flash
import sqlite3
import os
import sys

# ✅ SAFE IMPORT (WORKS IN BOTH CASES)
try:
    from kitchen_ai_web.services.cooking_service import check_availability, cook_dish
except:
    from services.cooking_service import check_availability, cook_dish

# 🔥 FIX FOR EXE PATH
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static")
)

app.secret_key = "mykitchen_secret"

DB_NAME = os.path.join(BASE_DIR, "dishreco.db")

def connect_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


# ---------------- FIX STORE PRICES ----------------

def fix_store_prices_table():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(store_prices)")
    columns = [col[1] for col in cursor.fetchall()]

    if not columns:
        cursor.execute("""
            CREATE TABLE store_prices (
                user_id INTEGER,
                store TEXT,
                ingredient TEXT,
                price REAL
            )
        """)

    elif "user_id" not in columns:
        cursor.execute("ALTER TABLE store_prices RENAME TO old_store_prices")

        cursor.execute("""
            CREATE TABLE store_prices (
                user_id INTEGER,
                store TEXT,
                ingredient TEXT,
                price REAL
            )
        """)

        cursor.execute("""
            INSERT INTO store_prices (user_id, store, ingredient, price)
            SELECT 1, store, ingredient, price FROM old_store_prices
        """)

        cursor.execute("DROP TABLE old_store_prices")

    conn.commit()
    conn.close()


# ---------------- NORMALIZE ----------------

def normalize_database():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("UPDATE inventory SET ingredient = LOWER(ingredient)")
    cursor.execute("UPDATE dish_ingredients SET ingredient = LOWER(ingredient)")

    conn.commit()
    conn.close()


# ---------------- LOGIN ----------------

@app.route("/", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form["username"].strip().lower()
        password = request.form["password"]

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE LOWER(username)=?",
            (username,)
        )

        user = cursor.fetchone()
        conn.close()

        if not user:
            error = "User not registered ❌"
        elif user["password"] != password:
            error = "Incorrect password ❌"
        else:
            session["user_id"] = user["id"]
            return redirect("/dashboard")

    return render_template("login.html", error=error)


# ---------------- REGISTER ----------------

@app.route("/register", methods=["GET", "POST"])
def register():
    error = None

    if request.method == "POST":
        username = request.form["username"].strip().lower()
        password = request.form["password"]

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id FROM users WHERE LOWER(username)=?",
            (username,)
        )

        if cursor.fetchone():
            error = "Username already exists ❌"
        else:
            cursor.execute(
                "INSERT INTO users(username,password) VALUES(?,?)",
                (username, password)
            )
            conn.commit()
            return redirect("/")

        conn.close()

    return render_template("register.html", error=error)


# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/")

    user_id = session["user_id"]

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT ingredient,quantity FROM inventory WHERE user_id=?",
        (user_id,)
    )

    inventory = cursor.fetchall()

    ingredients = len(inventory)
    chart_labels = [i["ingredient"] for i in inventory]
    chart_values = [i["quantity"] for i in inventory]

    cursor.execute(
        "SELECT COUNT(*) as count FROM dishes WHERE user_id=?",
        (user_id,)
    )

    dishes_count = cursor.fetchone()["count"]

    conn.close()

    return render_template(
        "dashboard.html",
        ingredients=ingredients,
        dishes=dishes_count,
        chart_labels=chart_labels,
        chart_values=chart_values
    )


# ---------------- INVENTORY ----------------

@app.route("/inventory", methods=["GET", "POST"])
def inventory():
    if "user_id" not in session:
        return redirect("/")

    user_id = session["user_id"]

    conn = connect_db()
    cursor = conn.cursor()

    if request.method == "POST":
        ingredient = request.form["ingredient"].strip().lower()
        quantity = float(request.form["quantity"])

        cursor.execute(
            "SELECT * FROM inventory WHERE user_id=? AND LOWER(ingredient)=LOWER(?)",
            (user_id, ingredient)
        )

        exists = cursor.fetchone()

        if exists:
            cursor.execute(
                "UPDATE inventory SET quantity = quantity + ? WHERE user_id=? AND LOWER(ingredient)=LOWER(?)",
                (quantity, user_id, ingredient)
            )
        else:
            cursor.execute(
                "INSERT INTO inventory(user_id,ingredient,quantity) VALUES(?,?,?)",
                (user_id, ingredient, quantity)
            )

        conn.commit()

    cursor.execute(
        "SELECT ingredient,quantity FROM inventory WHERE user_id=?",
        (user_id,)
    )

    items = cursor.fetchall()
    conn.close()

    return render_template("inventory.html", inventory=items)


# ---------------- DISHES ----------------

@app.route("/dishes", methods=["GET", "POST"])
def dishes():
    if "user_id" not in session:
        return redirect("/")

    user_id = session["user_id"]
    conn = connect_db()
    cursor = conn.cursor()

    if request.method == "POST":
        dish_name = request.form["dish_name"].strip().lower()
        ingredients = request.form.getlist("ingredient")
        quantities = request.form.getlist("quantity_per_person")

        cursor.execute(
            "SELECT id FROM dishes WHERE user_id=? AND LOWER(dish_name)=?",
            (user_id, dish_name)
        )

        dish = cursor.fetchone()

        if dish:
            dish_id = dish["id"]
        else:
            cursor.execute(
                "INSERT INTO dishes(user_id,dish_name) VALUES(?,?)",
                (user_id, dish_name)
            )
            conn.commit()
            dish_id = cursor.lastrowid

        for ing, qty in zip(ingredients, quantities):
            cursor.execute(
                "INSERT INTO dish_ingredients VALUES (NULL, ?, ?, ?)",
                (dish_id, ing.strip().lower(), float(qty))
            )

        conn.commit()

    cursor.execute("SELECT id,dish_name FROM dishes WHERE user_id=?", (user_id,))
    dish_rows = cursor.fetchall()

    dish_list = []

    for d in dish_rows:
        cursor.execute(
            "SELECT ingredient, quantity_per_person FROM dish_ingredients WHERE dish_id=?",
            (d["id"],)
        )

        dish_list.append({
            "id": d["id"],
            "dish_name": d["dish_name"],
            "ingredients": cursor.fetchall()
        })

    conn.close()

    return render_template("dishes.html", dishes=dish_list)


# ---------------- AVAILABILITY ----------------

@app.route("/availability", methods=["GET", "POST"])
def availability():
    if "user_id" not in session:
        return redirect("/")

    user_id = session["user_id"]
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT id,dish_name FROM dishes WHERE user_id=?", (user_id,))
    dishes = cursor.fetchall()

    result = None
    missing = None

    if request.method == "POST":
        dish_id = request.form["dish_id"]
        people = int(request.form["people"])

        _, result, missing = check_availability(user_id, dish_id, people)

    conn.close()

    return render_template("availability.html", dishes=dishes, result=result, missing=missing)


# ---------------- COOK ----------------

@app.route("/cook", methods=["POST"])
def cook():
    if "user_id" not in session:
        return redirect("/")

    user_id = session["user_id"]
    dish_id = request.form["dish_id"]
    people = int(request.form["people"])

    cook_dish(user_id, dish_id, people)

    flash("Dish cooked successfully 🍳", "success")

    return redirect("/dashboard")


# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ---------------- RUN ----------------

if __name__ == "__main__":
    fix_store_prices_table()
    normalize_database()
    app.run(debug=True)