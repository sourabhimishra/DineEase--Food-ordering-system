from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL

app = Flask(__name__)
app.secret_key = 'dineease_secret_key'

app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'ripan'
app.config['MYSQL_DB'] = 'dineease'
app.config['MYSQL_CURSORCLASS'] = 'DictCursor'

mysql = MySQL(app)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        contact = request.form['contact']
        address = request.form['address']

        cur = mysql.connection.cursor()

        cur.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cur.fetchone()

        if user:
            flash("Email already registered. Try logging in.", "danger")
            return redirect(url_for('signup'))

        cur.execute("""
            INSERT INTO users (name, email, password, contact, address)
            VALUES (%s, %s, %s, %s, %s)
        """, (name, email, password, contact, address))

        mysql.connection.commit()
        cur.close()

        flash("Signup successful. Please login.", "success")
        return redirect(url_for('login'))

    return render_template('signup.html')


# -------- LOGIN --------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        cur = mysql.connection.cursor()
        cur.execute(
            "SELECT * FROM users WHERE email=%s AND password=%s", 
            (email, password)
        )
        user = cur.fetchone()
        cur.close()

        if user:
            session['email'] = user['email']
            session['name'] = user['name']
            session['user_id'] = user['id']

            flash("Login successful!", "success")
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid email or password", "danger")
            return render_template('login.html')

    # ✅ THIS IS VERY IMPORTANT
    return render_template('login.html')

# -------- DASHBOARD --------
@app.route('/dashboard')
def dashboard():
    if 'email' not in session:
        return redirect(url_for('login'))

    return render_template('dashboard.html', name=session['name'], email=session['email'])


@app.route('/profile')
def profile():
    if 'email' not in session:
        flash("Please login first", "warning")
        return redirect(url_for('login'))

    email = session['email']

    cur = mysql.connection.cursor()
    cur.execute("SELECT name, email, contact, address FROM users WHERE email = %s", (email,))
    user = cur.fetchone()
    cur.close()

    return render_template('profile.html', user=user)

@app.route('/menu')
def menu():
    if 'email' not in session:
        flash("Please log in first", "warning")
        return redirect(url_for('login'))

    cur = mysql.connection.cursor()
    cur.execute("SELECT id, name, category, type, price, image_url FROM menu")
    menu_items = cur.fetchall()
    cur.close()

    categories = {}
    for item in menu_items:
        category = item['category']
        if category not in categories:
            categories[category] = {'Veg': [], 'Non-Veg': []}
        categories[category][item['type']].append(item)

    return render_template('menu.html', categories=categories)

@app.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    if 'email' not in session:
        flash("Please login first", "warning")
        return redirect(url_for('login'))

    item_id = request.form['item_id']
    quantity = int(request.form['quantity'])
    price = float(request.form['price'])

    if 'cart' not in session:
        session['cart'] = []

    session['cart'].append({
        'item_id': item_id,
        'quantity': quantity,
        'price': price,
        'total': quantity * price
    })

    session.modified = True
    flash("Item added to cart", "success")
    return redirect(url_for('menu'))

@app.route('/cart')
def cart():
    if 'email' not in session:
        return redirect(url_for('login'))

    cart_items = session.get('cart', [])
    total_amount = sum(item['total'] for item in cart_items)

    return render_template('cart.html', cart=cart_items, total=total_amount)
@app.route('/remove_from_cart/<item_id>', methods=['POST'])
def remove_from_cart(item_id):
    
    cart = session.get('cart', [])
    if not cart:
        flash("Cart is empty.", "warning")
        return redirect(url_for('cart'))

    
    new_cart = [it for it in cart if str(it.get('item_id')) != str(item_id)]


    if len(new_cart) != len(cart):
        session['cart'] = new_cart
        session.modified = True
        flash("Item removed from cart.", "success")
    else:
        flash("Item not found in cart.", "warning")

    return redirect(url_for('cart'))
@app.route('/place_order', methods=['POST'])
def place_order():
    if 'email' not in session:
        return redirect(url_for('login'))

    email = session['email']


    cur = mysql.connection.cursor()
    cur.execute("SELECT name, email, contact, address FROM users WHERE email=%s", (email,))
    user = cur.fetchone()
    cur.close()

    cart = session.get('cart', [])

    if not cart:
        flash("Your cart is empty!", "warning")
        return redirect(url_for('menu'))

    total_amount = sum(item['total'] for item in cart)

    return render_template('checkout.html',user=user, cart=cart, total=total_amount)
@app.route('/payment', methods=['POST'])
def payment():
    method = request.form['payment_method']

    session.pop('cart', None)

    flash(f"Order placed successfully using {method.upper()}!", "success")
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully", "info")
    return redirect(url_for('home'))


if __name__ == '__main__':
    app.run(debug=True)