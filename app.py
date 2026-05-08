from bottle import Bottle, run, template, request, TEMPLATE_PATH
import pymysql
from collections import defaultdict

TEMPLATE_PATH.insert(0, './templates')

app = Bottle()

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "YOUR_PASSWORD",
    "database": "flights",
    "cursorclass": pymysql.cursors.DictCursor
}


def get_connection():
    return pymysql.connect(**DB_CONFIG)


def fetch_all(query, params=None):
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(query, params or ())
        rows = cur.fetchall()
        cur.close()
        return rows
    finally:
        if conn:
            conn.close()


def execute_query(query, params=None):
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(query, params or ())
        conn.commit()
        cur.close()
    finally:
        if conn:
            conn.close()


@app.route('/')
def index():
    return template('index')


# -------------------------------------------------
# 1. findAirlinebyAge
# -------------------------------------------------
@app.get('/findAirlinebyAge')
def form_find_airline_by_age():
    return template('airline_age', result=None, error=None)


@app.post('/findAirlinebyAge')
def find_airline_by_age():
    try:
        x = int(request.forms.get('x'))
        y = int(request.forms.get('y'))

        # Θεωρούμε τρέχον έτος για απλό υπολογισμό ηλικίας
        current_year = 2026

        # Βρίσκουμε επιβάτες που ικανοποιούν την ηλικιακή συνθήκη
        passengers = fetch_all(
            """
            SELECT id, name, surname, year_of_birth
            FROM passengers
            """
        )

        valid_passenger_ids = []
        for p in passengers:
            age = current_year - p['year_of_birth']
            if age < x and age > y:
                valid_passenger_ids.append(p['id'])

        if not valid_passenger_ids:
            return template('airline_age', result=None, error="Δεν βρέθηκαν επιβάτες για τα δοσμένα όρια ηλικίας.")

        # Πτήση -> επιβάτες
        fhp = fetch_all(
            """
            SELECT flights_id, passengers_id
            FROM flights_has_passengers
            """
        )

        valid_flight_ids = set()
        for row in fhp:
            if row['passengers_id'] in valid_passenger_ids:
                valid_flight_ids.add(row['flights_id'])

        if not valid_flight_ids:
            return template('airline_age', result=None, error="Δεν βρέθηκαν πτήσεις για τους επιβάτες αυτούς.")

        flights = fetch_all(
            """
            SELECT id, routes_id
            FROM flights
            """
        )

        flight_to_route = {}
        for f in flights:
            if f['id'] in valid_flight_ids:
                flight_to_route[f['id']] = f['routes_id']

        routes = fetch_all(
            """
            SELECT id, airlines_id
            FROM routes
            """
        )

        route_to_airline = {}
        for r in routes:
            route_to_airline[r['id']] = r['airlines_id']

        airline_counts = defaultdict(int)
        for flight_id, route_id in flight_to_route.items():
            if route_id in route_to_airline:
                airline_id = route_to_airline[route_id]
                airline_counts[airline_id] += 1

        if not airline_counts:
            return template('airline_age', result=None, error="Δεν βρέθηκαν αεροπορικές εταιρείες.")

        max_count = max(airline_counts.values())

        best_airline_ids = []
        for aid, cnt in airline_counts.items():
            if cnt == max_count:
                best_airline_ids.append(aid)

        airlines = fetch_all(
            """
            SELECT id, name
            FROM airlines
            """
        )

        airline_names = {}
        for a in airlines:
            airline_names[a['id']] = a['name']

        aha = fetch_all(
            """
            SELECT airlines_id, airplanes_id
            FROM airlines_has_airplanes
            """
        )

        airplane_count_per_airline = defaultdict(int)
        for row in aha:
            airplane_count_per_airline[row['airlines_id']] += 1

        result = []
        for aid in best_airline_ids:
            result.append({
                "name": airline_names.get(aid, "Unknown"),
                "travellers_count": airline_counts[aid],
                "airplanes_count": airplane_count_per_airline.get(aid, 0)
            })

        return template('airline_age', result=result, error=None)

    except Exception as e:
        return template('airline_age', result=None, error=str(e))


# -------------------------------------------------
# 2. findAirportVisitors
# -------------------------------------------------
@app.get('/findAirportVisitors')
def form_find_airport_visitors():
    return template('airport_visitors', result=None, error=None)


@app.post('/findAirportVisitors')
def find_airport_visitors():
    try:
        airline_name = request.forms.get('airline_name')
        date_a = request.forms.get('date_a')
        date_b = request.forms.get('date_b')

        airlines = fetch_all(
            """
            SELECT id, name
            FROM airlines
            WHERE name = %s
            """,
            (airline_name,)
        )

        if not airlines:
            return template('airport_visitors', result=None, error="Η εταιρεία δεν βρέθηκε.")

        airline_id = airlines[0]['id']

        routes = fetch_all(
            """
            SELECT id, airlines_id, destination_id
            FROM routes
            WHERE airlines_id = %s
            """,
            (airline_id,)
        )

        if not routes:
            return template('airport_visitors', result=None, error="Δεν βρέθηκαν δρομολόγια για την εταιρεία.")

        route_ids = [r['id'] for r in routes]
        route_to_destination = {r['id']: r['destination_id'] for r in routes}

        flights = fetch_all(
            """
            SELECT id, routes_id, date
            FROM flights
            WHERE date >= %s AND date <= %s
            """,
            (date_a, date_b)
        )

        valid_flights = []
        for f in flights:
            if f['routes_id'] in route_ids:
                valid_flights.append(f)

        if not valid_flights:
            return template('airport_visitors', result=None, error="Δεν βρέθηκαν πτήσεις στο δοσμένο διάστημα.")

        fhp = fetch_all(
            """
            SELECT flights_id, passengers_id
            FROM flights_has_passengers
            """
        )

        visitors_per_airport = defaultdict(int)
        valid_flight_ids = [f['id'] for f in valid_flights]
        flight_to_route = {f['id']: f['routes_id'] for f in valid_flights}

        for row in fhp:
            if row['flights_id'] in valid_flight_ids:
                route_id = flight_to_route[row['flights_id']]
                airport_id = route_to_destination[route_id]
                visitors_per_airport[airport_id] += 1

        airports = fetch_all(
            """
            SELECT id, name
            FROM airports
            """
        )

        airport_names = {}
        for a in airports:
            airport_names[a['id']] = a['name']

        result = []
        for airport_id, count in visitors_per_airport.items():
            result.append({
                "airport_name": airport_names.get(airport_id, "Unknown"),
                "visitors_count": count
            })

        result.sort(key=lambda x: x['visitors_count'], reverse=True)

        return template('airport_visitors', result=result, error=None)

    except Exception as e:
        return template('airport_visitors', result=None, error=str(e))


# -------------------------------------------------
# 3. findAlternativeFlights
# -------------------------------------------------
@app.get('/findAlternativeFlights')
def form_find_alternative_flights():
    return template('alternative_flights', result=None, error=None)


@app.post('/findAlternativeFlights')
def find_alternative_flights():
    try:
        city_a = request.forms.get('city_a')
        city_b = request.forms.get('city_b')
        flight_date = request.forms.get('flight_date')

        airports = fetch_all(
            """
            SELECT id, name, city
            FROM airports
            """
        )

        source_ids = []
        destination_ids = []
        airport_names = {}

        for a in airports:
            airport_names[a['id']] = a['name']
            if a['city'] == city_a:
                source_ids.append(a['id'])
            if a['city'] == city_b:
                destination_ids.append(a['id'])

        if not source_ids or not destination_ids:
            return template('alternative_flights', result=None, error="Δεν βρέθηκαν αεροδρόμια για τις πόλεις.")

        routes = fetch_all(
            """
            SELECT id, airlines_id, source_id, destination_id
            FROM routes
            """
        )

        valid_routes = []
        for r in routes:
            if r['source_id'] in source_ids and r['destination_id'] in destination_ids:
                valid_routes.append(r)

        if not valid_routes:
            return template('alternative_flights', result=None, error="Δεν βρέθηκαν δρομολόγια.")

        airlines = fetch_all(
            """
            SELECT id, alias, active
            FROM airlines
            """
        )

        active_airlines = {}
        for a in airlines:
            if a['active'] == 'Y':
                active_airlines[a['id']] = a['alias']

        filtered_routes = []
        for r in valid_routes:
            if r['airlines_id'] in active_airlines:
                filtered_routes.append(r)

        if not filtered_routes:
            return template('alternative_flights', result=None, error="Δεν βρέθηκαν ενεργές αεροπορικές.")

        route_ids = [r['id'] for r in filtered_routes]

        flights = fetch_all(
            """
            SELECT id, routes_id, date, airplanes_id
            FROM flights
            WHERE date = %s
            """,
            (flight_date,)
        )

        valid_flights = []
        for f in flights:
            if f['routes_id'] in route_ids:
                valid_flights.append(f)

        if not valid_flights:
            return template('alternative_flights', result=None, error="Δεν βρέθηκαν πτήσεις για την ημερομηνία.")

        airplanes = fetch_all(
            """
            SELECT id, model
            FROM airplanes
            """
        )

        airplane_models = {}
        for a in airplanes:
            airplane_models[a['id']] = a['model']

        route_map = {r['id']: r for r in filtered_routes}

        result = []
        for f in valid_flights:
            route = route_map[f['routes_id']]
            result.append({
                "flight_id": f['id'],
                "airline_alias": active_airlines.get(route['airlines_id'], "Unknown"),
                "destination_airport": airport_names.get(route['destination_id'], "Unknown"),
                "airplane_model": airplane_models.get(f['airplanes_id'], "Unknown")
            })

        return template('alternative_flights', result=result, error=None)

    except Exception as e:
        return template('alternative_flights', result=None, error=str(e))


# -------------------------------------------------
# 4. findLargestAirlines
# -------------------------------------------------
@app.get('/findLargestAirlines')
def form_find_largest_airlines():
    return template('largest_airlines', result=None, error=None)


@app.post('/findLargestAirlines')
def find_largest_airlines():
    try:
        n = int(request.forms.get('n'))

        airlines = fetch_all(
            """
            SELECT id, name, code
            FROM airlines
            """
        )

        routes = fetch_all(
            """
            SELECT id, airlines_id
            FROM routes
            """
        )

        flights = fetch_all(
            """
            SELECT id, routes_id
            FROM flights
            """
        )

        aha = fetch_all(
            """
            SELECT airlines_id, airplanes_id
            FROM airlines_has_airplanes
            """
        )

        route_to_airline = {}
        for r in routes:
            route_to_airline[r['id']] = r['airlines_id']

        flights_per_airline = defaultdict(int)
        for f in flights:
            route_id = f['routes_id']
            if route_id in route_to_airline:
                airline_id = route_to_airline[route_id]
                flights_per_airline[airline_id] += 1

        airplanes_per_airline = defaultdict(int)
        for row in aha:
            airplanes_per_airline[row['airlines_id']] += 1

        result = []
        for a in airlines:
            aid = a['id']
            result.append({
                "id": aid,
                "name": a['name'],
                "code": a['code'],
                "airplanes_count": airplanes_per_airline.get(aid, 0),
                "flights_count": flights_per_airline.get(aid, 0)
            })

        result.sort(key=lambda x: x['flights_count'], reverse=True)

        # Χωρίς LIMIT: κόβουμε στην Python
        result = result[:n]

        return template('largest_airlines', result=result, error=None)

    except Exception as e:
        return template('largest_airlines', result=None, error=str(e))


# -------------------------------------------------
# 5. updatePassengerStatus
# -------------------------------------------------
@app.get('/updatePassengerStatus')
def form_update_passenger_status():
    return template('passenger_status', result=None, error=None)


@app.post('/updatePassengerStatus')
def update_passenger_status():
    try:
        airline_name = request.forms.get('airline_name')
        selected_tier = request.forms.get('tier')

        # Προσθήκη στήλης tier αν δεν υπάρχει
        # Σε μερικές εκδόσεις μπορεί να αποτύχει αν υπάρχει ήδη, άρα το τυλίγουμε
        try:
            execute_query("ALTER TABLE passengers ADD COLUMN tier VARCHAR(20)")
        except:
            pass

        airlines = fetch_all(
            """
            SELECT id, name
            FROM airlines
            WHERE name = %s
            """,
            (airline_name,)
        )

        if not airlines:
            return template('passenger_status', result=None, error="Η εταιρεία δεν βρέθηκε.")

        airline_id = airlines[0]['id']

        routes = fetch_all(
            """
            SELECT id, airlines_id
            FROM routes
            WHERE airlines_id = %s
            """,
            (airline_id,)
        )

        route_ids = [r['id'] for r in routes]
        if not route_ids:
            return template('passenger_status', result=None, error="Δεν βρέθηκαν δρομολόγια για την εταιρεία.")

        flights = fetch_all(
            """
            SELECT id, routes_id
            FROM flights
            """
        )

        valid_flight_ids = []
        for f in flights:
            if f['routes_id'] in route_ids:
                valid_flight_ids.append(f['id'])

        fhp = fetch_all(
            """
            SELECT flights_id, passengers_id
            FROM flights_has_passengers
            """
        )

        passenger_flight_count = defaultdict(int)
        for row in fhp:
            if row['flights_id'] in valid_flight_ids:
                passenger_flight_count[row['passengers_id']] += 1

        def compute_tier(total_flights):
            if total_flights <= 1:
                return "Basic"
            elif total_flights <= 4:
                return "Silver"
            elif total_flights == 5:
                return "Gold"
            else:
                return "Platinum"

        for passenger_id, total in passenger_flight_count.items():
            tier = compute_tier(total)
            execute_query(
                """
                UPDATE passengers
                SET tier = %s
                WHERE id = %s
                """,
                (tier, passenger_id)
            )

        passengers = fetch_all(
            """
            SELECT id, name, surname, tier
            FROM passengers
            WHERE tier = %s
            """,
            (selected_tier,)
        )

        result = []
        for p in passengers:
            if p['id'] in passenger_flight_count:
                result.append({
                    "name": p['name'],
                    "surname": p['surname'],
                    "tier": p['tier'],
                    "flights_count": passenger_flight_count[p['id']]
                })

        return template('passenger_status', result=result, error=None)

    except Exception as e:
        return template('passenger_status', result=None, error=str(e))


run(app, host='localhost', port=8080, debug=True, reloader=True)