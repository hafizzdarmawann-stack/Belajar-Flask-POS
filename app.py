# app.py - KOnfigurasu dasar flask
from flask import Flask, render_template, request, redirect, url_for,flash,jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import or_
from datetime import datetime, date
import json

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
    """Tabel untuk data produk"""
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
        """Konversi ke dictionary untuk JSON"""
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
    return '<h1>POST System</h1><p>Aplikasi sedang dalam pengembangan....</p>'

# Route: Manajemen Kategori
@app.route('/categories')
def category_list():
    """Menampilkan daftar semua kategori"""
    categories = Category.query.order_by(Category.name).all()
    return render_template('categories/list.html', categories=categories)

@app.route('/categories/add', methods=['GET','POST'])
def category_add():
    """Menambahkan kategori baru"""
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


# ROUTES: POINT OF SALE TERMINAL
@app.route('/pos')
def pos_terminal():
    """Halaman terminal POS untuk Kasir"""
    products = Product.query.filter_by(is_active=True).order_by(Product.name).all()
    return render_template('pos/terminal.html', products=products)

@app.route('/api/products/search')
def product_search():
    """Api untuk mencari produk (Barcode/nama)"""
    query = request.args.get('q','')
    
    if query:
        products = Product.query.filter(
            Product.is_active == True,
            Product.stock > 0,
            db.or_(
                Product.name.ilike(f'%{query}%'),
                Product.barcode.ilike(f'%{query}%')
            )
        ).limit(10).all()
    else:
        products = []
        
    return jsonify([product.to_dict() for product in products])

@app.route('/pos/checkout', methods=['POST'])
def pos_checkout():
    """Proses checkout transaksi"""
    try:
        data = request.get_json()
        items = data.get('items',[])
        subtotal = float(data.get('subtotal',0))
        discount = float(data.get('discount',0))
        tax = float(data.get('tax',0))
        total = float(data.get('total',0))
        payment_amount = float(data.get('payment_amount',0))
        payment_method = data.get('payment_method','Tunai')
        customer_name = data.get('customer_nname','')
        
        if not items:
            return jsonify({'success': False,'message':'Tidak ada item'})
        
        # Generate invoice
        today = date.today()
        date_str = today.strftime('%Y%m%d')
        last_trans = Transaction.query.filter(
            Transaction.invoice_number.like(f'INV-{date_str}-%')
        ).order_by(Transaction.id.desc()).first()
        
        if last_trans:
            last_num = int(last_trans.invoice_number.split('-')[-1])
            new_num = last_num + 1
        else:
            new_num = 1
            
        invoice_number = f'INV-{date_str}-{new_num:04d}'
        
        # Hitung diskon dan pajak
        discount_amount = subtotal * (discount / 100)
        tax_amount = (subtotal - discount_amount) * (tax / 100)
        change_amount = payment_amount - total
        
        
        # Buat Transaksi 
        transaction = Transaction(
            invoice_number = invoice_number,
            customer_name=customer_name if customer_name else None,
            subtotal= subtotal,
            discount=discount,
            discount_amount=discount_amount,
            tax=tax,
            tax_amount=tax_amount,
            total=total,
            payment_method=payment_method,
            payment_amount=payment_amount,
            change_amount=change_amount
        )
        
        db.session.add(transaction)
        
        # Proses Items
        for item in items:
            product_id = int(item['product_id'])
            quantity = int(item['quantity'])
            price = float(item['price'])
            
            product = Product.query.get(product_id)
            if not product or product.stock < quantity:
                db.session.rollback()
                return jsonify({
                    'success':False,
                    'message': f'Stok {product.name} tidak cukup!' if product else 'Produk tidak ditemukan'
                })
            
            product.stock -= quantity
            detail = TransactionDetail(
                transaction=transaction,
                product_id=product_id,
                product_name=product.name,
                price=price,
                quantity=quantity,
                subtotal=price*quantity
            )
            
            db.session.add(detail)
            
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Transaksi berhasil!',
            'transaction_id':transaction.id,
            'invoice_number': invoice_number,
            'change_amount': change_amount
        })
        

    except Exception as e:
        db.session.rollback()
        return jsonify({'success':False, 'message': f'Error:{str(e)}'})

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("Database berhasil dibuat")
    app.run(debug=True)
    
    