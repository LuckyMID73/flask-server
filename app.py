from flask import Flask, request
from markupsafe import escape
from datetime import datetime

app = Flask(__name__)

PAGE = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="utf-8">
    <title>Мой первый сервер</title>
    <style>
        body {
            font-family: sans-serif;
            background: #1e1e2e;
            color: #f5f5f5;
            text-align: center;
            padding-top: 80px;
        }
        h1 { color: #7dd3fc; }
        .card {
            display: inline-block;
            background: #2a2a3d;
            padding: 20px 40px;
            border-radius: 12px;
        }
        .time {
            font-size: 2em;
            font-weight: bold;
            color: #a5f3a5;
            font-family: monospace;
        }
        input {
            font-size: 1.1em;
            padding: 8px 12px;
            border-radius: 8px;
            border: 1px solid #7dd3fc;
            background: #1e1e2e;
            color: #f5f5f5;
        }
        button {
            font-size: 1.1em;
            padding: 8px 20px;
            border-radius: 8px;
            border: none;
            background: #7dd3fc;
            color: #1e1e2e;
            cursor: pointer;
        }
        a { color: #f9a8d4; }
    </style>
</head>
<body>
    <h1>Привет! Это мой первый сервер.</h1>
    <p>Я его собрал сам — и он живой.</p>
    <div class="card">
        Сейчас на сервере:<br>
        <span class="time" id="time">{time}</span>
    </div>
    <p>
        <form action="/greet" method="get">
            <input type="text" name="name" placeholder="Как тебя зовут?">
            <button type="submit">Поздороваться</button>
        </form>
    </p>
    <p><a href="/about">Что это за сервер?</a></p>
    <script>
        function tick() {
            fetch("/time")
                .then(response => response.text())
                .then(t => {
                    document.getElementById("time").textContent = t;
                });
        }
        tick();
        setInterval(tick, 1000);
    </script>
</body>
</html>
"""

@app.route("/")
def index():
    now = datetime.now().strftime("%H:%M:%S")
    return PAGE.replace("{time}", now)

@app.route("/greet")
def greet():
    name = request.args.get("name", "")
    if name:
        return f"<h1>Привет, {escape(name)}!</h1><p>Рад видеть тебя на моём сервере.</p><p><a href='/'>← Назад</a></p>"
    return "<h1>А как тебя зовут?</h1><p><a href='/'>← Назад, заполнить поле</a></p>"

@app.route("/about")
def about():
    return "<h1>Обо мне</h1><p>Это учебный сервер на Debian + Flask. " \
           "Запущен как служба systemd, живёт в VirtualBox.</p><p><a href='/'>← Назад</a></p>"

@app.route("/time")
def time():
    return datetime.now().strftime("%H:%M:%S")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)

