import sqlite3


def init_db():

    conn = sqlite3.connect('traffic.db')

    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS traffic_data (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            vehicle_count INTEGER,

            car_count INTEGER,

            motorcycle_count INTEGER,

            bus_count INTEGER,

            truck_count INTEGER,

            traffic_status TEXT,

            source_type TEXT,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

        )
    ''')

    conn.commit()

    conn.close()


def save_to_database(
    vehicle_count,
    car_count,
    motorcycle_count,
    bus_count,
    truck_count,
    traffic_status,
    source_type
):

    conn = sqlite3.connect('traffic.db')

    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO traffic_data (

            vehicle_count,
            car_count,
            motorcycle_count,
            bus_count,
            truck_count,
            traffic_status,
            source_type

        )

        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (

        vehicle_count,
        car_count,
        motorcycle_count,
        bus_count,
        truck_count,
        traffic_status,
        source_type

    ))

    conn.commit()

    conn.close()


def get_all_traffic_data():

    conn = sqlite3.connect('traffic.db')

    cursor = conn.cursor()

    cursor.execute('''
        SELECT *
        FROM traffic_data
        ORDER BY id DESC
    ''')

    data = cursor.fetchall()

    conn.close()

    return data

def get_daily_report():

    conn = sqlite3.connect('traffic.db')

    cursor = conn.cursor()

    cursor.execute('''
        SELECT

            SUM(vehicle_count),
            SUM(car_count),
            SUM(motorcycle_count),
            SUM(bus_count),
            SUM(truck_count)

        FROM traffic_data
    ''')

    data = cursor.fetchone()

    conn.close()

    return data

def get_excel_data():

    conn = sqlite3.connect('traffic.db')

    cursor = conn.cursor()

    cursor.execute('''
        SELECT
            id,
            vehicle_count,
            car_count,
            motorcycle_count,
            bus_count,
            truck_count,
            traffic_status,
            source_type,
            created_at
        FROM traffic_data
        ORDER BY id DESC
    ''')

    data = cursor.fetchall()

    conn.close()

    return data