# Projekt Pogoda

Prosta aplikacja webowa napisana we Flasku, która pozwala wyszukać miasto, pobrać aktualną pogodę oraz prognozę na kolejne dni, a także wyświetlić krótką poradę pogodową generowaną przez AI.

## Funkcje

- wyszukiwanie miasta po nazwie,
- geokodowanie lokalizacji przez OpenStreetMap / Nominatim,
- pobieranie aktualnych danych pogodowych z Google Weather API,
- prognoza na 3 dni,
- wykres historycznych danych pogodowych,
- analiza pogodowa generowana przez model AI przez Groq.

## Wymagania

- Python 3.11+,
- konto i klucz API do Google Weather API,
- konto i klucz API do Groq,
- dostęp do Internetu.

## Instalacja

1. Utwórz wirtualne środowisko, jeśli jeszcze go nie masz:

```bash
python -m venv .venv
```

2. Aktywuj środowisko:

```bash
.venv\Scripts\activate
```

3. Zainstaluj zależności:

```bash
pip install -r requirements.txt
```

## Konfiguracja kluczy API

Aplikacja wczytuje zmienne środowiskowe z pliku `key.txt` znajdującego się w katalogu głównym projektu.

Przykładowa zawartość pliku:

```ini
GROQ_API_KEY=twoj_klucz_groq
GOOGLE_WEATHER_API_KEY=twoj_klucz_google_weather
```

Jeśli wolisz, możesz ustawić te zmienne środowiskowe ręcznie w systemie, ale plik `key.txt` jest najprostszą opcją w tym projekcie.

## Uruchomienie

Najprościej uruchomić aplikację przez plik startowy:

```bash
python main.py
```

Aplikacja wystartuje domyślnie pod adresem:

```text
http://127.0.0.1:5000
```

## Struktura projektu

```text
Projekt_pogoda/
├─ main.py
├─ requirements.txt
├─ key.txt
└─ src/
   ├─ app.py
   ├─ static/
   │  ├─ css/style.css
   │  └─ js/script.js
   └─ templates/index.html
```

## Jak działa aplikacja

1. Użytkownik wpisuje nazwę miasta.
2. Frontend wysyła żądanie do backendu Flask.
3. Backend geokoduje miasto i pobiera dane pogodowe z API Google.
4. Wyniki są zwracane do przeglądarki jako JSON.
5. Frontend aktualizuje tabelę, pokazuje wykres oraz może poprosić AI o krótką poradę.

## Pliki pomocnicze

- `src/weather.py` to osobny plik testowy do sprawdzania geokodowania i pobierania pogody.
- `src/app.py` zawiera główną logikę backendu Flask.
- `src/templates/index.html` definiuje widok aplikacji.
- `src/static/js/script.js` obsługuje interakcję po stronie przeglądarki.
- `src/static/css/style.css` odpowiada za wygląd interfejsu.
