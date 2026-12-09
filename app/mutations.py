import graphene
from app.types import TaskType
from app.services import task_service

class CreateTask(graphene.Mutation):
    class Arguments:
        title = graphene.String(required=True)
        description = graphene.String()

    task = graphene.Field(TaskType)

    def mutate(self, info, title, description=None):
        return CreateTask(task=task_service.create_task(title, description))

class UpdateTask(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)
        title = graphene.String()
        description = graphene.String()
        completed = graphene.Boolean()

    task = graphene.Field(TaskType)

    def mutate(self, info, id, **fields):
        return UpdateTask(task=task_service.update_task(id, **fields))

class DeleteTask(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)

    ok = graphene.Boolean()

    def mutate(self, info, id):
        return DeleteTask(ok=task_service.delete_task(id))

class Mutation(graphene.ObjectType):
    create_task = CreateTask.Field()
    update_task = UpdateTask.Field()
    delete_task = DeleteTask.Field()    