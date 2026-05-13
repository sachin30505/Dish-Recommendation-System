from database.database import connect_db


def add_dish(user_id, dish_name):

    conn = connect_db()
    cursor = conn.cursor()

    dish_name = dish_name.lower()

    cursor.execute(
        """
        SELECT id
        FROM dishes
        WHERE user_id=? AND lower(dish_name)=?
        """,
        (user_id, dish_name)
    )

    exists = cursor.fetchone()

    if exists:
        conn.close()
        return False

    cursor.execute(
        """
        INSERT INTO dishes(user_id, dish_name)
        VALUES(?,?)
        """,
        (user_id, dish_name)
    )

    conn.commit()
    conn.close()

    return True


def get_dishes(user_id):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, dish_name
        FROM dishes
        WHERE user_id=?
        """,
        (user_id,)
    )

    dishes = cursor.fetchall()

    conn.close()

    return dishes