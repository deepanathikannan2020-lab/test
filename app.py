from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from database import init_db, get_db
import datetime, random, string

app = Flask(__name__)
app.secret_key = 'grocery_secret_key_2024'

# ─── Auth ────────────────────────────────────────────────────────────────────

@app.route('/', methods=['GET', 'POST'])
def login():
    if 'logged_in' in session:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        if username == 'kannan' and password == '5143':
            session['logged_in'] = True
            session['username'] = username
            flash('Welcome back! 👋', 'success')
            return redirect(url_for('dashboard'))
        flash('Invalid credentials. Try tvs 50', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login'))

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

# ─── Dashboard ───────────────────────────────────────────────────────────────

@app.route('/dashboard')
@login_required
def dashboard():
    db = get_db()
    total_products  = db.execute('SELECT COUNT(*) FROM products').fetchone()[0]
    low_stock       = db.execute('SELECT COUNT(*) FROM products WHERE stock < 10').fetchone()[0]
    total_bills     = db.execute('SELECT COUNT(*) FROM bills').fetchone()[0]
    today           = datetime.date.today().isoformat()
    today_sales     = db.execute(
        'SELECT COALESCE(SUM(grand_total),0) FROM bills WHERE DATE(created_at)=?', (today,)
    ).fetchone()[0]
    recent_bills    = db.execute(
        'SELECT * FROM bills ORDER BY created_at DESC LIMIT 5'
    ).fetchall()
    return render_template('dashboard.html',
        total_products=total_products, low_stock=low_stock,
        total_bills=total_bills, today_sales=today_sales,
        recent_bills=recent_bills)

# ─── Products ────────────────────────────────────────────────────────────────

@app.route('/products')
@login_required
def products():
    db = get_db()
    q   = request.args.get('q', '').strip()
    cat = request.args.get('category', '').strip()
    sql = 'SELECT * FROM products WHERE 1=1'
    params = []
    if q:
        sql += ' AND (name LIKE ? OR category LIKE ?)'
        params += [f'%{q}%', f'%{q}%']
    if cat:
        sql += ' AND category=?'
        params.append(cat)
    sql += ' ORDER BY category, name'
    items = db.execute(sql, params).fetchall()
    categories = [r[0] for r in db.execute(
        'SELECT DISTINCT category FROM products ORDER BY category').fetchall()]
    return render_template('products.html', products=items, categories=categories, q=q, selected_cat=cat)

@app.route('/products/add', methods=['POST'])
@login_required
def add_product():
    db = get_db()
    name     = request.form['name'].strip()
    category = request.form['category'].strip()
    price    = float(request.form['price'])
    stock    = int(request.form['stock'])
    unit     = request.form.get('unit', 'pcs').strip()
    db.execute(
        'INSERT INTO products (name, category, price, stock, unit) VALUES (?,?,?,?,?)',
        (name, category, price, stock, unit))
    db.commit()
    flash(f'"{name}" added successfully!', 'success')
    return redirect(url_for('products'))

@app.route('/products/edit/<int:pid>', methods=['POST'])
@login_required
def edit_product(pid):
    db = get_db()
    name     = request.form['name'].strip()
    category = request.form['category'].strip()
    price    = float(request.form['price'])
    stock    = int(request.form['stock'])
    unit     = request.form.get('unit', 'pcs').strip()
    db.execute(
        'UPDATE products SET name=?, category=?, price=?, stock=?, unit=? WHERE id=?',
        (name, category, price, stock, unit, pid))
    db.commit()
    flash(f'"{name}" updated!', 'success')
    return redirect(url_for('products'))

@app.route('/products/delete/<int:pid>', methods=['POST'])
@login_required
def delete_product(pid):
    db = get_db()
    db.execute('DELETE FROM products WHERE id=?', (pid,))
    db.commit()
    flash('Product deleted.', 'warning')
    return redirect(url_for('products'))

# ─── Billing ─────────────────────────────────────────────────────────────────

@app.route('/billing')
@login_required
def billing():
    db = get_db()
    products = db.execute(
        'SELECT * FROM products WHERE stock > 0 ORDER BY category, name'
    ).fetchall()
    bill_no = 'BILL-' + ''.join(random.choices(string.digits, k=6))
    return render_template('billing.html', products=products, bill_no=bill_no)

@app.route('/api/product/<int:pid>')
@login_required
def api_product(pid):
    db  = get_db()
    row = db.execute('SELECT * FROM products WHERE id=?', (pid,)).fetchone()
    if not row:
        return jsonify({'error': 'Not found'}), 404
    return jsonify({'id': row['id'], 'name': row['name'],
                    'price': row['price'], 'stock': row['stock'], 'unit': row['unit']})

@app.route('/billing/save', methods=['POST'])
@login_required
def save_bill():
    db          = get_db()
    data        = request.get_json()
    bill_no     = data['bill_no']
    customer    = data.get('customer', 'Walk-in Customer').strip() or 'Walk-in Customer'
    items       = data['items']      # [{product_id, name, qty, price, total}]
    grand_total = data['grand_total']

    if not items:
        return jsonify({'error': 'No items in bill'}), 400

    # Stock validation
    for item in items:
        row = db.execute('SELECT stock FROM products WHERE id=?', (item['product_id'],)).fetchone()
        if not row or row['stock'] < item['qty']:
            return jsonify({'error': f'Insufficient stock for {item["name"]}'}), 400

    # Save bill header
    db.execute(
        'INSERT INTO bills (bill_no, customer_name, grand_total) VALUES (?,?,?)',
        (bill_no, customer, grand_total))
    bill_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]

    # Save items & reduce stock
    for item in items:
        db.execute(
            'INSERT INTO bill_items (bill_id, product_id, product_name, qty, price, total) VALUES (?,?,?,?,?,?)',
            (bill_id, item['product_id'], item['name'], item['qty'], item['price'], item['total']))
        db.execute('UPDATE products SET stock = stock - ? WHERE id=?',
                   (item['qty'], item['product_id']))

    db.commit()
    return jsonify({'success': True, 'bill_id': bill_id})

# ─── Invoice ─────────────────────────────────────────────────────────────────

@app.route('/invoice/<int:bill_id>')
@login_required
def invoice(bill_id):
    db   = get_db()
    bill = db.execute('SELECT * FROM bills WHERE id=?', (bill_id,)).fetchone()
    if not bill:
        flash('Bill not found.', 'danger')
        return redirect(url_for('bill_history'))
    items = db.execute('SELECT * FROM bill_items WHERE bill_id=?', (bill_id,)).fetchall()
    return render_template('invoice.html', bill=bill, items=items)

# ─── Bill History ─────────────────────────────────────────────────────────────

@app.route('/history')
@login_required
def bill_history():
    db    = get_db()
    page  = int(request.args.get('page', 1))
    per   = 15
    q     = request.args.get('q', '').strip()
    date  = request.args.get('date', '').strip()
    sql   = 'SELECT * FROM bills WHERE 1=1'
    params = []
    if q:
        sql += ' AND (bill_no LIKE ? OR customer_name LIKE ?)'
        params += [f'%{q}%', f'%{q}%']
    if date:
        sql += ' AND DATE(created_at)=?'
        params.append(date)
    total = db.execute(sql.replace('SELECT *', 'SELECT COUNT(*)'), params).fetchone()[0]
    sql  += f' ORDER BY created_at DESC LIMIT {per} OFFSET {(page-1)*per}'
    bills = db.execute(sql, params).fetchall()
    return render_template('bill_history.html', bills=bills, page=page,
                           total=total, per=per, q=q, date=date)

# ─── Run ─────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
