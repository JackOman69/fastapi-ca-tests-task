# Тесты API

## Запуск тестов

### Установка зависимостей
```bash
uv pip install -e ".[dev]"
```

### Настройка тестовой базы данных
Тесты используют **SQLite in-memory** базу данных - настройка не требуется!
База создается автоматически для каждого теста и удаляется после завершения.

### Запуск всех тестов
```bash
pytest
```

### Запуск конкретного файла
```bash
pytest tests/test_buildings.py
```

### Запуск с покрытием
```bash
pytest --cov=app --cov-report=html
```

## Структура тестов

### Интеграционные тесты (tests/)
- `test_health.py` - тесты health check endpoint
- `test_buildings.py` - тесты endpoints зданий
- `test_activities.py` - тесты endpoints деятельностей
- `test_organizations.py` - тесты endpoints организаций
- `test_integration.py` - интеграционные тесты
- `test_edge_cases.py` - граничные случаи и безопасность

### Юнит-тесты (tests/unit/)
- `test_activity_service.py` - тесты сервиса деятельностей
- `test_building_service.py` - тесты сервиса зданий
- `test_organization_service.py` - тесты сервиса организаций
- `test_models.py` - тесты моделей SQLAlchemy
- `test_repositories.py` - тесты репозиториев
- `test_schemas.py` - тесты Pydantic схем
- `test_exceptions.py` - тесты исключений

## Фикстуры

- `client` - HTTP клиент для тестирования API
- `db_session` - сессия SQLite in-memory базы данных
- `auth_headers` - заголовки аутентификации
- `sample_building` - тестовое здание
- `sample_activity` - тестовая деятельность
- `sample_organization` - тестовая организация

## Преимущества SQLite in-memory

- **Быстрота**: тесты выполняются в 10-100 раз быстрее
- **Изоляция**: каждый тест получает чистую базу
- **Простота**: не требуется настройка PostgreSQL
- **CI/CD**: работает везде без дополнительных сервисов

## Ограничения

- Геопространственные запросы используют упрощенную логику (bbox вместо radius)
- Некоторые PostgreSQL-специфичные функции недоступны
- Для production используется PostgreSQL с PostGIS
