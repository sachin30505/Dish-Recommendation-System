import sqlite3

conn = sqlite3.connect("dishreco.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM store_prices")

rows = cursor.fetchall()

for r in rows:
    print(r)

conn.close()