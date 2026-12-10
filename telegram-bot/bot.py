import json
import os
import time
import requests
import logging
logging.basicConfig(level=logging.INFO)
from config import CACHE_TTL, MAX_CITIES, TOKEN_FILE, FORECAST_TTL
from weather import get_weather, get_forecast


TOKEN = open(TOKEN_FILE).read().strip()
API = f"https://api.telegram.org/bot{TOKEN}"

cache = {}


def cached_weather(city):
    key = city.strip().lower()
    entry = cache.get(key)
    if entry and time.time() - entry[0] < CACHE_TTL:
        logging.info("Ответ для %s отдан из кэша", city)
        return entry[1] + " (из кэша)"
    logging.info("Кэша для %s нет — запрашиваю API", city)
    answer = get_weather(city)
    if answer:
        cache[key] = (time.time(), answer)
        save_cache()
    return answer
CACHE_FILE = "cache.json"


def cached_forecast(city):
    key = city.strip().lower() + "|tomorrow"
    entry = cache.get(key)
    if entry and time.time() - entry[0] < FORECAST_TTL:
        logging.info("Прогноз для %s отдан из кэша", city)
        return entry[1] + " (из кэша)"
    logging.info("Прогноза для %s нет — запрашиваю API", city)
    answer = get_forecast(city)
    if answer:
        cache[key] = (time.time(), answer)
        save_cache()
    return answer



def save_cache():
    try:
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(cache, f)
    except OSError:
        logging.exception("Не удалось сохранить кэш")


def load_cache():
    global cache
    if not os.path.exists(CACHE_FILE):
        return
    try:
        with open(CACHE_FILE, "r", encoding="utf-8") as f:
            cache = json.load(f)
    except (json.JSONDecodeError, OSError):
        logging.exception("Не удалось прочитать кэш из %s", CACHE_FILE)


def send_message(chat_id, text):
    """Отправляет сообщение в чат с повторными попытками."""
    params = {"chat_id": chat_id, "text": text}
    for attempt in range(1, 4):
        try:
            r = requests.post(f"{API}/sendMessage", params=params, timeout=10)
            if r.status_code == 200:
                return
            logging.error("sendMessage %s: %s (попытка %s)", r.status_code, r.text, attempt)
        except requests.RequestException as e:
            logging.error("sendMessage недоступен: %s (попытка %s)", e, attempt)
        time.sleep(3)
    logging.error("sendMessage не удалось после 3 попыток")




def answer_cities(chat_id, cities_part):
    cities = [c.strip() for c in cities_part.split(",") if c.strip()]
    unique_cities = []
    seen_keys = set()
    for c in cities:
        k = c.lower()
        if k not in seen_keys:
            seen_keys.add(k)
            unique_cities.append(c)
    if not unique_cities:
        send_message(chat_id, "Не нашёл ни одного города. Напиши название города, например: Москва")
        return
    answers = []
    for city in unique_cities:
        answer = cached_weather(city) or "Не смог узнать погоду. Проверь название города."
        answers.append(answer)
    send_message(chat_id, "\n\n".join(answers))






def answer_forecast(chat_id, cities_part):
    cities = [c.strip() for c in cities_part.split(",") if c.strip()]
    unique_cities = []
    seen = set()
    for c in cities:
        k = c.lower()
        if k not in seen:
            seen.add(k)
            unique_cities.append(c)
    if not unique_cities:
        send_message(chat_id, "Не нашёл ни одного города. Напиши название города, например: Москва")
        return
    answers = []
    for city in unique_cities:
        answer = cached_forecast(city) or "Не смог узнать прогноз. Проверь название города."
        answers.append(answer)
    send_message(chat_id, "\n\n".join(answers))


def handle(update):
    """Разбирает одно обновление и отвечает на него."""
    if "message" not in update or "text" not in update["message"]:
        return
    chat_id = update["message"]["chat"]["id"]
    text = update["message"]["text"]

    if text == "/start":
        send_message(chat_id, "Привет! Я бот-справочник.\n/weather <города> — погода\n/help — список команд")
    elif text == "/help":
        send_message(chat_id, "Что я умею:\n"
                      "Москва — погода сейчас (просто напиши название)\n"
                      "Москва, Питер — несколько городов через запятую\n"
                      "/tomorrow Москва — прогноз на завтра\n"
                      "завтра Москва — то же самое без слэша\n"
                      "/weather Москва — то же самое, старый формат")
    elif text.startswith("/weather"):
        cities_part = text[len("/weather"):].strip()
        if not cities_part:
            send_message(chat_id, "Напиши так: /weather Москва")
            return
        answer_cities(chat_id, cities_part)
    elif text.startswith("/tomorrow"):
        cities_part = text[len("/tomorrow"):].strip()
        if not cities_part:
            send_message(chat_id, "Напиши так: /tomorrow Москва")
            return
        answer_forecast(chat_id, cities_part)
    elif text.lower().startswith("завтра"):
        answer_forecast(chat_id, text[len("завтра"):].strip())
    else:
        if text.startswith("/"):
            send_message(chat_id, "Такой команды я не знаю. Напиши название города, например: Москва")
        elif text:
            answer_cities(chat_id, text)


def main():
    print("Бот запущен. Жду сообщения...")
    seen = 0
    load_cache()
    while True:
        try:
            params = {"offset": seen + 1, "timeout": 30}
            r = requests.get(f"{API}/getUpdates", params=params, timeout=40)
            r.raise_for_status()
            updates = r.json()["result"]
        except requests.RequestException as e:
            print(f"Сбой сети: {e}. Подожду 10 секунд и попробую снова.")
            time.sleep(10)
            continue
        for update in updates:
            try:
                handle(update)
            except Exception as e:
                print(f"Ошибка обработки обновления {update.get('update_id')}: {e}")
            seen = update["update_id"]


main()
