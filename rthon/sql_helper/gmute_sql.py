try:
    from . import BASE, ENGINE, SESSION
except ImportError as e:
    raise Exception("Hello!") from e

from sqlalchemy import Column, String


class GMute(BASE):
    __tablename__ = "gmute"
    sender = Column(String(14), primary_key=True)

    def __init__(self, sender):
        self.sender = str(sender)


if ENGINE is not None:
    GMute.__table__.create(bind=ENGINE, checkfirst=True)


def is_gmuted(sender_id):
    try:
        return SESSION.query(GMute).all()
    except BaseException:
        return None
    finally:
        SESSION.close()


def gmute(sender):
    adder = GMute(str(sender))
    SESSION.add(adder)
    SESSION.commit()


def ungmute(sender):
    if rem := SESSION.query(GMute).get((str(sender))):
        SESSION.delete(rem)
        SESSION.commit()
