import sys
import requests


def get_weather(city):
    """Возвращает текст погоды для города или None при ошибке."""
    try:
        r = requests.get(f"https://wttr.in/{city}?format=3", timeout=5)
        r.raise_for_status()
        return r.text.strip()
    except requests.RequestException:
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
