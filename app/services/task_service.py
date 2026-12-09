from datetime import datetime, timezone
from bson import ObjectId
from bson.errors import InvalidId
from app.database import tasks_collection

def _oid(task_id):
    try:
        return ObjectId(task_id)
    except InvalidId:
        raise ValueError("Invalid task id")

def _to_dict(doc):
    if not doc:
        return None
    doc["id"] = str(doc.pop("_id"))
    return doc

def get_all_tasks():
    cursor = tasks_collection.find().sort("created_at", -1)
    return [_to_dict(doc) for doc in cursor]

def get_task(task_id):
    return _to_dict(tasks_collection.find_one({"_id": _oid(task_id)}))



def create_task(title, description=None):
    doc = {
        "title": title,
        "description": description,
        "completed": False,
        "created_at": datetime.now(timezone.utc),
    }
    result = tasks_collection.insert_one(doc)
    return get_task(result.inserted_id)

def update_task(task_id, **fields):
    fields = {k: v for k, v in fields.items() if v is not None}
    if fields:
        tasks_collection.update_one({"_id": _oid(task_id)}, {"$set": fields})
    return get_task(task_id)

def delete_task(task_id):
    result = tasks_collection.delete_one({"_id": _oid(task_id)})
    return result.deleted_count == 1    