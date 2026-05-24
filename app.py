# app.py - KOnfigurasu dasar flask
from flask import Flask, render_template, request, redirect, url_for,flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# initial Flask
app = Flask(__name__)

# Konfigurasi database
app.config['SECRET_KEY'] = 'rahasia-pos-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///pos.db'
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
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    barcode = db.Column(db.String(50), unique=True, nullable=True)
    price = db.Column(db.Float, nullable=False)
    cost_price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, default=0)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True) 
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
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
    status = db.Column(db.String(20), default='completed')
    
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
def index():
    return '<h1>POST System</h1><p>Aplikasi sedang dalam pengembaangan....</p>'

# Route: Manajemen Kategori
@app.route('/categories')
def category_list():
    """Menampilkan daftar semua kategori"""
    categories = Category.query.order_by(Category.name).all()
    return render_template('categories/list.html', categories=categories)

@app.route('/categories/add', methods=['GET','POST'])
def category_add():
    """"Menambahkan kategori baru"""
    if request.method == "POST":
        name = request.form['name']
        description = request.form.get('description','')
        
        if not name:
            flash('Nama kategori wajib diisi !','danger')
            return redirect(url_for('category_add'))
        
        existing = Category.query.filter_by(name=name).first()
        if existing:
            flash('Kategori sudah ada!', 'danger')
            return redirect(url_for('category_add'))
        
        category = Category(name=name, description=description)
        try:
            db.session.add(category)
            db.session.commit()
            flash('Kategori berhasil ditambahkan !','success')
            return redirect(url_for('category_list'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Error: {str(e)}','danger')
    
    return render_template('categories/add.html')

@app.route('/categories/edit/<int:id>', methods=['GET','POST'])
def category_edit(id):
    """Mengedit kategori"""
    category = Category.query.get_or_404(id)
    
    if request.method == "POST":
        category.name = request.form['name']
        category.description = request.form.get('description')
        
        if not category.name:
            flash('Nama kategori wajib di isi','danger')
            return redirect(url_for('category_edit',id=id))
        
        
        try:
            db.session.commit()
            flash('Kategori berhasil di update!','success')
            return redirect(url_for('category_list'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Error: {str(e)}','danger')
    
    return render_template('categories/edit.html', category = category)

@app.route('/categories/delete/<int:id>')
def category_delete(id):
    """Menghapus kategori"""
    category = Category.query.get_or_404(id)
    
    if category.products:
        flash('Kategori tidak bisa dihapus kerana masih memiliki produk !!','danger')
        return redirect(url_for('category_list'))
    
    try:
        db.session.delete(category)
        db.session.commit()
        flash('Kategori berhasil dihapus!','danger')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: {str(e)}', 'danger')
    return redirect(url_for('category_list'))



if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("Database berhasil dibuat")
    app.run(debug=True)
    
    