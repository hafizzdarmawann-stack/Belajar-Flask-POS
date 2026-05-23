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

# Placeholder route
@app.route('/')
def iindex():
    return '<h1>POST System</h1><p>Aplikasi sedang dalam pengembaangan....</p>'

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
    
    