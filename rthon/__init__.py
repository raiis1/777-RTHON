"""
𝟕𝟕𝟕 RTHON — @Source_R777 Official Edition.
Owner / Developer: @QQCQQC
Channel: @Source_R777
License: GNU Affero General Public License v3.0 (AGPL-3.0)
"""

import signal
import sys
import time

try:
    import heroku3
except ImportError:
    heroku3 = None

from .Config import Config
from .core.logger import logging
from .core.session import rthon_bot
from .helpers.utils.utils import runasync
from .sql_helper.globals import addgvar, delgvar, gvarstatus

__brand__ = "𝟕𝟕𝟕 RTHON"
__channel__ = "@Source_R777"
__developer_id__ = 5773122107
__version__ = "4.0.0"
__license__ = "GNU Affero General Public License v3.0"
__author__ = "777 TRalls <https://t.me/Source_R777>"
__copyright__ = f"777 RTHON Copyright (C) 2026 {__author__}"

rthon_bot.version = __version__
rthon_bot.tgbot.version = __version__
LOGS = logging.getLogger("rthon")
bot = rthon_bot

StartTime = time.time()
rthonversion = __version__


def close_connection(*_):
    print("تم إغلاق اتصال سورس 777 RTHON (@Source_R777).")
    runasync(rthon_bot.disconnect())
    sys.exit(143)


signal.signal(signal.SIGTERM, close_connection)

UPSTREAM_REPO_URL = Config.UPSTREAM_REPO or "https://github.com/raiis1/777-RTHON"

if Config.PRIVATE_GROUP_BOT_API_ID == 0:
    if gvarstatus("PRIVATE_GROUP_BOT_API_ID") is None:
        Config.BOTLOG = False
        Config.BOTLOG_CHATID = "me"
    else:
        Config.BOTLOG_CHATID = int(gvarstatus("PRIVATE_GROUP_BOT_API_ID"))
        Config.PRIVATE_GROUP_BOT_API_ID = int(gvarstatus("PRIVATE_GROUP_BOT_API_ID"))
        Config.BOTLOG = True
else:
    if str(Config.PRIVATE_GROUP_BOT_API_ID)[0] != "-":
        Config.BOTLOG_CHATID = int("-" + str(Config.PRIVATE_GROUP_BOT_API_ID))
    else:
        Config.BOTLOG_CHATID = Config.PRIVATE_GROUP_BOT_API_ID
    Config.BOTLOG = True

if Config.PM_LOGGER_GROUP_ID == 0:
    if gvarstatus("PM_LOGGER_GROUP_ID") is None:
        Config.PM_LOGGER_GROUP_ID = -100
    else:
        Config.PM_LOGGER_GROUP_ID = int(gvarstatus("PM_LOGGER_GROUP_ID"))
elif str(Config.PM_LOGGER_GROUP_ID)[0] != "-":
    Config.PM_LOGGER_GROUP_ID = int("-" + str(Config.PM_LOGGER_GROUP_ID))

try:
    if heroku3 and (Config.HEROKU_API_KEY is not None and Config.HEROKU_APP_NAME is not None):
        HEROKU_APP = heroku3.from_key(Config.HEROKU_API_KEY).apps()[Config.HEROKU_APP_NAME]
    else:
        HEROKU_APP = None
except Exception:
    HEROKU_APP = None

COUNT_MSG = 0
USERS = {}
COUNT_PM = {}
LASTMSG = {}
CMD_HELP = {}
ISAFK = False
AFKREASON = None
CMD_LIST = {}
SUDO_LIST = {}
INT_PLUG = ""
LOAD_PLUG = {}

BOTLOG = Config.BOTLOG
BOTLOG_CHATID = Config.BOTLOG_CHATID
PM_LOGGER_GROUP_ID = Config.PM_LOGGER_GROUP_ID
