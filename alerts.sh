#!/usr/bin/env bash
# alerts.sh — проверка здоровья server01, алерты в Telegram
set -euo pipefail

DISK_THRESHOLD=${1:-80}    # порог диска в %, можно передать аргументом
MEM_THRESHOLD=${2:-85}     # порог памяти в %
SERVICES=("telegram-bot" "nginx")
source "$HOME/.secrets/tg.env"

msg() {
  curl -s -X POST "https://api.telegram.org/bot${TG_BOT_TOKEN}/sendMessage" \
    -d chat_id="$TG_CHAT_ID" -d text="$1" > /dev/null
}

problems=""

# Диск
used=$(df --output=pcent / | tail -1 | tr -dc '0-9')
if [ "$used" -ge "$DISK_THRESHOLD" ]; then
  problems+="Диск / занят на ${used}% (порог ${DISK_THRESHOLD}%)"
fi

# Память
mem=$(free | awk '/Mem:/{printf "%.0f", $3/$2*100}')
if [ "$mem" -ge "$MEM_THRESHOLD" ]; then
  problems+=$'\n'"Память занята на ${mem}% (порог ${MEM_THRESHOLD}%)"
fi

# Сервисы
for s in "${SERVICES[@]}"; do
  if ! systemctl is-active --quiet "$s"; then
    problems+=$'\n'"Сервис $s не работает!"
  fi
done

# Итог
if [ -n "$problems" ]; then
  msg "SOS от server01:
$problems"
  echo "$(date '+%F %T') ALERT:$problems" >> "$HOME/projects/alerts.log"
else
  echo "$(date '+%F %T') OK: диск ${used}%, память ${mem}%" >> "$HOME/projects/alerts.log"
fi
