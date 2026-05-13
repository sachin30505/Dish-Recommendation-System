import sqlite3

conn = sqlite3.connect("dishreco.db")
cursor = conn.cursor()

cursor.execute("DELETE FROM store_prices")

cursor.executescript("""

INSERT INTO store_prices VALUES
('Amazon','egg',6),
('BigBasket','egg',5),
('LocalStore','egg',8),

('Amazon','milk',28),
('BigBasket','milk',30),
('LocalStore','milk',31),

('Amazon','salt',9),
('BigBasket','salt',8),
('LocalStore','salt',10),

('Amazon','oil',118),
('BigBasket','oil',125),
('LocalStore','oil',120),

('Amazon','onion',40),
('BigBasket','onion',35),
('LocalStore','onion',38);

""")

conn.commit()
conn.close()

print("Store prices updated successfully")