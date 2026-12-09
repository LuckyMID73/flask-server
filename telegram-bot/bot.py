import time
import requests
from weather import get_weather


TOKEN = open("token.txt").read().strip()
API = f"https://api.telegram.org/bot{TOKEN}"


def send_message(chat_id, text):
    """Отправляет сообщение в чат."""
    params = {"chat_id": chat_id, "text": text}
    requests.post(f"{API}/sendMessage", params=params, timeout=10)


def handle(update):
    """Разбирает одно обновление и отвечает на него."""
    if "message" not in update or "text" not in update["message"]:
        return
    chat_id = update["message"]["chat"]["id"]
    text = update["message"]["text"]

    if text == "/start":
        send_message(chat_id, "Привет! Я бот-справочник. Команды:\n/weather <город> — погода")
    elif text.startswith("/weather "):
        city = text[len("/weather "):].strip()
        answer = get_weather(city) or "Не смог узнать погоду. Проверь название города."
        send_message(chat_id, answer)
    elif text == "/weather":
        send_message(chat_id, "Напиши так: /weather Москва")
    else:
        send_message(chat_id, "Не понимаю. Есть команда /weather <город>")


def main():
    print("Бот запущен. Жду сообщения...")
    seen = 0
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
