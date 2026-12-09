import graphene

class TaskType(graphene.ObjectType):
    id = graphene.ID(required=True)
    title = graphene.String(required=True)
    description = graphene.String()
    completed = graphene.Boolean(required=True)
    created_at = graphene.DateTime()