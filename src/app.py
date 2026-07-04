import os
import io
import base64
import requests
import matplotlib
matplotlib.use('Agg')
from groq import Groq
import matplotlib.pyplot as plt
from geopy.geocoders import Nominatim
from flask import Flask, render_template, request, jsonify

def wczytaj_klucze_z_pliku(nazwa_pliku="key.txt"):
    if os.path.exists(nazwa_pliku):
        with open(nazwa_pliku, "r", encoding="utf-8") as f:
            for linia in f:
                linia = linia.strip()
                if not linia or linia.startswith("#"):
                    continue
                if "=" in linia:
                    klucz, wartosc = linia.split("=", 1)
                    os.environ[klucz.strip()] = wartosc.strip()
    else:
        print(f"Ostrzeżenie: Plik {nazwa_pliku} nie istnieje!")

try:
    wczytaj_klucze_z_pliku()
except Exception as e:
    print(f"Błąd podczas wczytywania kluczy z pliku: {e}")

app = Flask(__name__, template_folder='templates', static_folder='static')

# API Configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GOOGLE_WEATHER_API_KEY = os.getenv("GOOGLE_WEATHER_API_KEY")
WEATHER_API_BASE = "https://weather.googleapis.com/v1"

# Constants
CHAT_SYSTEM_PROMPT = (
    "Jesteś profesjonalnym, zwięzłym asystentem pogodowym na portalu informacyjnym. "
    "Twoim zadaniem jest dawanie użytkownikowi krótkich (maksymalnie 3-4 zdania), "
    "konkretnych i praktycznych porad na temat ubrań, samopoczucia lub aktywności "
    "na podstawie podanej pogody. Odpowiadaj zawsze w języku polskim, używając ikon emoji rozsądnie(nie za dużo)."
)

client = Groq(api_key=GROQ_API_KEY)

def pobierz_wspolrzedne_osm(adres):
    try:
        geolocator = Nominatim(user_agent="Prognoza Pogody App")
        lokalizacja = geolocator.geocode(adres)
        if not lokalizacja:
            return None
        return lokalizacja.latitude, lokalizacja.longitude
    except Exception as e:
        print(f"Błąd podczas geokodowania OSM: {e}")
        return None

def _pobierz_dane_api(url, params):
    """Helper function to fetch data from weather API"""
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Błąd komunikacji z API: {e}")
        return None

def pobierz_aktualna_pogode(api_key, lat, lon):
    url = f"{WEATHER_API_BASE}/currentConditions:lookup"
    params = {
        "key": api_key,
        "location.latitude": lat,
        "location.longitude": lon,
        "languageCode": "pl"
    }
    return _pobierz_dane_api(url, params)
    
def pobierz_prognoze(api_key, lat, lon):
    url = f"{WEATHER_API_BASE}/forecast/days:lookup"
    params = {
        "key": api_key,
        "location.latitude": lat,
        "location.longitude": lon,
        "days": 3,
        "languageCode": "pl"
    }
    return _pobierz_dane_api(url, params)

def pobierz_historyczne_dane(api_key, lat, lon):
    url = f"{WEATHER_API_BASE}/history/hours:lookup"
    params = {
        "key": api_key,
        "location.latitude": lat,
        "location.longitude": lon,
        "languageCode": "pl"
    }
    return _pobierz_dane_api(url, params)

def generuj_historyczny_wykres_pogody(dane):
    if not dane or 'historyHours' not in dane:
        print("Brak danych do wygenerowania wykresu.")
        return None
    
    try:
        times = []
        temperatures = []
        for entry in dane['historyHours']:
            clean_time = entry['interval']['startTime'].replace('T', ' ').replace('Z', '')
            times.append(clean_time)
            temperatures.append(entry['temperature']['degrees'])

        sorted_data = sorted(zip(times, temperatures))
        times, temperatures = zip(*sorted_data)
        
        plt.figure(figsize=(10, 5))
        plt.plot(times, temperatures, marker='o', linestyle='-')
        plt.title('Historyczne dane pogodowe')
        plt.ylabel('Temperatura (°C)')

        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png')
        buffer.seek(0)
        plt.close()

        img_str = base64.b64encode(buffer.getvalue()).decode('utf-8')
        return f"data:image/png;base64,{img_str}"
    
    except Exception as e:
        print(f"Błąd podczas generowania wykresu: {e}")
        return None


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/weather', methods=['POST'])
def get_weather():
    user_input = request.json.get('city', '')
    
    if not user_input:
        return jsonify({"error": "Brak nazwy miasta."}), 400

    # 1. Geokodowanie
    coords = pobierz_wspolrzedne_osm(user_input)
    if not coords:
        return jsonify({"error": "Nie znaleziono współrzędnych dla tego miasta."}), 404
        
    lat, lon = coords
    
    # 2. Pobieranie pogody od Google
    current_data = pobierz_aktualna_pogode(GOOGLE_WEATHER_API_KEY, lat, lon)
    forecast_data = pobierz_prognoze(GOOGLE_WEATHER_API_KEY, lat, lon)
    historical_data = pobierz_historyczne_dane(GOOGLE_WEATHER_API_KEY, lat, lon)
    
    if not current_data or not forecast_data or not historical_data:
        return jsonify({"error": "Błąd podczas pobierania danych pogodowych."}), 500
    
    # Generate plot from historical data
    plot_image = generuj_historyczny_wykres_pogody(historical_data)
    
    # Łączymy wyniki w jeden pakiet do wysłania na frontend
    wynik = {
        "current": current_data,
        "forecast": forecast_data,
        "plot": plot_image
    }
    
    return jsonify(wynik)

@app.route('/api/chat', methods=['POST'])
def chat():
    user_input = request.json.get('message', '')
    
    if not user_input:
        return jsonify({"reply": "Nie otrzymano wiadomości."}), 400

    try:
        # Wywołanie modelu Llama za pomocą Groq
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": CHAT_SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": user_input,
                }
            ],
            model="llama-3.3-70b-versatile",
            max_tokens=200
        )
        
        ai_reply = chat_completion.choices[0].message.content
        return jsonify({"reply": ai_reply})

    except Exception as e:
        print(f"Błąd API Groq: {e}")
        return jsonify({"reply": "Przepraszam, wystąpił problem techniczny podczas komunikacji z AI."}), 500

if __name__ == '__main__':
    app.run(debug=True)