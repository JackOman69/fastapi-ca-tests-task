from uuid import UUID

from app.core.exceptions import ActivityLevelExceededException, NotFoundException
from app.db.repositories.activity_repository import ActivityRepository
from app.schemas.activity import ActivityDetail, ActivitySummary, ActivityTree


class ActivityService:
    """Сервис для работы с видами деятельности"""

    def __init__(self, activity_repo: ActivityRepository):
        self.activity_repo = activity_repo

    async def get_tree(self) -> list[ActivityTree]:
        """Получить дерево видов деятельности"""

        activities = await self.activity_repo.get_tree()

        activity_dict: dict[UUID, ActivityTree] = {}
        root_activities: list[ActivityTree] = []

        for activity in activities:
            activity_tree = ActivityTree(
                id=activity.id,
                name=activity.name,
                level=activity.level,
                parent_id=activity.parent_id,
                children=[],
            )
            activity_dict[activity.id] = activity_tree

        for activity in activities:
            activity_tree = activity_dict[activity.id]

            if activity.parent_id is None:
                root_activities.append(activity_tree)
            else:
                parent = activity_dict.get(activity.parent_id)
                if parent:
                    parent.children.append(activity_tree)

        return root_activities

    async def get_by_id(self, activity_id: UUID) -> ActivityDetail:
        """Получить вид деятельности по ID"""

        activity = await self.activity_repo.get_by_id(activity_id)
        if not activity:
            raise NotFoundException("Activity", activity_id)

        return ActivityDetail.model_validate(activity)

    async def get_descendants(self, activity_id: UUID) -> list[UUID]:
        """Получить все ID дочерних видов деятельности"""

        activity = await self.activity_repo.get_by_id(activity_id)
        if not activity:
            raise NotFoundException("Activity", activity_id)

        descendants = await self.activity_repo.get_descendants(activity_id)
        return descendants

    async def validate_level(self, parent_id: UUID = None) -> int:
        """Проверить и вернуть уровень для нового вида деятельности"""

        if parent_id is None:
            return 1

        parent_level = await self.activity_repo.get_level(parent_id)
        if parent_level == 0:
            raise NotFoundException("Activity", parent_id)

        new_level = parent_level + 1
        if new_level > 3:
            raise ActivityLevelExceededException(3)

        return new_level

    async def get_children(self, parent_id: UUID) -> list[ActivitySummary]:
        """Получить прямых потомков вида деятельности"""

        parent = await self.activity_repo.get_by_id(parent_id)
        if not parent:
            raise NotFoundException("Activity", parent_id)

        children = await self.activity_repo.get_children(parent_id)
        return [ActivitySummary.model_validate(child) for child in children]

    async def get_root_activities(self) -> list[ActivitySummary]:
        """Получить корневые виды деятельности (без родителя)"""

        root_activities = await self.activity_repo.get_root_activities()
        return [ActivitySummary.model_validate(activity) for activity in root_activities]

    async def get_activity_path(self, activity_id: UUID) -> list[ActivitySummary]:
        """Получить путь от корня до указанного вида деятельности"""

        activity = await self.activity_repo.get_by_id(activity_id)
        if not activity:
            raise NotFoundException("Activity", activity_id)

        path = []
        current = activity

        while current:
            path.insert(0, ActivitySummary.model_validate(current))
            if current.parent_id:
                current = await self.activity_repo.get_by_id(current.parent_id)
            else:
                current = None

        return path
