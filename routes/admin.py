from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from database import query_db

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def is_admin():
    return session.get('role') == 'admin'


@admin_bp.route('/')
def dashboard():
    if not is_admin():
        flash('غير مصرح لك بدخول لوحة تحكم الأدمن.', 'danger')
        return redirect(url_for('flights.index'))

    airlines = query_db("SELECT * FROM airlines ORDER BY airline_name")
    airports = query_db("SELECT * FROM airports ORDER BY city")
    aircrafts = query_db("SELECT * FROM aircrafts")

    flights = query_db("""
        SELECT f.*, al.airline_name, orig.airport_code AS origin_code, dest.airport_code AS dest_code
        FROM flights f
        JOIN airlines al ON f.airline_id = al.id
        JOIN airports orig ON f.origin_airport_id = orig.id
        JOIN airports dest ON f.destination_airport_id = dest.id
        ORDER BY f.departure_time DESC
    """)

    bookings = query_db("""
        SELECT b.*, u.full_name AS user_name, f.flight_number
        FROM bookings b
        JOIN users u ON b.user_id = u.id
        JOIN flights f ON b.flight_id = f.id
        ORDER BY b.booked_at DESC
    """)

    cancellations = query_db("""
        SELECT c.*, b.booking_reference, b.passenger_name, u.full_name AS user_name, f.flight_number
        FROM cancellations c
        JOIN bookings b ON c.booking_id = b.id
        JOIN users u ON c.user_id = u.id
        JOIN flights f ON b.flight_id = f.id
        ORDER BY c.cancelled_at DESC
    """)

    return render_template(
        'admin.html',
        airlines=airlines, airports=airports, aircrafts=aircrafts,
        flights=flights, bookings=bookings, cancellations=cancellations
    )


@admin_bp.route('/add-airport', methods=['POST'])
def add_airport():
    if not is_admin():
        return redirect(url_for('flights.index'))
    code = request.form.get('airport_code').upper()
    name = request.form.get('airport_name')
    city = request.form.get('city')
    country = request.form.get('country')
    query_db(
        "INSERT INTO airports (airport_code, airport_name, city, country) VALUES (%s, %s, %s, %s)",
        (code, name, city, country), commit=True
    )
    flash('تمت إضافة المطار بنجاح.', 'success')
    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/add-airline', methods=['POST'])
def add_airline():
    if not is_admin():
        return redirect(url_for('flights.index'))
    code = request.form.get('airline_code').upper()
    name = request.form.get('airline_name')
    country = request.form.get('country')
    query_db(
        "INSERT INTO airlines (airline_code, airline_name, country) VALUES (%s, %s, %s)",
        (code, name, country), commit=True
    )
    flash('تمت إضافة شركة الطيران بنجاح.', 'success')
    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/add-flight', methods=['POST'])
def add_flight():
    if not is_admin():
        return redirect(url_for('flights.index'))
    flight_number = request.form.get('flight_number').upper()
    airline_id = request.form.get('airline_id')
    aircraft_id = request.form.get('aircraft_id')
    origin_id = request.form.get('origin_airport_id')
    dest_id = request.form.get('destination_airport_id')
    dep_time = request.form.get('departure_time')
    arr_time = request.form.get('arrival_time')
    price = request.form.get('base_price')

    if origin_id == dest_id:
        flash('لا يمكن أن يكون مطار المغادرة هو نفسه مطار الوصول!', 'danger')
        return redirect(url_for('admin.dashboard'))

    query_db("""
        INSERT INTO flights (flight_number, airline_id, aircraft_id, origin_airport_id, destination_airport_id, departure_time, arrival_time, base_price, available_seats)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 24)
    """, (flight_number, airline_id, aircraft_id, origin_id, dest_id, dep_time, arr_time, price), commit=True)
    flash('تمت إضافة الرحلة بنجاح!', 'success')
    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/delete-flight/<int:flight_id>', methods=['POST'])
def delete_flight(flight_id):
    if not is_admin():
        return redirect(url_for('flights.index'))
    query_db("DELETE FROM flights WHERE id = %s", (flight_id,), commit=True)
    flash('تم حذف الرحلة.', 'info')
    return redirect(url_for('admin.dashboard'))