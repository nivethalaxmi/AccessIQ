import sqlite3
from datetime import datetime


def log(username, question, route):
    con = sqlite3.connect("company.db")
    con.execute("CREATE TABLE IF NOT EXISTS audit (time TEXT, username TEXT, question TEXT, route TEXT)")
    con.execute("INSERT INTO audit VALUES (?,?,?,?)",
                (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), username, question, route))
    con.commit()
    con.close()


def recent(limit=20):
    con = sqlite3.connect("company.db")
    con.row_factory = sqlite3.Row
    rows = con.execute("SELECT * FROM audit ORDER BY rowid DESC LIMIT ?", (limit,)).fetchall()
    con.close()
    result = []
    for row in rows:
        result.append(dict(row))
    return result
