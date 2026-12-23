FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=botuser:botuser . .

RUN useradd -m -u 1000 botuser
USER botuser

CMD ["python3", "bot.py"]
