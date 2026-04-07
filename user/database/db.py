from tinydb import TinyDB, Query
from tinydb.database import Document

db1 = TinyDB('user/database/base.json', indent=4)

users = db1.table("Users")
missions = db1.table("Missions")

def get(table, user_id=None):
    if table == "users":
        if user_id == None:
            return users.all()
        else:
            try:
                return users.get(doc_id=user_id)
            except:
                return None
    if table == "missions":
        return missions.all()

def insert(table, data, user_id=None):

    if table == "users":
        try:
            doc = Document(
                value=data,
                doc_id=user_id
            )
            users.insert(doc)
        except:
            users.update(data, doc_ids=[user_id])
    if table == "missions":
        try:
            doc = Document(
                value=data,
                doc_id=user_id
            )
            missions.insert(doc)
        except:
            missions.update(data,doc_ids=[user_id])


def upd(table, data, user_id=None):

    if table == "users":
        users.update(data, doc_ids=[user_id])
    if table == "missions":
        missions.update(data, doc_ids=[user_id])

def delete(table, item_id):
    if table == "missions":
        missions.remove(Query().msg_id == item_id)
