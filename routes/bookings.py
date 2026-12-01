import random
import string
from decimal import Decimal
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from database import query_db

bookings_bp = Blueprint('bookings', __name__)


def generate_pnr():
    chars = string.ascii_uppercase + string.digits
    return 'ZK-' + ''.join(random.choices(chars, k=5))


@bookings_bp.route('/book/<int:flight_id>', methods=['GET', 'POST'])
def book_flight(flight_id):
    if 'user_id' not in session:
        flash('يرجى تسجيل الدخول أولاً لإتمام الحجز.', 'warning')
        return redirect(url_for('auth.login'))

    flight = query_db("""
        SELECT f.*, al.airline_name, ac.model AS aircraft_model, ac.total_seats,
               orig.city AS origin_city, orig.airport_code AS origin_code,
               dest.city AS dest_city, dest.airport_code AS dest_code
        FROM flights f
        JOIN airlines al ON f.airline_id = al.id
        JOIN aircrafts ac ON f.aircraft_id = ac.id
        JOIN airports orig ON f.origin_airport_id = orig.id
        JOIN airports dest ON f.destination_airport_id = dest.id
        WHERE f.id = %s
    """, (flight_id,), one=True)

    if not flight:
        flash('الرحلة غير موجودة.', 'danger')
        return redirect(url_for('flights.index'))

    # جلب المقاعد المحجوزة حالياً على هذه الرحلة
    booked_rows = query_db(
        "SELECT seat_number FROM bookings WHERE flight_id = %s AND booking_status = 'Confirmed'",
        (flight_id,)
    )
    booked_seats = [row['seat_number'] for row in booked_rows]

    if request.method == 'POST':
        passenger_name = request.form.get('passenger_name')
        passport_number = request.form.get('passport_number')
        seat_number = request.form.get('seat_number')
        seat_class = request.form.get('seat_class', 'Economy')

        if not seat_number:
            flash('يرجى اختيار مقعد من خريطة الطائرة!', 'danger')
            return redirect(url_for('bookings.book_flight', flight_id=flight_id))

        if seat_number in booked_seats:
            flash('عذراً، هذا المقعد تم حجزه للتو! اختر مقعداً آخر.', 'danger')
            return redirect(url_for('bookings.book_flight', flight_id=flight_id))

        base_price = Decimal(str(flight['base_price']))
        total_price = base_price * Decimal('1.5') if seat_class == 'Business' else base_price
        pnr = generate_pnr()

        query_db("""
            INSERT INTO bookings (booking_reference, user_id, flight_id, passenger_name, passport_number, seat_number, seat_class, total_price, booking_status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'Confirmed')
        """, (pnr, session['user_id'], flight_id, passenger_name, passport_number, seat_number, seat_class,
              total_price), commit=True)

        query_db("UPDATE flights SET available_seats = available_seats - 1 WHERE id = %s", (flight_id,), commit=True)

        flash(f'تم تأكيد حجزك بنجاح! رقم الحجز (PNR): {pnr}', 'success')
        return redirect(url_for('bookings.my_bookings'))

    return render_template('book_flight.html', flight=flight, booked_seats=booked_seats)


@bookings_bp.route('/my-bookings')
def my_bookings():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    active_bookings = query_db("""
        SELECT b.*, f.flight_number, f.departure_time, f.arrival_time,
               al.airline_name, orig.city AS origin_city, orig.airport_code AS origin_code,
               dest.city AS dest_city, dest.airport_code AS dest_code
        FROM bookings b
        JOIN flights f ON b.flight_id = f.id
        JOIN airlines al ON f.airline_id = al.id
        JOIN airports orig ON f.origin_airport_id = orig.id
        JOIN airports dest ON f.destination_airport_id = dest.id
        WHERE b.user_id = %s AND b.booking_status = 'Confirmed'
        ORDER BY b.booked_at DESC
    """, (session['user_id'],))

    return render_template('my_bookings.html', bookings=active_bookings)


@bookings_bp.route('/cancel-booking/<int:booking_id>', methods=['POST'])
def cancel_booking(booking_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    reason = request.form.get('cancellation_reason', 'تغيير خطة السفر')
    booking = query_db(
        "SELECT * FROM bookings WHERE id = %s AND user_id = %s AND booking_status = 'Confirmed'",
        (booking_id, session['user_id']), one=True
    )

    if booking:
        refund_amount = Decimal(str(booking['total_price'])) * Decimal('0.85')

        # 1. تحديث حالة الحجز
        query_db("UPDATE bookings SET booking_status = 'Cancelled' WHERE id = %s", (booking_id,), commit=True)

        # 2. تسجيل الإلغاء في جدول cancellations المستقل
        query_db("""
            INSERT INTO cancellations (booking_id, user_id, cancellation_reason, refund_amount)
            VALUES (%s, %s, %s, %s)
        """, (booking_id, session['user_id'], reason, refund_amount), commit=True)

        # 3. إرجاع المقعد متاحاً في الرحلة
        query_db("UPDATE flights SET available_seats = available_seats + 1 WHERE id = %s", (booking['flight_id'],),
                 commit=True)

        flash(f'تم إلغاء الحجز وتسجيله في سجل الإلغاءات. المبلغ المسترد (85%): {refund_amount:.2f} ج.م', 'info')

    return redirect(url_for('bookings.my_cancellations'))


@bookings_bp.route('/my-cancellations')
def my_cancellations():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    cancellations = query_db("""
        SELECT c.*, b.booking_reference, b.passenger_name, b.seat_number, b.total_price,
               f.flight_number, orig.airport_code AS origin_code, dest.airport_code AS dest_code
        FROM cancellations c
        JOIN bookings b ON c.booking_id = b.id
        JOIN flights f ON b.flight_id = f.id
        JOIN airports orig ON f.origin_airport_id = orig.id
        JOIN airports dest ON f.destination_airport_id = dest.id
        WHERE c.user_id = %s
        ORDER BY c.cancelled_at DESC
    """, (session['user_id'],))

    return render_template('cancellations.html', cancellations=cancellations)