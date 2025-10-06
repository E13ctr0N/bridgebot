#!/bin/bash

# TOR Bridge Bot - Cleanup Script
# Очистка временных файлов и логов

echo "🧹 Очистка временных файлов..."

# Удаление логов
if [ -d "logs" ]; then
    echo "📝 Удаление логов..."
    rm -rf logs/
fi

# Удаление базы данных
if [ -f "bridges.db" ]; then
    echo "🗄️ Удаление базы данных..."
    rm -f bridges.db
fi

# Удаление Python кэша
if [ -d "src/__pycache__" ]; then
    echo "🐍 Удаление Python кэша..."
    rm -rf src/__pycache__/
fi

# Удаление .pyc файлов
echo "🔍 Поиск и удаление .pyc файлов..."
find . -name "*.pyc" -delete
find . -name "*.pyo" -delete

echo "✅ Очистка завершена!"
