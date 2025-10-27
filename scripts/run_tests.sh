#!/bin/bash

set -e

echo "Запуск тестов..."

if [ "$1" == "coverage" ]; then
    echo "Запуск с покрытием кода..."
    pytest --cov=app --cov-report=html --cov-report=term
    echo "Отчет о покрытии сохранен в htmlcov/index.html"
elif [ "$1" == "watch" ]; then
    echo "Запуск в режиме watch..."
    pytest-watch
else
    pytest -v
fi
