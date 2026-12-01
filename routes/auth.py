import re
import random
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash
from database import query_db

auth_bp = Blueprint('auth', __name__)

def is_valid_egyptian_phone(phone):
    return bool(re.match(r'^(010|011|012|015)\d{8}$', phone))

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        action = request.form.get('action')

        # 1. إنشاء حساب جديد برقم الهاتف
        if action == 'register':
            full_name = request.form.get('full_name', '').strip()
            email = request.form.get('email', '').strip()
            phone = request.form.get('phone', '').strip()

            if not is_valid_egyptian_phone(phone):
                flash('رقم الهاتف غير صحيح! يجب أن يتكون من 11 رقماً ويبدأ بـ 010 أو 011 أو 012 أو 015.', 'danger')
                return redirect(url_for('auth.login'))

            existing = query_db("SELECT id FROM users WHERE phone = %s OR email = %s", (phone, email), one=True)
            if existing:
                flash('رقم الهاتف أو البريد الإلكتروني مسجل بالفعل! يمكنك إرسال كود الدخول مباشرة.', 'warning')
                return redirect(url_for('auth.login'))

            dummy_pw = generate_password_hash('otp_user_2026')
            query_db(
                "INSERT INTO users (full_name, email, phone, password_hash, role) VALUES (%s, %s, %s, %s, 'user')",
                (full_name, email, phone, dummy_pw),
                commit=True
            )
            flash('تم إنشاء الحساب بنجاح! أدخل رقم هاتفك الآن لاستلام كود الدخول (SMS).', 'success')
            return redirect(url_for('auth.login'))

        # 2. إرسال كود SMS OTP
        elif action == 'send_otp':
            phone = request.form.get('phone', '').strip()

            if not is_valid_egyptian_phone(phone):
                flash('رقم الهاتف غير صحيح! يجب أن يتكون من 11 رقماً ويبدأ بـ 010 أو 011 أو 012 أو 015.', 'danger')
                return redirect(url_for('auth.login'))

            user = query_db("SELECT * FROM users WHERE phone = %s", (phone,), one=True)
            if not user:
                flash('هذا الرقم غير مسجل في قاعدة البيانات! يرجى إنشاء حساب أولاً.', 'danger')
                return redirect(url_for('auth.login'))

            otp_code = str(random.randint(1000, 9999))
            session['pending_phone'] = phone
            session['otp_code'] = otp_code
            flash(f'تم إرسال رسالة SMS إلى {phone} تحتوي على كود التحقق: {otp_code}', 'info')
            return redirect(url_for('auth.verify_otp'))

    return render_template('login.html')

@auth_bp.route('/verify-otp', methods=['GET', 'POST'])
def verify_otp():
    if 'pending_phone' not in session or 'otp_code' not in session:
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        entered_otp = request.form.get('otp', '').strip()
        if entered_otp == session.get('otp_code'):
            phone = session.pop('pending_phone')
            session.pop('otp_code')

            user = query_db("SELECT * FROM users WHERE phone = %s", (phone,), one=True)
            session['user_id'] = user['id']
            session['user_name'] = user['full_name']
            session['role'] = user['role']

            flash(f"أهلاً بك يا {user['full_name']}!", 'success')
            if user['role'] == 'admin':
                return redirect(url_for('admin.dashboard'))
            return redirect(url_for('flights.index'))
        else:
            flash('كود التحقق (OTP) غير صحيح! حاول مرة أخرى.', 'danger')

    return render_template('verify_otp.html', phone=session.get('pending_phone'))

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('تم تسجيل الخروج بنجاح.', 'info')
    return redirect(url_for('auth.login'))