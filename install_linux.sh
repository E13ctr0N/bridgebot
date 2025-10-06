#!/bin/bash

# TOR Bridge Bot - Linux Installation Script
# Запуск: bash install_linux.sh

echo "🚀 Установка TOR Bridge Bot на Linux..."

# Проверка прав root
if [ "$EUID" -ne 0 ]; then
    echo "❌ Запустите скрипт с правами root: sudo bash install_linux.sh"
    exit 1
fi

# Создание пользователя для бота (если не существует)
BOT_USER="tor-bridge-bot"
if ! id "$BOT_USER" &>/dev/null; then
    echo "👤 Создание пользователя $BOT_USER..."
    useradd -m -s /bin/bash "$BOT_USER"
fi

# Создание директории
BOT_DIR="/home/$BOT_USER/tor-bridge-bot"
echo "📁 Создание директории $BOT_DIR..."
mkdir -p "$BOT_DIR"

# Копирование файлов
echo "📋 Копирование файлов..."
cp -r src/ "$BOT_DIR/"
cp requirements.txt "$BOT_DIR/"
cp .env "$BOT_DIR/"
cp README.md "$BOT_DIR/"
cp .gitignore "$BOT_DIR/"

# Создание директории для логов
mkdir -p "$BOT_DIR/logs"

# Установка прав
chown -R "$BOT_USER:$BOT_USER" "$BOT_DIR"
chmod +x "$BOT_DIR/src/main.py"

# Установка зависимостей
echo "📦 Установка зависимостей..."
sudo -u "$BOT_USER" pip3 install -r "$BOT_DIR/requirements.txt"

# Копирование systemd файлов
echo "⚙️ Настройка systemd..."
cp tor-bridge-bot.service /etc/systemd/system/
cp tor-bridge-bot.timer /etc/systemd/system/

# Обновление путей в service файле
sed -i "s|username|$BOT_USER|g" /etc/systemd/system/tor-bridge-bot.service
sed -i "s|/home/username/tor-bridge-bot|$BOT_DIR|g" /etc/systemd/system/tor-bridge-bot.service

# Перезагрузка systemd
systemctl daemon-reload

# Включение и запуск таймера
echo "🕐 Настройка автоматического запуска (каждый час)..."
systemctl enable tor-bridge-bot.timer
systemctl start tor-bridge-bot.timer

# Проверка статуса
echo "✅ Установка завершена!"
echo ""
echo "📊 Статус сервиса:"
systemctl status tor-bridge-bot.timer --no-pager
echo ""
echo "📋 Полезные команды:"
echo "  systemctl status tor-bridge-bot.timer    # Статус таймера"
echo "  systemctl list-timers tor-bridge-bot     # Следующий запуск"
echo "  journalctl -u tor-bridge-bot.service     # Логи"
echo "  systemctl stop tor-bridge-bot.timer      # Остановить"
echo "  systemctl start tor-bridge-bot.timer     # Запустить"
echo ""
echo "🔧 Не забудьте настроить .env файл в $BOT_DIR/.env"
