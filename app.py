import os, random, string
import psycopg
from psycopg.rows import dict_row
from flask import Flask, render_template, request, jsonify, abort
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
FIELDS = ["product_name", "category", "supplier_contact", "supplier_email", "product_code"]

def db():
    keys = {"dbname": "db_name", "user": "db_user", "password": "db_password", "host": "db_host", "port": "db_port"}
    return psycopg.connect(row_factory=dict_row, **{k: os.getenv(v) for k, v in keys.items()})

def fail(msg, code=400):
    abort(app.make_response((jsonify(error=msg), code)))

def body():
    return request.get_json() if request.is_json else fail("Send JSON", 415)

def positive(value):
    try:
        n = int(str(value))
    except ValueError:
        fail("Enter a whole number")
    return n if n > 0 else fail("Number must be above zero")

def details(cur, pid=0):
    data = body()
    v = [str(data.get(f, "")).strip() for f in FIELDS]
    if not all(v): fail("Fill in every field")
    if not v[3].endswith("@gmail.com"): fail("Enter a valid @gmail.com email")
    cur.execute("SELECT 1 FROM inventory WHERE product_code=%s AND product_id::bigint<>%s", (v[4], pid))
    if cur.fetchone(): fail("Product code already exists")
    return v

@app.route("/")
def home():
    return render_template("dashboard.html")

@app.get("/api/data")
def data():
    with db() as c, c.cursor() as cur:
        products = cur.execute("SELECT * FROM inventory ORDER BY product_name").fetchall()
        sales = cur.execute("SELECT product_name, quantity, to_char(sold_at,'DD Mon, HH24:MI') AS at FROM sales ORDER BY sold_at DESC LIMIT 100").fetchall()
        total = cur.execute("SELECT COALESCE(SUM(quantity),0) AS n FROM sales").fetchone()["n"]
    return jsonify(products=products, sales=sales, sold=total)

@app.post("/api/products")
def add():
    qty = positive(body().get("quantity"))
    with db() as c, c.cursor() as cur:
        v = details(cur)
        pid = int("".join(random.choices(string.digits, k=9)))
        cur.execute("INSERT INTO inventory (product_id, product_name, category, supplier_contact, supplier_email, product_code, quantity) VALUES (%s,%s,%s,%s,%s,%s,%s)", (pid, *v, qty))
    return jsonify(message=f"Product added. ID {pid}")

@app.put("/api/products/<int:pid>")
def update(pid):
    with db() as c, c.cursor() as cur:
        v = details(cur, pid)
        cur.execute("UPDATE inventory SET product_name=%s, category=%s, supplier_contact=%s, supplier_email=%s, product_code=%s WHERE product_id=%s", (*v, pid))
        if not cur.rowcount: fail("Product not found", 404)
    return jsonify(message="Changes saved")

@app.delete("/api/products/<int:pid>")
def delete(pid):
    with db() as c:
        if not c.execute("DELETE FROM inventory WHERE product_id=%s", (pid,)).rowcount: fail("Product not found", 404)
    return jsonify(message="Product deleted")

@app.post("/api/products/<int:pid>/<any(add,remove,sell):action>")
def stock(pid, action):
    qty = positive(body().get("quantity"))
    change = qty if action == "add" else -qty
    with db() as c, c.cursor() as cur:
        # single statement, so two sales can't oversell
        row = cur.execute("UPDATE inventory SET quantity=quantity+%s WHERE product_id=%s AND quantity+%s>=0 RETURNING product_name", (change, pid, change)).fetchone()
        if not row: fail("Not enough stock, or product not found")
        if action == "sell":
            cur.execute("INSERT INTO sales (product_name, quantity) VALUES (%s,%s)", (row["product_name"], qty))
    return jsonify(message={"add": "Stock added", "remove": "Stock removed", "sell": "Sale confirmed"}[action])

def init_db():
    with db() as c:
        c.execute("CREATE TABLE IF NOT EXISTS inventory (product_id INT PRIMARY KEY, product_name TEXT, category TEXT, supplier_contact TEXT, supplier_email TEXT, product_code TEXT, quantity INT)")
        c.execute("CREATE TABLE IF NOT EXISTS sales (id SERIAL PRIMARY KEY, product_name TEXT, quantity INT, sold_at TIMESTAMP DEFAULT now())")

init_db()  # runs under gunicorn too

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")
