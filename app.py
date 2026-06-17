from flask import Flask, render_template, request, jsonify, redirect, url_for
import sqlite3
import os

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('clothing.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS products
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL,
                  category TEXT,
                  price REAL,
                  stock INTEGER)''')
    c.execute('''CREATE TABLE IF NOT EXISTS customers
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL,
                  email TEXT,
                  phone TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS orders
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  customer_id INTEGER,
                  product_id INTEGER,
                  quantity INTEGER,
                  total REAL,
                  date TEXT)''')
    conn.commit()
    conn.close()

@app.route('/')
def dashboard():
    conn = sqlite3.connect('clothing.db')
    c = conn.cursor()
    c.execute('SELECT COUNT(*) FROM products')
    products_count = c.fetchone()[0]
    c.execute('SELECT COUNT(*) FROM customers')
    customers_count = c.fetchone()[0]
    c.execute('SELECT COUNT(*) FROM orders')
    orders_count = c.fetchone()[0]
    c.execute('SELECT SUM(total) FROM orders')
    total_revenue = c.fetchone()[0] or 0
    conn.close()
    return render_template('dashboard.html',
                           products=products_count,
                           customers=customers_count,
                           orders=orders_count,
                           revenue=total_revenue)

@app.route('/products')
def products():
    conn = sqlite3.connect('clothing.db')
    c = conn.cursor()
    c.execute('SELECT * FROM products')
    products = c.fetchall()
    conn.close()
    return render_template('products.html', products=products)

@app.route('/products/add', methods=['POST'])
def add_product():
    name = request.form['name']
    category = request.form['category']
    price = request.form['price']
    stock = request.form['stock']
    conn = sqlite3.connect('clothing.db')
    c = conn.cursor()
    c.execute('INSERT INTO products (name, category, price, stock) VALUES (?, ?, ?, ?)',
              (name, category, price, stock))
    conn.commit()
    conn.close()
    return redirect(url_for('products'))

@app.route('/customers')
def customers():
    conn = sqlite3.connect('clothing.db')
    c = conn.cursor()
    c.execute('SELECT * FROM customers')
    customers = c.fetchall()
    conn.close()
    return render_template('customers.html', customers=customers)

@app.route('/customers/add', methods=['POST'])
def add_customer():
    name = request.form['name']
    email = request.form['email']
    phone = request.form['phone']
    conn = sqlite3.connect('clothing.db')
    c = conn.cursor()
    c.execute('INSERT INTO customers (name, email, phone) VALUES (?, ?, ?)',
              (name, email, phone))
    conn.commit()
    conn.close()
    return redirect(url_for('customers'))

@app.route('/orders')
def orders():
    conn = sqlite3.connect('clothing.db')
    c = conn.cursor()
    c.execute('''SELECT orders.id, customers.name, products.name,
                 orders.quantity, orders.total, orders.date
                 FROM orders
                 JOIN customers ON orders.customer_id = customers.id
                 JOIN products ON orders.product_id = products.id''')
    orders = c.fetchall()
    c.execute('SELECT * FROM customers')
    customers = c.fetchall()
    c.execute('SELECT * FROM products')
    products = c.fetchall()
    conn.close()
    return render_template('orders.html', orders=orders,
                           customers=customers, products=products)

@app.route('/orders/add', methods=['POST'])
def add_order():
    customer_id = request.form['customer_id']
    product_id = request.form['product_id']
    quantity = int(request.form['quantity'])
    conn = sqlite3.connect('clothing.db')
    c = conn.cursor()
    c.execute('SELECT price FROM products WHERE id = ?', (product_id,))
    price = c.fetchone()[0]
    total = price * quantity
    from datetime import datetime
    date = datetime.now().strftime('%Y-%m-%d')
    c.execute('INSERT INTO orders (customer_id, product_id, quantity, total, date) VALUES (?, ?, ?, ?, ?)',
              (customer_id, product_id, quantity, total, date))
    conn.commit()
    conn.close()
    return redirect(url_for('orders'))

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)