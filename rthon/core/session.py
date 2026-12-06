"""Telethon session bootstrap for 777 RTHON (@Source_R777 Edition)."""

import sys

from telethon.network.connection.tcpabridged import ConnectionTcpAbridged
from telethon.sessions import StringSession

from ..Config import Config
from .client import RthonClient

__version__ = "4.0.0"

loop = None

if Config.STRING_SESSION:
    session = StringSession(str(Config.STRING_SESSION))
else:
    session = "rthon_777"

try:
    rthon_bot = RthonClient(
        session=session,
        api_id=Config.APP_ID,
        api_hash=Config.API_HASH,
        loop=loop,
        app_version=__version__,
        connection=ConnectionTcpAbridged,
        auto_reconnect=True,
        connection_retries=None,
    )
except Exception as e:
    print(f"STRING_SESSION - {e}")
    sys.exit(1)

rthon_bot.tgbot = tgbot = RthonClient(
    session="RthonTgbot",
    api_id=Config.APP_ID,
    api_hash=Config.API_HASH,
    loop=loop,
    app_version=__version__,
    connection=ConnectionTcpAbridged,
    auto_reconnect=True,
    connection_retries=None,
)
if Config.TG_BOT_TOKEN:
    rthon_bot.tgbot = tgbot = tgbot.start(bot_token=Config.TG_BOT_TOKEN)
