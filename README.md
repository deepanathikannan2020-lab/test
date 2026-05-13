# 🛒 kannan store — Mini Grocery Shop Billing System

A lightweight, production-ready grocery billing system built with Python Flask.

---

## 📋 Features

- ✅ Login / Logout (admin panel)
- ✅ Dashboard with today's sales, total bills, low stock alerts
- ✅ Product management (add / edit / delete / search / filter by category)
- ✅ Live billing page — search products, set quantities, auto-calculate totals
- ✅ Stock auto-deduction after billing
- ✅ Printable invoice with shop branding
- ✅ Bill history with search & date filter
- ✅ 40 pre-loaded sample grocery products

---

## 🗂 Project Structure

```
grocery_shop/
├── app.py            ← Flask routes & logic
├── database.py       ← SQLite schema + seed data
├── grocery.db        ← Auto-created on first run
├── requirements.txt
├── README.md
├── static/
│   ├── css/style.css
│   └── js/billing.js
└── templates/
    ├── base.html
    ├── login.html
    ├── dashboard.html
    ├── products.html
    ├── billing.html
    ├── bill_history.html
    └── invoice.html
```

---

## 🚀 Installation & Run

### 1. Install Python (3.8+)
Download from https://python.org

### 2. Install Flask
```bash
pip install -r requirements.txt
```

### 3. Run the app
```bash
python app.py
```

### 4. Open in browser
```
http://localhost:5000
```

---

## 🔐 Default Login

| Field    | Value      |
|----------|------------|
| Username | `kannan`    |
| Password | `5143` |

---

## 🗄 Database Schema

### `products`
| Column     | Type    | Description           |
|------------|---------|-----------------------|
| id         | INTEGER | Primary key           |
| name       | TEXT    | Product name          |
| category   | TEXT    | Category              |
| price      | REAL    | Price in ₹            |
| stock      | INTEGER | Available quantity    |
| unit       | TEXT    | kg / pcs / L etc.     |

### `bills`
| Column        | Type    | Description           |
|---------------|---------|-----------------------|
| id            | INTEGER | Primary key           |
| bill_no       | TEXT    | Unique bill number    |
| customer_name | TEXT    | Customer name         |
| grand_total   | REAL    | Total amount          |
| created_at    | DATETIME| Timestamp             |

### `bill_items`
| Column       | Type    | Description           |
|--------------|---------|-----------------------|
| id           | INTEGER | Primary key           |
| bill_id      | INTEGER | FK → bills.id         |
| product_id   | INTEGER | FK → products.id      |
| product_name | TEXT    | Snapshot of name      |
| qty          | INTEGER | Quantity billed       |
| price        | REAL    | Unit price            |
| total        | REAL    | qty × price           |

---

## 📄 Pages

| Route       | Page           |
|-------------|----------------|
| `/`         | Login          |
| `/dashboard`| Dashboard      |
| `/billing`  | New Bill       |
| `/products` | Products       |
| `/history`  | Bill History   |
| `/invoice/N`| Printable Bill |
