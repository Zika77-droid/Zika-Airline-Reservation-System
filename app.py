from flask import Flask, session, redirect, url_for, request
from werkzeug.security import generate_password_hash
from config import Config
from database import query_db

from routes.auth import auth_bp
from routes.flights import flights_bp
from routes.bookings import bookings_bp
from routes.admin import admin_bp

app = Flask(__name__)
app.config.from_object(Config)

app.register_blueprint(auth_bp)
app.register_blueprint(flights_bp)
app.register_blueprint(bookings_bp)
app.register_blueprint(admin_bp)

# حماية الموقع بالكامل: إجبار المستخدم على تسجيل الدخول أولاً
@app.before_request
def require_login():
    allowed_endpoints = ['auth.login', 'auth.verify_otp', 'static']
    if 'user_id' not in session and request.endpoint not in allowed_endpoints:
        return redirect(url_for('auth.login'))

def create_default_admin():
    admin = query_db("SELECT id FROM users WHERE email = %s", ('admin@zikaair.com',), one=True)
    if not admin:
        hashed_pw = generate_password_hash('admin123')
        query_db(
            "INSERT INTO users (full_name, email, phone, password_hash, role) VALUES (%s, %s, %s, %s, 'admin')",
            ('Zaki Admin', 'admin@zikaair.com', '01000000000', hashed_pw),
            commit=True
        )

if __name__ == '__main__':
    create_default_admin()
    app.run(debug=True, port=5001)