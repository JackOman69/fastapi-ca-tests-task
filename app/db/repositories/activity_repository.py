from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.activity import Activity
from app.db.repositories.base import BaseRepository


class ActivityRepository(BaseRepository[Activity]):
    """Репозиторий для работы с видами деятельности."""

    def __init__(self, session: AsyncSession):
        super().__init__(session, Activity)

    async def get_tree(self) -> list[Activity]:
        activity_tree = select(Activity).order_by(Activity.level, Activity.name)
        result = await self.session.execute(activity_tree)
        return list(result.scalars().all())

    async def get_descendants(self, activity_id: UUID) -> list[UUID]:
        descendants = []
        to_process = [activity_id]
        processed = set()

        while to_process:
            current_id = to_process.pop(0)
            if current_id in processed:
                continue
            processed.add(current_id)

            children_query = select(Activity.id).where(Activity.parent_id == current_id)
            result = await self.session.execute(children_query)
            children = result.scalars().all()

            for child_id in children:
                descendants.append(child_id)
                to_process.append(child_id)

        return descendants

    async def get_level(self, activity_id: UUID) -> int:
        """Получить уровень вида деятельности"""

        activity_level = select(Activity.level).where(Activity.id == activity_id)
        result = await self.session.execute(activity_level)
        level = result.scalar_one_or_none()
        return level if level is not None else 0

    async def get_children(self, parent_id: UUID) -> list[Activity]:
        """Получить потомков вида деятельности"""

        activity_children = select(Activity).where(Activity.parent_id == parent_id)
        result = await self.session.execute(activity_children)
        return list(result.scalars().all())

    async def get_root_activities(self) -> list[Activity]:
        """Получить корневые виды деятельности (без родителя)"""

        root_activities = select(Activity).where(Activity.parent_id.is_(None))
        result = await self.session.execute(root_activities)
        return list(result.scalars().all())
