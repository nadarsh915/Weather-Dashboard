// static/app.js
const form = document.getElementById("searchForm");
const cityInput = document.getElementById("cityInput");
const msg = document.getElementById("message");
const card = document.getElementById("card");
const iconImg = document.getElementById("icon");
const locationEl = document.getElementById("location");
const condEl = document.getElementById("cond");
const tempEl = document.getElementById("temp");
const feelsEl = document.getElementById("feels");
const humEl = document.getElementById("hum");
const windEl = document.getElementById("wind");
const cachedNote = document.getElementById("cachedNote");

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const city = cityInput.value.trim();
  if (!city) {
    showMessage("Please type a city name.");
    return;
  }
  clearMessage();
  showMessage("Loading...", false);

  try {
    const res = await fetch(`/weather?city=${encodeURIComponent(city)}`);
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      showMessage("Error: " + (err.error || res.statusText), true);
      return;
    }
    const data = await res.json();
    if (data.error) {
      showMessage("Error: " + (data.error || "Unknown API error"), true);
      return;
    }

    // display
    locationEl.textContent = `${data.city || city}, ${data.country || ""}`;
    condEl.textContent = (data.condition || "").toUpperCase();
    tempEl.textContent = data.temperature ?? "N/A";
    feelsEl.textContent = data.feels_like ?? "N/A";
    humEl.textContent = data.humidity ?? "N/A";
    windEl.textContent = data.wind_speed ?? "N/A";
    if (data.icon) {
      iconImg.src = `https://openweathermap.org/img/wn/${data.icon}@2x.png`;
      iconImg.alt = data.condition || "";
    } else {
      iconImg.src = "";
      iconImg.alt = "";
    }
    cachedNote.textContent = data._cached ? "Served from cache (recent result)" : "";
    card.classList.remove("hidden");
    clearMessage();
  } catch (err) {
    showMessage("Network or server error. Try again.", true);
    console.error(err);
  }
});

function showMessage(text, isError = true) {
  msg.textContent = text;
  msg.style.color = isError ? "#b00020" : "#0077cc";
}
function clearMessage() {
  msg.textContent = "";
}
