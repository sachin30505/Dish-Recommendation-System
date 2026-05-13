import sqlite3

conn = sqlite3.connect("dishreco.db")
cursor = conn.cursor()

data = [

("Amazon","egg",7),
("Amazon","milk",30),
("Amazon","salt",10),
("Amazon","oil",120),
("Amazon","onion",40),

("BigBasket","egg",6),
("BigBasket","milk",32),
("BigBasket","salt",9),
("BigBasket","oil",125),
("BigBasket","onion",35),

("LocalStore","egg",5),
("LocalStore","milk",34),
("LocalStore","salt",8),
("LocalStore","oil",118),
("LocalStore","onion",33)

]

cursor.executemany(
"""
INSERT INTO store_prices(store,ingredient,price)
VALUES(?,?,?)
""",
data
)

conn.commit()
conn.close()

print("Store price data loaded successfully")