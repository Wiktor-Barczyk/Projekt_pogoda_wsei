document.addEventListener("DOMContentLoaded", () => {
    document.getElementById('weatherTableBody').innerHTML = '';
});

function handleKeyPress(event) {
    if (event.key === "Enter") {
        getWeather();
    }
}

let lastSearchedCity = "";
let lastSearchedTemp = "";

async function getWeather() {
    const cityInput = document.getElementById('cityInput');
    const city = cityInput.value.trim();
    if (!city) return;

    // Przycisk zmienia się, by pokazać że ładujemy dane
    const btnSearch = document.querySelector('.btn-search');
    btnSearch.innerText = "Pobieranie...";

    try {
        const response = await fetch('/api/weather', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ city: city })
        });
        
        const data = await response.json();
        console.log("Otrzymane dane z backendu:", data);
        
        if (!response.ok) {
            alert(data.error || "Wystąpił nieznany błąd podczas pobierania pogody.");
            btnSearch.innerText = "Szukaj";
            return;
        }

        // --- 1. Rozpakowywanie danych z Google ---
        const obecnaTemp = Math.round(data.current.temperature.degrees);
        const prognoza = data.forecast.forecastDays || [];
        
        // Zapisujemy najnowsze miasto dla AI
        lastSearchedCity = city;
        lastSearchedTemp = obecnaTemp;
        
        const tempDzisiaj = Math.round(prognoza[0].maxTemperature.degrees) + "°C";
        const tempJutro = Math.round(prognoza[1].maxTemperature.degrees) + "°C"
        const tempPojutrze = Math.round(prognoza[2].maxTemperature.degrees) + "°C";

        // --- 2. Tworzenie nowego wiersza tabeli HTML ---
        const newRow = document.createElement('tr');
        
        // Wklejamy strukturę HTML dokładnie taką jak index.html
        newRow.innerHTML = `
            <td class="td-city">
                <span class="city-title">${city}</span>
                <span class="city-sub" style="color: #666; font-size: 0.9em;">Teraz: <b>${obecnaTemp}°C</b></span>
            </td>
            <td>
                <div class="forecast-cell">
                    <i data-lucide="sun" class="icon-sun"></i>
                    <span class="temp">${tempDzisiaj}</span>
                </div>
            </td>
            <td>
                <div class="forecast-cell">
                    <i data-lucide="cloud-sun" class="icon-cloud"></i>
                    <span class="temp">${tempJutro}</span>
                </div>
            </td>
            <td>
                <div class="forecast-cell">
                    <i data-lucide="cloud-rain" class="icon-rain"></i>
                    <span class="temp">${tempPojutrze}</span>
                </div>
            </td>
        `;

        // --- 3. Dodanie wiersza NA SZCZYT tabeli ---
        const tbody = document.getElementById('weatherTableBody');
        tbody.insertBefore(newRow, tbody.firstChild);

        // Odświeżamy ikony dla nowo wygenerowanego wiersza!
        lucide.createIcons();

        if (data.plot) {
            document.getElementById('weather-plot').src = data.plot;
            document.getElementById('weather-plot').classList.remove('weather-plot-hidden');
        }

        // Chowamy ramkę bota i czyścimy input
        document.getElementById('aiResponseBlock').classList.add('hidden');
        cityInput.value = '';

    } catch (error) {
        console.error("Błąd sieci:", error);
        alert("Nie udało się połączyć z serwerem.");
    } finally {
        // Zawsze przywracamy tekst przycisku
        btnSearch.innerText = "Szukaj";
    }
}

async function triggerAISuggestion() {
    if (!lastSearchedCity || !lastSearchedTemp) {
        alert("Najpierw wyszukaj jakieś miasto, by AI miało co przeanalizować.");
        return;
    }
    
    const aiBlock = document.getElementById('aiResponseBlock');
    const aiText = document.getElementById('aiResponseText');

    aiText.innerText = "Generowanie analizy przez AI...";
    aiBlock.classList.remove('hidden');

    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                message: `Podaj krótką, praktyczną radę pogodową dla miasta: ${lastSearchedCity}. Temperatura wynosi obecnie ${lastSearchedTemp}°C.`
            })
        });
        const data = await response.json();
        aiText.innerText = data.reply;
    } catch (error) {
        aiText.innerText = error.message || "Nie udało się uzyskać odpowiedzi od bota AI.";
    }
}