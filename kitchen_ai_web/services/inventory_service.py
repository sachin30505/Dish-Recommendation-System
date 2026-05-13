from database.database import connect_db


def add_ingredient(user_id, ingredient, quantity):

    conn = connect_db()
    cursor = conn.cursor()

    ingredient = ingredient.lower()

    cursor.execute(
        """
        SELECT ingredient
        FROM inventory
        WHERE user_id=? AND lower(ingredient)=?
        """,
        (user_id, ingredient)
    )

    exists = cursor.fetchone()

    if not exists:

        cursor.execute(
            """
            INSERT INTO inventory(user_id, ingredient, quantity)
            VALUES(?,?,?)
            """,
            (user_id, ingredient, quantity)
        )

        conn.commit()

    conn.close()


def update_quantity(user_id, ingredient, quantity):

    conn = connect_db()
    cursor = conn.cursor()

    ingredient = ingredient.lower()

    cursor.execute(
        """
        UPDATE inventory
        SET quantity=?
        WHERE user_id=? AND lower(ingredient)=?
        """,
        (quantity, user_id, ingredient)
    )

    conn.commit()
    conn.close()


def get_inventory(user_id):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT ingredient, quantity
        FROM inventory
        WHERE user_id=?
        """,
        (user_id,)
    )

    items = cursor.fetchall()

    conn.close()

    return items