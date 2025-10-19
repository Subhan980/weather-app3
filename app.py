from flask import Flask, render_template, request
import requests, sqlite3

app = Flask(__name__)
API_KEY = "1ef925623ec4ed663bc3300f168fbb1a"


# ---------- DATABASE SETUP ----------
def create_table():
    conn = sqlite3.connect("weather_app.db")
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            city TEXT UNIQUE,
            temp REAL,
            desc TEXT,
            humidity INTEGER
        )
    """)
    conn.commit()
    conn.close()
    print("✅ Table 'favorites' created successfully!")


# ---------- SAVE CITY WITH WEATHER INFO ----------
def save_city(city, temp, desc, humidity):
    try:
        conn = sqlite3.connect("weather_app.db")
        cur = conn.cursor()
        # Insert or update if city already exists
        cur.execute("""
            INSERT INTO favorites (city, temp, desc, humidity)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(city) DO UPDATE SET
                temp = excluded.temp,
                desc = excluded.desc,
                humidity = excluded.humidity
        """, (city, temp, desc, humidity))
        conn.commit()
        conn.close()
    except Exception as e:
        print("❌ Error saving city:", e)


# ---------- GET SAVED CITIES ----------
def get_saved_cities():
    conn = sqlite3.connect("weather_app.db")
    cur = conn.cursor()
    cur.execute("SELECT city, temp, desc, humidity FROM favorites ORDER BY id DESC")
    cities = [
        {"city": row[0], "temp": row[1], "desc": row[2], "humidity": row[3]}
        for row in cur.fetchall()
    ]
    conn.close()
    return cities


# ---------- ROUTES ----------
@app.route("/", methods=["GET", "POST"])
def index():
    weather = None
    city = request.form.get("city")

    if city:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
        res = requests.get(url).json()

        if res.get("cod") == 200:
            weather = {
                "city": res["name"],
                "temp": res["main"]["temp"],
                "desc": res["weather"][0]["description"].title(),
                "humidity": res["main"]["humidity"]
            }

            # Save city + weather info
            save_city(res["name"], res["main"]["temp"], res["weather"][0]["description"].title(), res["main"]["humidity"])
        else:
            weather = {"error": "City not found!"}

    favorites = get_saved_cities()

    return render_template("weatherapp.html", weather=weather, favorites=favorites)


# ---------- MAIN ----------
if __name__ == "__main__":
    create_table()
    app.run(debug=True, port=5013)
