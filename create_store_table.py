import sqlite3

conn = sqlite3.connect("dishreco.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS store_prices(
    store TEXT,
    ingredient TEXT,
    price INTEGER
)
""")

conn.commit()
conn.close()

print("store_prices table created successfully")