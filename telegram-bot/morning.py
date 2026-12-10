#!/usr/bin/env python3
"""Утренний прогноз: читает users.json, шлёт прогноз подписчикам."""
import json
import os
import time
import requests
import logging
logging.basicConfig(level=logging.INFO)
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import TOKEN_FILE
from weather import get_forecast

BASE = os.path.dirname(os.path.abspath(__file__))
TOKEN = open(os.path.join(BASE, TOKEN_FILE) if not os.path.isabs(TOKEN_FILE) else TOKEN_FILE).read().strip()
API = f"https://api.telegram.org/bot{TOKEN}"
USERS_FILE = os.path.join(BASE, "users.json")

def send(chat_id, text):
    for attempt in range(1, 4):
        try:
            r = requests.post(f"{API}/sendMessage", params={"chat_id": chat_id, "text": text}, timeout=10)
            if r.status_code == 200:
                return
            logging.error("sendMessage %s: %s (попытка %s)", r.status_code, r.text, attempt)
        except requests.RequestException as e:
            logging.error("sendMessage недоступен: %s (попытка %s)", e, attempt)
        time.sleep(3)
    logging.error("sendMessage не удалось после 3 попыток")

def main():
    if not os.path.exists(USERS_FILE):
        logging.info("users.json нет — подписчиков нет")
        return
    try:
        users = json.load(open(USERS_FILE, encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        logging.exception("Не удалось прочитать users.json")
        return
    sent = 0
    for chat_id, info in users.items():
        if not info.get("subscribed") or not info.get("city"):
            continue
        forecast = get_forecast(info["city"]) or "Не смог узнать прогноз на завтра."
        send(chat_id, f"Доброе утро! Прогноз на завтра — {info['city']}:\n\n{forecast}")
        sent += 1
    logging.info("Отправлено прогнозов: %s", sent)

main()
