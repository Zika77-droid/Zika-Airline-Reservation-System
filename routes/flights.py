from flask import Blueprint, render_template, request
from database import query_db

flights_bp = Blueprint('flights', __name__)


@flights_bp.route('/')
def index():
    airports = query_db("SELECT * FROM airports ORDER BY city")
    featured_flights = query_db("""
        SELECT f.*, 
               al.airline_name, al.airline_code,
               ac.model AS aircraft_model,
               orig.city AS origin_city, orig.airport_code AS origin_code,
               dest.city AS dest_city, dest.airport_code AS dest_code
        FROM flights f
        JOIN airlines al ON f.airline_id = al.id
        JOIN aircrafts ac ON f.aircraft_id = ac.id
        JOIN airports orig ON f.origin_airport_id = orig.id
        JOIN airports dest ON f.destination_airport_id = dest.id
        WHERE f.available_seats > 0
        ORDER BY f.departure_time ASC
        LIMIT 6
    """)
    return render_template('index.html', airports=airports, flights=featured_flights)


@flights_bp.route('/search')
def search():
    origin_id = request.args.get('origin_id')
    dest_id = request.args.get('dest_id')
    date = request.args.get('date')

    airports = query_db("SELECT * FROM airports ORDER BY city")

    query = """
        SELECT f.*, 
               al.airline_name, al.airline_code,
               ac.model AS aircraft_model,
               orig.city AS origin_city, orig.airport_code AS origin_code, orig.airport_name AS origin_name,
               dest.city AS dest_city, dest.airport_code AS dest_code, dest.airport_name AS dest_name
        FROM flights f
        JOIN airlines al ON f.airline_id = al.id
        JOIN aircrafts ac ON f.aircraft_id = ac.id
        JOIN airports orig ON f.origin_airport_id = orig.id
        JOIN airports dest ON f.destination_airport_id = dest.id
        WHERE f.available_seats > 0
    """
    params = []
    if origin_id:
        query += " AND f.origin_airport_id = %s"
        params.append(origin_id)
    if dest_id:
        query += " AND f.destination_airport_id = %s"
        params.append(dest_id)
    if date:
        query += " AND DATE(f.departure_time) = %s"
        params.append(date)

    query += " ORDER BY f.departure_time ASC"
    results = query_db(query, tuple(params))

    return render_template('flights.html', flights=results, airports=airports)