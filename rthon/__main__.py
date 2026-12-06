import sys
import rthon
from rthon import BOTLOG_CHATID, PM_LOGGER_GROUP_ID
from .Config import Config
from .core.logger import logging
from .core.session import rthon_bot
from .utils import mybot
from .utils import (
    add_bot_to_logger_group,
    load_plugins,
    saves,
    setup_bot,
    startupmessage,
    verifyLoggerGroup,
)

LOGS = logging.getLogger("777")

print(rthon.__copyright__)
print(f"المرخصة بموجب شروط  {rthon.__license__}")

cmdhr = Config.COMMAND_HAND_LER

try:
    LOGS.info("⌭ بـدء تنزيـل TRalls ⌭")
    rthon_bot.loop.run_until_complete(setup_bot())
    LOGS.info("⌭ بـدء تشغيـل البـوت ⌭")
except Exception as e:
    LOGS.error(f"{e}")
    sys.exit()


try:
    LOGS.info("⌭ جـار تفعيـل وضـع الانـلاين ⌭")
    rthon_bot.loop.run_until_complete(mybot())
    LOGS.info("✓ تـم تفعيـل الانـلاين .. بـنجـاح ✓")
except Exception as e:
    LOGS.error(f"- {e}")

try:
    LOGS.info("⌭ جـاري تحميـل الملحقـات ⌭")
    rthon_bot.loop.create_task(saves())
    LOGS.info("✓ تـم تحميـل الملحقـات .. بنجـاح ✓")
except Exception as e:
    LOGS.error(f"- {e}")



async def startup_process():
    await verifyLoggerGroup()
    await load_plugins("plugins")
    await load_plugins("assistant")
    print("➖➖➖➖➖ 𝟕𝟕𝟕 𝐑𝐓𝐇𝐎𝐍™ ➖➖➖➖➖")
    print("تـم التنصـيب .. بنجـاح ✓")
    print(
        f"⌔┊تـم تنصيـب 777 RTHON يـوزربـوت . . بنجـاح 🧸♥️ \n\n⌔┊تحيـاتي .. @QQCQQC | @Source_R777\n⌔┊قنـاة السـورس ↶.\n🌐┊@Source_R777 "
    )
    print("➖➖➖➖➖ 𝟕𝟕𝟕 𝐑𝐓𝐇𝐎𝐍™ ➖➖➖➖➖")
    await verifyLoggerGroup()
    await add_bot_to_logger_group(BOTLOG_CHATID)
    if PM_LOGGER_GROUP_ID != -100:
        await add_bot_to_logger_group(PM_LOGGER_GROUP_ID)
    await startupmessage()
    return



rthon_bot.loop.run_until_complete(startup_process())
if len(sys.argv) not in (1, 3, 4):
    rthon_bot.disconnect()
else:
    try:
        rthon_bot.run_until_disconnected()
    except ConnectionError:
        pass
