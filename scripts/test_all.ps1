Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Запуск всех тестов" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan

Write-Host ""
Write-Host "1. Юнит-тесты..." -ForegroundColor Yellow
pytest tests/unit/ -v

Write-Host ""
Write-Host "2. Интеграционные тесты..." -ForegroundColor Yellow
pytest tests/test_*.py -v

Write-Host ""
Write-Host "3. Генерация отчета о покрытии..." -ForegroundColor Yellow
pytest tests/ --cov=app --cov-report=html --cov-report=term

Write-Host ""
Write-Host "==========================================" -ForegroundColor Green
Write-Host "Все тесты завершены!" -ForegroundColor Green
Write-Host "Отчет о покрытии: htmlcov/index.html" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Green
