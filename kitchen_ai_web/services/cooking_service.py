import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_NAME = os.path.join(BASE_DIR, "dishreco.db")


def connect_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


# -------------------------------------------------
# CHECK AVAILABILITY
# -------------------------------------------------

def check_availability(user_id, dish_id, people):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT ingredient, quantity_per_person
        FROM dish_ingredients
        WHERE dish_id=?
        """,
        (dish_id,)
    )

    ingredients = cursor.fetchall()

    result = []
    missing = []
    enough = True

    for item in ingredients:

        ingredient_name = item["ingredient"].lower()
        quantity_per_person = float(item["quantity_per_person"])

        required = quantity_per_person * float(people)

        cursor.execute(
            """
            SELECT quantity
            FROM inventory
            WHERE user_id=? AND LOWER(ingredient)=LOWER(?)
            """,
            (user_id, ingredient_name)
        )

        row = cursor.fetchone()

        available = float(row["quantity"]) if row else 0

        result.append({
            "ingredient": ingredient_name,
            "required": round(required, 2),
            "available": round(available, 2)
        })

        if available < required:

            enough = False

            missing_qty = required - available

            missing.append({
                "ingredient": ingredient_name,
                "missing_quantity": round(missing_qty, 2)
            })

    conn.close()

    return enough, result, missing


# -------------------------------------------------
# COOK DISH
# -------------------------------------------------

def cook_dish(user_id, dish_id, people):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT ingredient, quantity_per_person
        FROM dish_ingredients
        WHERE dish_id=?
    """, (dish_id,))

    ingredients = cursor.fetchall()

    for item in ingredients:
        ing = item["ingredient"].strip().lower()   # 🔥 FIX HERE
        required = item["quantity_per_person"] * people

        cursor.execute("""
            UPDATE inventory
            SET quantity = quantity - ?
            WHERE user_id=? AND LOWER(ingredient)=LOWER(?)
        """, (required, user_id, ing))

    # prevent negative values (user-specific)
    cursor.execute("""
        UPDATE inventory
        SET quantity = 0
        WHERE user_id=? AND quantity < 0
    """, (user_id,))

    conn.commit()
    conn.close()