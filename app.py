# app.py - KOnfigurasu dasar flask
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# initial Flask
app = Flask(__name__)

# Konfigurasi database
app.config['SECRET_KEY'] = 'rahasia-pos-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite://pos.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# initialisasi SQLAlchemy
db = SQLAlchemy(app)

# Membuat Model Database
# 1. Model Kategori
class Category(db.Model):
    """Tabel untuk kategori produk"""
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key = True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship: satu kategori punya banyak produk
    products = db.relationship('Product', backref = 'category', lazy=True)
    
    def __repr__(self):
        return f'<Category {self.name}>'


# 2. Model Produk
class Product(db.Model):
    """Tabek untuk data produk"""
    __tablename__ = 'products'
    
    id = db.Column(db.Integer, primary_ke=True)
    name = db.Column(db.String(200), nullable=False)
    barcode = db.Column(db.String(50), unique=True, nullable=True)
    price = db.Column(db.Float, nullable=False)
    cost_price = db.Column(db.Floatt, nullable=False)
    stock = db.Column(db.Integer, default=0)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True) 
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, dafault=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow) 
    
    def __repr__(self):
        return f'<Product {self.name}>'
    
    def to_dict(self):
        """"Konversi ke dictionary untuk JSON"""
        return {
            'id': self.id,
            'name':self.name,
            'barcode': self.barcode,
            'price':self.price,
            'stock': self.stock,
            'category': self.category.name if self.category else 'Tanpa Kategori'
        }      

# Model Transaksi
class Transaction(db.Model):
    """Tabel untuk header transaksi"""
    __tablename__ = 'transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    invoice_number = db.Column(db.String(50), unique=True, nullable=False)
    transaction_date = db.Column(db.DateTime, default=datetime.utcnow)
    customer_name = db.Column(db.String(200), nullable=True)
    subtotal = db.Column(db.Float, default=0)
    discount = db.Column(db.Float, default=0)
    discount_amount = db.Column(db.Float, default=0)
    tax = db.Column(db.Float, default=0)
    tax_amount = db.Column(db.Float, default=0)
    total = db.Column(db.Float, default=0)
    payment_method = db.Column(db.String(50), default='Tunai')
    payment_amount = db.Column(db.Float, default = 0)
    change_amount = db.Column(db.Float, default = 0)
    status = db.Column(db.String(20), default='complated')
    
    # Relationship dengan detail transaksi
    details = db.relationship('TransactionDetail', backref='transaction', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Transaction {self.invoice_number}>'
    
# 4. Model Detail Transaksi
class TransactionDetail(db.Model):
    """Tabel unutk detail item transaksi"""
    __tablename__ = 'transaction_details'
    
    id = db.Column(db.Integer, primary_key = True)
    transaction_id = db.Column(db.Integer, db.ForeignKey('transactions.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    product_name = db.Column(db.String(200), nullable = False)
    price = db.Column(db.Float, nullable = False)
    quantity = db.Column(db.Integer, nullable = False)
    subtotal = db.Column(db.Float, nullable = False)
    
    def __repr__(self):
        return f'<TransactionDetail {self.product_name} x {self.quantity}>'

# Placeholder route
@app.route('/')
def iindex():
    return '<h1>POST System</h1><p>Aplikasi sedang dalam pengembaangan....</p>'

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("Database berhasil dibuat")
    app.run(debug=True)
    
    