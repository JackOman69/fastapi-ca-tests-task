param(
    [string]$Mode = "default"
)

Write-Host "Запуск тестов..." -ForegroundColor Green

switch ($Mode) {
    "coverage" {
        Write-Host "Запуск с покрытием кода..." -ForegroundColor Yellow
        pytest --cov=app --cov-report=html --cov-report=term
        Write-Host "Отчет о покрытии сохранен в htmlcov/index.html" -ForegroundColor Green
    }
    default {
        pytest -v
    }
}
