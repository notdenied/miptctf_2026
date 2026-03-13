#!/bin/bash

echo "=========================================="
echo "🔧 Сборка CTF контейнера"
echo "=========================================="

docker build -t black_box_hunter:latest .

echo ""
echo "=========================================="
echo "📦 Извлечение архива для участников"
echo "=========================================="

docker create --name temp_ctf black_box_hunter:latest

docker cp temp_ctf:/app/build/source.tar.gz ./source.tar.gz

docker rm temp_ctf

echo "✅ Архив создан: source.tar.gz"
echo ""
echo "📁 Содержимое архива (проверяем, что сервера НЕТ):"
tar -tzf source.tar.gz

echo ""
echo "=========================================="
echo "🚀 ЗАПУСК СЕРВЕРА (только у организатора)"
echo "=========================================="
echo "Сервер будет доступен по адресу: http://ВАШ_IP:5000"
echo "Участники будут отправлять решения сюда"
echo ""
echo "📤 Отдайте файл source.tar.gz участникам"
echo ""

mkdir -p submissions

docker run -p 5000:5000 -v $(pwd)/submissions:/app/uploads black_box_hunter:latest