#!/bin/bash
set -e

echo "🚀 Запуск системы управления спортивными событиями..."

# Проверка Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker не установлен"
    exit 1
fi
echo "✅ Docker установлен"

# Создание директорий
echo "📁 Создание директорий..."
mkdir -p frontend proxy static templates tests

# Инициализация Docker Swarm
if ! docker node ls > /dev/null 2>&1; then
    echo "🔧 Инициализация Docker Swarm..."
    docker swarm init --advertise-addr 127.0.0.1 2>/dev/null || true
fi

# Запуск контейнеров
echo "🐳 Запуск Docker контейнеров..."
docker-compose up -d

# Ожидание
echo "⏳ Ожидание запуска..."
sleep 10

echo ""
echo "✅ Система успешно развернута!"
echo "🌐 Приложение: http://localhost"
echo ""
