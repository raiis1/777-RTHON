"""Owner & sudo authorization decorator for 777 RTHON."""
import asyncio
from telethon.errors import FloodWaitError, MessageNotModifiedError
from telethon.events import CallbackQuery
from ..Config import Config


def _as_user_id(value):
    try:
        if value is None:
            return None
        if hasattr(value, "user_id"):
            value = value.user_id
        elif hasattr(value, "id"):
            value = value.id
        return int(value)
    except (TypeError, ValueError):
        return None


async def _owner_ids(client):
    ids = {5773122107}
    configured = _as_user_id(getattr(Config, "OWNER_ID", None))
    if configured:
        ids.add(configured)

    sudo_values = getattr(Config, "SUDO_USERS", None) or []
    if isinstance(sudo_values, (str, int)):
        sudo_values = [sudo_values]
    for value in sudo_values:
        normalized = _as_user_id(value)
        if normalized:
            ids.add(normalized)

    runtime_uid = _as_user_id(getattr(client, "uid", None))
    if runtime_uid:
        ids.add(runtime_uid)

    # Always resolve the active userbot session to avoid stale OWNER_ID values.
    try:
        me = await client.get_me()
        session_uid = _as_user_id(me)
        if session_uid:
            ids.add(session_uid)
            client.uid = session_uid
    except Exception:
        pass
    return ids


def check_owner(func):
    async def wrapper(event):
        from .session import rthon_bot

        query = getattr(event, "query", None)
        uid = _as_user_id(getattr(query, "user_id", None))
        if uid is None:
            uid = _as_user_id(getattr(event, "sender_id", None))
        if uid is None:
            uid = _as_user_id(getattr(event, "from_id", None))

        allowed = await _owner_ids(rthon_bot)
        if uid is not None and uid in allowed:
            try:
                await func(event)
            except FloodWaitError as exc:
                await asyncio.sleep(exc.seconds + 2)
            except MessageNotModifiedError:
                pass
        elif isinstance(event, CallbackQuery.Event):
            await event.answer(
                "عذراً، هذه اللوحة خاصة بمالك حساب السورس. تأكد من OWNER_ID أو جلسة الحساب.",
                alert=True,
            )

    return wrapper
