import graphene
from app.types import TaskType
from app.services import task_service

class Query(graphene.ObjectType):
    tasks = graphene.List(TaskType)
    task = graphene.Field(TaskType, id=graphene.ID(required=True))

    def resolve_tasks(self, info):
        return task_service.get_all_tasks()

    def resolve_task(self, info, id):
        return task_service.get_task(id)