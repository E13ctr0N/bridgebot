#!/bin/bash

# TOR Bridge Bot - Cron Setup Script
# Альтернатива systemd timer

echo "🕐 Настройка cron для TOR Bridge Bot..."

# Путь к проекту
PROJECT_DIR="/home/$(whoami)/tor-bridge-bot"
PYTHON_PATH=$(which python3)

# Создание cron задачи
CRON_JOB="0 * * * * cd $PROJECT_DIR && $PYTHON_PATH src/main.py >> logs/cron.log 2>&1"

echo "📋 Cron задача:"
echo "$CRON_JOB"
echo ""

# Добавление в crontab
echo "Добавление задачи в crontab..."
(crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -

echo "✅ Cron настроен!"
echo "📊 Проверить задачи: crontab -l"
echo "📋 Логи: tail -f $PROJECT_DIR/logs/cron.log"
