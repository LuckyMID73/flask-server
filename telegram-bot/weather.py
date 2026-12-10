import sys
import logging
import requests

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger(__name__)


def get_weather(city):
    """Возвращает текст погоды для города или None при ошибке."""
    try:
        r = requests.get(f"https://wttr.in/{city}?format=3", timeout=5)
        r.raise_for_status()
        return r.text.strip()
    except requests.RequestException as exc:
        log.warning("Ошибка API для %s: %s", city, exc)
        return None


def get_forecast(city):
    """Возвращает прогноз на завтра для города или None при ошибке."""
    try:
        r = requests.get(f"https://wttr.in/{city}?format=j1&lang=ru", timeout=5)
        r.raise_for_status()
        data = r.json()
        day = data["weather"][1]  # [0] — сегодня, [1] — завтра
        hourly = day["hourly"]
        rain = max(int(h.get("chanceofrain", 0)) for h in hourly)
        mid = min(hourly, key=lambda h: abs(int(h["time"]) - 1200))
        desc = mid.get("lang_ru", mid["weatherDesc"])[0]["value"]
        text = f"Завтра в {city}: от {day['mintempC']} до {day['maxtempC']}°C, {desc}"
        if rain >= 40:
            text += f", вероятность дождя {rain}%"
        return text
    except (requests.RequestException, KeyError, IndexError, ValueError) as exc:
        log.warning("Ошибка прогноза для %s: %r", city, exc)
        return None


def main():
    if len(sys.argv) < 2:
        print("Использование: python3 weather.py <город>")
        return
    city = sys.argv[1]
    result = get_weather(city)
    if result is None:
        print("Не удалось получить погоду. Проверь город и интернет.")
    else:
        print(result)


if __name__ == "__main__":
    main()
