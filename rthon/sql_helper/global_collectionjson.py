from __future__ import annotations
from sqlalchemy import JSON, Column, UnicodeText
from sqlalchemy.ext.mutable import MutableDict
from . import BASE, ENGINE, SESSION

class Cat_GlobalCollection_Json(BASE):
    __tablename__ = "cat_globalcollectionjson"
    keywoard = Column(UnicodeText, primary_key=True)
    json = Column(MutableDict.as_mutable(JSON))
    njson = Column(MutableDict.as_mutable(JSON))
    def __init__(self, keywoard, json, njson):
        self.keywoard = keywoard
        self.json = json
        self.njson = njson

if ENGINE is not None:
    Cat_GlobalCollection_Json.__table__.create(bind=ENGINE, checkfirst=True)

def get_collection(keywoard):
    try:
        return SESSION.get(Cat_GlobalCollection_Json, keywoard)
    finally:
        SESSION.close()

def add_collection(keywoard, json, njson=None):
    if njson is None:
        njson = {}
    if get_collection(keywoard):
        item = SESSION.get(Cat_GlobalCollection_Json, keywoard)
        if item:
            SESSION.delete(item)
    SESSION.add(Cat_GlobalCollection_Json(keywoard, json, njson))
    SESSION.commit()
    return True

def del_collection(keywoard):
    if not get_collection(keywoard):
        return False
    item = SESSION.get(Cat_GlobalCollection_Json, keywoard)
    if item:
        SESSION.delete(item)
        SESSION.commit()
        return True
    return False

def get_collections():
    try:
        return SESSION.query(Cat_GlobalCollection_Json).all()
    finally:
        SESSION.close()
