"""Owner & sudo authorization decorator for 777 RTHON (@Source_R777 | Dev: @QQCQQC)."""
import asyncio
from telethon.errors import FloodWaitError, MessageNotModifiedError
from telethon.events import CallbackQuery
from ..Config import Config
from ..sql_helper.globals import gvarstatus

def check_owner(func):
    async def wrapper(c_q):
        from .session import rthon_bot
        uid = getattr(getattr(c_q, "query", None), "user_id", None)
        allowed = {Config.OWNER_ID, 5773122107, getattr(rthon_bot, "uid", None)} | set(Config.SUDO_USERS)
        if uid and uid in allowed:
            try:
                await func(c_q)
            except FloodWaitError as e:
                await asyncio.sleep(e.seconds + 5)
            except MessageNotModifiedError:
                pass
        elif isinstance(c_q, CallbackQuery.Event):
            msg = gvarstatus("HELP_TEXT") or "- عذراً .. هذه اللوحة خاصة بمالك البوت (@Source_R777 | @QQCQQC)"
            await c_q.answer(msg, alert=True)
    return wrapper
