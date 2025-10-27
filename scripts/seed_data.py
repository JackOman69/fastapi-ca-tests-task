import asyncio
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.db.models.activity import Activity
from app.db.models.building import Building
from app.db.models.organization import Organization
from app.db.models.phone import OrganizationPhone


async def seed_data():
    engine = create_async_engine(settings.DATABASE_URL)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        # Buildings
        buildings_data = [
            {"address": "г. Москва, ул. Ленина 1", "latitude": 55.7558, "longitude": 37.6173},
            {"address": "г. Москва, ул. Пушкина 10", "latitude": 55.7522, "longitude": 37.6156},
            {"address": "г. Москва, пр. Мира 15", "latitude": 55.7695, "longitude": 37.6393},
            {"address": "г. СПб, Невский пр. 20", "latitude": 59.9311, "longitude": 30.3609},
            {"address": "г. СПб, ул. Рубинштейна 5", "latitude": 59.9280, "longitude": 30.3498},
            {"address": "г. Екатеринбург, ул. Ленина 8", "latitude": 56.8431, "longitude": 60.6454},
            {
                "address": "г. Новосибирск, ул. Красный пр. 12",
                "latitude": 55.0084,
                "longitude": 82.9357,
            },
            {"address": "г. Казань, ул. Баумана 25", "latitude": 55.7887, "longitude": 49.1221},
            {
                "address": "г. Нижний Новгород, ул. Большая Покровская 30",
                "latitude": 56.2965,
                "longitude": 43.9361,
            },
            {
                "address": "г. Самара, ул. Молодогвардейская 18",
                "latitude": 53.2001,
                "longitude": 50.1500,
            },
        ]

        buildings = []
        for data in buildings_data:
            building = Building(**data)
            session.add(building)
            buildings.append(building)

        await session.flush()

        # Activities
        food_id = uuid4()
        auto_id = uuid4()

        activities_data = [
            {"id": food_id, "name": "Еда", "level": 1},
            {"name": "Мясная продукция", "parent_id": food_id, "level": 2},
            {"name": "Молочная продукция", "parent_id": food_id, "level": 2},
            {"name": "Хлебобулочные изделия", "parent_id": food_id, "level": 2},
            {"id": auto_id, "name": "Автомобили", "level": 1},
            {"name": "Грузовые", "parent_id": auto_id, "level": 2},
            {"name": "Легковые", "parent_id": auto_id, "level": 2},
            {"name": "Запчасти", "parent_id": auto_id, "level": 2},
            {"name": "Аксессуары", "parent_id": auto_id, "level": 2},
            {"name": "Услуги", "level": 1},
            {"name": "IT", "level": 1},
            {"name": "Образование", "level": 1},
        ]

        activities = []
        for data in activities_data:
            activity = Activity(**data)
            session.add(activity)
            activities.append(activity)

        await session.flush()

        # Organizations
        organizations_data = [
            {"name": "ООО Рога и Копыта", "building_id": buildings[0].id},
            {"name": "ИП Иванов", "building_id": buildings[1].id},
            {"name": "АО Молочный завод", "building_id": buildings[2].id},
            {"name": "ООО Мясокомбинат", "building_id": buildings[0].id},
            {"name": "Пекарня Хлебушек", "building_id": buildings[3].id},
            {"name": "Автосалон Премиум", "building_id": buildings[4].id},
            {"name": "Грузовики и Ко", "building_id": buildings[5].id},
            {"name": "Запчасти Авто", "building_id": buildings[6].id},
            {"name": "IT Решения", "building_id": buildings[7].id},
            {"name": "Школа программирования", "building_id": buildings[8].id},
            {"name": "Консалтинг Плюс", "building_id": buildings[9].id},
            {"name": "Ресторан Вкусно", "building_id": buildings[1].id},
            {"name": "Кафе Уютное", "building_id": buildings[2].id},
            {"name": "Магазин Продукты", "building_id": buildings[3].id},
            {"name": "Сервис Авто", "building_id": buildings[4].id},
            {"name": "Компьютерный центр", "building_id": buildings[5].id},
            {"name": "Курсы английского", "building_id": buildings[6].id},
            {"name": "Юридические услуги", "building_id": buildings[7].id},
            {"name": "Медицинский центр", "building_id": buildings[8].id},
            {"name": "Фитнес клуб", "building_id": buildings[9].id},
        ]

        organizations = []
        for data in organizations_data:
            org = Organization(**data)
            session.add(org)
            organizations.append(org)

        await session.flush()

        # Phones
        phones_data = [
            {"organization_id": organizations[0].id, "phone_number": "+8-923-666-13-13"},
            {"organization_id": organizations[1].id, "phone_number": "+8-800-555-35-35"},
            {"organization_id": organizations[2].id, "phone_number": "+7-495-123-45-67"},
            {"organization_id": organizations[3].id, "phone_number": "8-812-987-65-43"},
        ]

        for data in phones_data:
            phone = OrganizationPhone(**data)
            session.add(phone)

        await session.commit()
        print("✅ Тестовые данные успешно загружены!")


if __name__ == "__main__":
    asyncio.run(seed_data())
