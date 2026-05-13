import sqlite3, os

DB_PATH = os.path.join(os.path.dirname(__file__), 'grocery.db')

SCHEMA = '''
CREATE TABLE IF NOT EXISTS products (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    name     TEXT    NOT NULL,
    category TEXT    NOT NULL DEFAULT 'General',
    price    REAL    NOT NULL,
    stock    INTEGER NOT NULL DEFAULT 0,
    unit     TEXT    NOT NULL DEFAULT 'pcs',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS bills (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    bill_no       TEXT    NOT NULL UNIQUE,
    customer_name TEXT    NOT NULL DEFAULT 'Walk-in Customer',
    grand_total   REAL    NOT NULL,
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS bill_items (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    bill_id      INTEGER NOT NULL REFERENCES bills(id),
    product_id   INTEGER REFERENCES products(id),
    product_name TEXT NOT NULL,
    qty          INTEGER NOT NULL,
    price        REAL    NOT NULL,
    total        REAL    NOT NULL
);
'''

SAMPLE_DATA = [
    # Fruits & Vegetables
    ('Apple',           'Fruits & Vegetables', 180.00, 50,  'kg'),
    ('Banana',          'Fruits & Vegetables',  60.00, 80,  'dozen'),
    ('Tomato',          'Fruits & Vegetables',  40.00, 60,  'kg'),
    ('Onion',           'Fruits & Vegetables',  35.00, 100, 'kg'),
    ('Potato',          'Fruits & Vegetables',  30.00, 100, 'kg'),
    ('Carrot',          'Fruits & Vegetables',  50.00, 40,  'kg'),
    ('Spinach',         'Fruits & Vegetables',  20.00, 30,  'bunch'),
    ('Capsicum',        'Fruits & Vegetables',  80.00, 25,  'kg'),
    # Dairy
    ('Milk (1L)',        'Dairy',                62.00, 50,  'pcs'),
    ('Curd (500g)',      'Dairy',                45.00, 30,  'pcs'),
    ('Paneer (200g)',    'Dairy',                95.00, 20,  'pcs'),
    ('Butter (100g)',    'Dairy',                55.00, 25,  'pcs'),
    ('Cheese (200g)',    'Dairy',               120.00, 15,  'pcs'),
    # Grains & Pulses
    ('Rice (1kg)',       'Grains & Pulses',      70.00, 80,  'pcs'),
    ('Wheat Flour (1kg)','Grains & Pulses',      45.00, 60,  'pcs'),
    ('Toor Dal (500g)', 'Grains & Pulses',       65.00, 40,  'pcs'),
    ('Chana Dal (500g)','Grains & Pulses',       58.00, 35,  'pcs'),
    ('Moong Dal (500g)','Grains & Pulses',       72.00, 30,  'pcs'),
    # Spices
    ('Turmeric Powder', 'Spices',                25.00, 50,  'pcs'),
    ('Red Chilli Powder','Spices',               30.00, 50,  'pcs'),
    ('Cumin Seeds',     'Spices',                35.00, 40,  'pcs'),
    ('Coriander Powder','Spices',                28.00, 45,  'pcs'),
    ('Garam Masala',    'Spices',                45.00, 30,  'pcs'),
    # Beverages
    ('Tea (250g)',       'Beverages',            90.00, 30,  'pcs'),
    ('Coffee (100g)',    'Beverages',           110.00, 20,  'pcs'),
    ('Bournvita (500g)', 'Beverages',           235.00, 15,  'pcs'),
    ('Cold Drink (750ml)','Beverages',           40.00, 48,  'pcs'),
    ('Fruit Juice (1L)', 'Beverages',           110.00, 24,  'pcs'),
    # Snacks
    ('Biscuits (Parle-G)','Snacks',             10.00, 100, 'pcs'),
    ('Chips (Lays)',     'Snacks',               20.00, 50,  'pcs'),
    ('Namkeen (200g)',   'Snacks',               40.00, 30,  'pcs'),
    ('Bread (400g)',     'Snacks',               40.00, 25,  'pcs'),
    # Oils & Condiments
    ('Sunflower Oil (1L)','Oils & Condiments',  135.00, 30,  'pcs'),
    ('Mustard Oil (1L)', 'Oils & Condiments',   140.00, 25,  'pcs'),
    ('Salt (1kg)',       'Oils & Condiments',    20.00, 80,  'pcs'),
    ('Sugar (1kg)',      'Oils & Condiments',    45.00, 70,  'pcs'),
    ('Tomato Ketchup',  'Oils & Condiments',     85.00, 20,  'pcs'),
    # Household
    ('Soap (Lux)',       'Household',            40.00, 60,  'pcs'),
    ('Detergent (500g)', 'Household',            90.00, 30,  'pcs'),
    ('Toothpaste (100g)','Household',            65.00, 40,  'pcs'),
    ('Shampoo (200ml)', 'Household',            150.00, 20,  'pcs'),
]


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.executescript(SCHEMA)
    # Seed only if empty
    if conn.execute('SELECT COUNT(*) FROM products').fetchone()[0] == 0:
        conn.executemany(
            'INSERT INTO products (name, category, price, stock, unit) VALUES (?,?,?,?,?)',
            SAMPLE_DATA)
        conn.commit()
        print(f'✅  Seeded {len(SAMPLE_DATA)} products.')
    conn.close()
    print('✅  Database ready.')
