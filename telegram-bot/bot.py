import json
import os
import time
import requests
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)
log = logging.getLogger("bot")

from config import CACHE_TTL, MAX_CITIES, TOKEN_FILE, FORECAST_TTL
from weather import get_weather, get_forecast

TOKEN = open(TOKEN_FILE).read().strip()
API = f"https://api.telegram.org/bot{TOKEN}"

CACHE_FILE = "cache.json"
USERS_FILE = "users.json"

# Города для кнопок — поправь под себя
DEFAULT_CITIES = ["Москва", "Химки", "Ульяновск", "Санкт-Петербург"]

cache = {}
users = {}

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
        logging.exception("Не удалось прочитать кэш")

def save_users():
    try:
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump(users, f)
    except OSError:
        logging.exception("Не удалось сохранить пользователей")

def load_users():
    global users
    if not os.path.exists(USERS_FILE):
        return
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            users = json.load(f)
    except (json.JSONDecodeError, OSError):
        logging.exception("Не удалось прочитать %s", USERS_FILE)

def get_user(chat_id):
    return users.setdefault(str(chat_id), {"city": None, "subscribed": False})

def keyboard():
    rows = [DEFAULT_CITIES[i:i + 2] for i in range(0, len(DEFAULT_CITIES), 2)]
    rows.append(["Погода", "Прогноз на завтра"])
    rows.append(["/help", "/subscribe", "/unsubscribe"])
    return {"keyboard": [[{"text": b} for b in row] for row in rows], "resize_keyboard": True}

def send_message(chat_id, text, kb=False):
    """Отправляет сообщение в чат с повторными попытками."""
    params = {"chat_id": chat_id, "text": text}
    if kb:
        params["reply_markup"] = json.dumps(keyboard(), ensure_ascii=False)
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

def cached_weather(city):
    key = city.strip().lower()
    entry = cache.get(key)
    if entry and time.time() - entry[0] < CACHE_TTL:
        logging.info("Ответ для %s отдан из кэша", city)
        return entry[1]
    logging.info("Кэша для %s нет — запрашиваю API", city)
    answer = get_weather(city)
    if answer:
        cache[key] = (time.time(), answer)
        save_cache()
    return answer

def cached_forecast(city):
    key = city.strip().lower() + "|tomorrow"
    entry = cache.get(key)
    if entry and time.time() - entry[0] < FORECAST_TTL:
        logging.info("Прогноз для %s отдан из кэша", city)
        return entry[1]
    logging.info("Прогноза для %s нет — запрашиваю API", city)
    answer = get_forecast(city)
    if answer:
        cache[key] = (time.time(), answer)
        save_cache()
    return answer

def remember_city(chat_id, city):
    u = get_user(chat_id)
    if u["city"] != city.strip():
        u["city"] = city.strip()
        save_users()

def answer_cities(chat_id, cities_part):
    cities = [c.strip() for c in cities_part.split(",") if c.strip()]
    unique_cities = []
    seen = set()
    for c in cities:
        k = c.lower()
        if k not in seen:
            seen.add(k)
            unique_cities.append(c)
    if not unique_cities:
        send_message(chat_id, "Не нашёл ни одного города. Напиши название города, например: Москва", kb=True)
        return
    remember_city(chat_id, unique_cities[0])
    answers = []
    for city in unique_cities:
        answer = cached_weather(city) or "Не смог узнать погоду. Проверь название города."
        answers.append(answer)
    send_message(chat_id, "\n\n".join(answers), kb=True)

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
        send_message(chat_id, "Не нашёл ни одного города. Напиши название города, например: Москва", kb=True)
        return
    remember_city(chat_id, unique_cities[0])
    answers = []
    for city in unique_cities:
        answer = cached_forecast(city) or "Не смог узнать прогноз. Проверь название города."
        answers.append(answer)
    send_message(chat_id, "\n\n".join(answers), kb=True)

def handle(update):
    """Разбирает одно обновление и отвечает на него."""
    if "message" not in update or "text" not in update["message"]:
        return
    chat_id = update["message"]["chat"]["id"]
    text = update["message"]["text"]
    log.info("msg from %s: %s", chat_id, text)
    u = get_user(chat_id)

    if text == "/start":
        send_message(chat_id, "Привет! Я бот-справочник.\n"
                      "Нажми кнопку города внизу или напиши название.\n"
                      "«Погода» и «Прогноз на завтра» — для последнего выбранного города.", kb=True)
    elif text == "/help":
        send_message(chat_id, "Что я умею:\n"
                      "Кнопка города — погода сейчас, город запоминается\n"
                      "«Погода» — погода для последнего города\n"
                      "«Прогноз на завтра» — прогноз для последнего города\n"
                      "Москва, Питер — несколько городов через запятую\n"
                      "/tomorrow Москва — прогноз на завтра\n"
                      "/subscribe — утренний прогноз последнего города\n"
                      "/unsubscribe — выключить утренний прогноз", kb=True)
    elif text in DEFAULT_CITIES:
        answer_cities(chat_id, text)
    elif text == "Погода":
        if u.get("city"):
            answer_cities(chat_id, u["city"])
        else:
            send_message(chat_id, "Сначала выбери город — нажми кнопку внизу или напиши название.", kb=True)
    elif text == "Прогноз на завтра":
        if u.get("city"):
            answer_forecast(chat_id, u["city"])
        else:
            send_message(chat_id, "Сначала выбери город — нажми кнопку внизу или напиши название.", kb=True)
    elif text == "/subscribe":
        if u.get("city"):
            u["subscribed"] = True
            save_users()
            send_message(chat_id, f"Подписка включена: утром пришлю прогноз на завтра для {u['city']}.\n/unsubscribe — выключить.", kb=True)
        else:
            send_message(chat_id, "Сначала выбери город — подпишу именно его.", kb=True)
    elif text == "/unsubscribe":
        u["subscribed"] = False
        save_users()
        send_message(chat_id, "Подписка выключена, утренние прогнозы больше не придут.", kb=True)
    elif text.startswith("/weather"):
        cities_part = text[len("/weather"):].strip()
        if not cities_part:
            send_message(chat_id, "Напиши так: /weather Москва", kb=True)
            return
        answer_cities(chat_id, cities_part)
    elif text.startswith("/tomorrow"):
        cities_part = text[len("/tomorrow"):].strip()
        if not cities_part:
            send_message(chat_id, "Напиши так: /tomorrow Москва", kb=True)
            return
        answer_forecast(chat_id, cities_part)
    elif text.lower().startswith("завтра"):
        answer_forecast(chat_id, text[len("завтра"):].strip())
    else:
        if text.startswith("/"):
            send_message(chat_id, "Такой команды я не знаю. Напиши название города, например: Москва", kb=True)
        elif text:
            answer_cities(chat_id, text)

def main():
    print("Бот запущен. Жду сообщения...")
    seen = 0
    load_cache()
    load_users()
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
