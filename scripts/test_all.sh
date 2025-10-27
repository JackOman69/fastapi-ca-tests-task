#!/bin/bash

set -e

echo "=========================================="
echo "Запуск всех тестов"
echo "=========================================="

echo ""
echo "1. Юнит-тесты..."
pytest tests/unit/ -v

echo ""
echo "2. Интеграционные тесты..."
pytest tests/test_*.py -v

echo ""
echo "3. Генерация отчета о покрытии..."
pytest tests/ --cov=app --cov-report=html --cov-report=term

echo ""
echo "=========================================="
echo "Все тесты завершены!"
echo "Отчет о покрытии: htmlcov/index.html"
echo "=========================================="
