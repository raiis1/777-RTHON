try:
    from . import BASE, ENGINE, SESSION
except ImportError as e:
    raise AttributeError from e

from sqlalchemy import BigInteger, Column, Numeric, String, UnicodeText


class Welcome(BASE):
    __tablename__ = "catwelcome"
    chat_id = Column(String(32), primary_key=True)
    previous_welcome = Column(BigInteger)
    reply = Column(UnicodeText)
    f_mesg_id = Column(Numeric)

    def __init__(self, chat_id, previous_welcome, reply, f_mesg_id):
        self.chat_id = str(chat_id)
        self.previous_welcome = previous_welcome
        self.reply = reply
        self.f_mesg_id = f_mesg_id


if ENGINE is not None:
    Welcome.__table__.create(bind=ENGINE, checkfirst=True)


def _get_row(chat_id):
    return SESSION.query(Welcome).filter(Welcome.chat_id == str(chat_id)).one_or_none()


def get_welcome(chat_id):
    try:
        return _get_row(chat_id)
    finally:
        SESSION.close()


def get_current_welcome_settings(chat_id):
    try:
        return _get_row(chat_id)
    except BaseException:
        return None
    finally:
        SESSION.close()


def add_welcome_setting(chat_id, previous_welcome, reply, f_mesg_id):
    try:
        rem = _get_row(chat_id)
        existed = rem is not None
        if rem is not None:
            SESSION.delete(rem)
            SESSION.commit()
        adder = Welcome(str(chat_id), previous_welcome, reply, f_mesg_id)
        SESSION.add(adder)
        SESSION.commit()
        return not existed
    finally:
        SESSION.close()


def rm_welcome_setting(chat_id):
    try:
        rem = _get_row(chat_id)
        if rem is not None:
            SESSION.delete(rem)
            SESSION.commit()
            return True
        return False
    except BaseException:
        return False
    finally:
        SESSION.close()


def update_previous_welcome(chat_id, previous_welcome):
    try:
        row = _get_row(chat_id)
        if row is not None:
            row.previous_welcome = previous_welcome
            SESSION.commit()
    finally:
        SESSION.close()
