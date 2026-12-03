import sqlite3
from flask import request

con = sqlite3.connect("test.db")

# Safe: fixed value passed as a parameter
con.execute("SELECT * FROM products LIMIT ?", (10,))

# Safe: user input passed as a parameter
query = "SELECT * FROM users WHERE name = ?"
con.execute(query, (request.args["name"],))
