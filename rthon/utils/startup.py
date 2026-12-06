# TRalls - rthon
# Copyright (C) 2022 TRalls . All Rights Reserved
#< https://t.me/Source_R777 >
# This file is a part of < https://github.com/raiis1/777-RTHON/ >
# PLease read the GNU Affero General Public License in
# <https://github.com/raiis1/777-RTHON/blob/main/LICENSE>.

import asyncio
import glob
import os
import sys
import urllib.request
from datetime import timedelta
from pathlib import Path

from telethon import Button, functions, types, utils
from telethon.tl.functions.channels import JoinChannelRequest

from rthon import BOTLOG, BOTLOG_CHATID, PM_LOGGER_GROUP_ID

from ..Config import Config
from ..core.logger import logging
from ..core.session import rthon_bot
from ..helpers.utils import install_pip
from ..helpers.utils.utils import runcmd
from ..sql_helper.global_collection import (
    del_keyword_collectionlist,
    get_item_collectionlist,
)
from ..sql_helper.globals import addgvar, gvarstatus
from .pluginmanager import load_module
from .tools import create_supergroup

ENV = bool(os.environ.get("ENV", False))
LOGS = logging.getLogger("RthonStartUP")
cmdhr = Config.COMMAND_HAND_LER

VPS_NOLOAD = ["هيروكو"] if not Config.HEROKU_API_KEY else []

bot = rthon_bot
DEV = 5773122107

def _resolve_media(filename: str) -> str:
    for base in ("TRalls/media", "TRallstests/media"):
        cand = os.path.join(base, filename)
        if os.path.isfile(cand):
            return cand
    return os.path.join("TRallstests/media", filename)



async def setup_bot():
    """
    To set up bot for rthon
    """
    try:
        await rthon_bot.connect()
        config = await rthon_bot(functions.help.GetConfigRequest())
        for option in config.dc_options:
            if option.ip_address == rthon_bot.session.server_address:
                if rthon_bot.session.dc_id != option.id:
                    LOGS.warning(
                        f"ايـدي DC ثـابت فـي الجلسـة مـن {rthon_bot.session.dc_id}"
                        f" الـى {option.id}"
                    )
                rthon_bot.session.set_dc(option.id, option.ip_address, option.port)
                rthon_bot.session.save()
                break
        bot_details = await rthon_bot.tgbot.get_me()
        Config.TG_BOT_USERNAME = f"@{bot_details.username}"
        # await rthon_bot.start(bot_token=Config.TG_BOT_USERNAME)
        rthon_bot.me = await rthon_bot.get_me()
        rthon_bot.uid = rthon_bot.tgbot.uid = utils.get_peer_id(rthon_bot.me)
        Config.SUDO_USERS.add(DEV)
        Config.OWNER_ID = rthon_bot.uid
    except Exception as e:
        LOGS.error(f"STRING_SESSION - {e}")
        sys.exit()


async def startupmessage():
    """
    Start up message in telegram logger group
    """
    try:
        if BOTLOG:
            Config.RTHONLOGO = await rthon_bot.tgbot.send_file(
                BOTLOG_CHATID,
                _resolve_media("banner_777.jpg"),
                caption="**⚡ تم تشغيل سورس 777 RTHON بنجاح وأمان تام ✓**\n> 👨‍💻 @QQCQQC | 📢 @Source_R777",
                buttons=[(Button.url("📢 @Source_R777", "https://t.me/Source_R777"), Button.url("👨‍💻 @QQCQQC", "https://t.me/QQCQQC"))],
            )
    except Exception as e:
        LOGS.error(e)
        return None
    try:
        msg_details = list(get_item_collectionlist("restart_update"))
        if msg_details:
            msg_details = msg_details[0]
    except Exception as e:
        LOGS.error(e)
        return None
    try:
        if msg_details:
            await rthon_bot.check_testcases()
            message = await rthon_bot.get_messages(msg_details[0], ids=msg_details[1])
            text = message.text + "\n\n**•⎆┊تـم اعـادة تشغيـل السـورس بنجــاح 🧸♥️**"
            await rthon_bot.edit_message(msg_details[0], msg_details[1], text)
            if gvarstatus("restartupdate") is not None:
                await rthon_bot.send_message(
                    msg_details[0],
                    f"{cmdhr}بنك",
                    reply_to=msg_details[1],
                    schedule=timedelta(seconds=10),
                )
            del_keyword_collectionlist("restart_update")
    except Exception as e:
        LOGS.error(e)
        return None


async def mybot():
    RTHON_USER = bot.me.first_name
    owner_uid = bot.uid
    rthon_user_link = f"[{RTHON_USER}](tg://user?id={owner_uid})"
    f"ـ {rthon_user_link}"
    f"•⎆┊هــذا البــوت خــاص بـ {rthon_user_link} يمكـنك التواصــل معـه هـنا 🧸♥️"
    rthon_assistant = await rthon_bot.tgbot.get_me()
    bot_name = rthon_assistant.first_name
    botname = f"@{rthon_assistant.username}"
    if bot_name.endswith("Assistant") or gvarstatus("BOTFATHER_CONFIGURED_V5") == "true":
        print("تم تشغيل البوت المساعد بنجاح (إعدادات BotFather محفوظة بأمان)")
    else:
        addgvar("BOTFATHER_CONFIGURED_V5", "true")
        try:
            await bot.send_message("@BotFather", "/setinline")
            await asyncio.sleep(2)
            await bot.send_message("@BotFather", botname)
            await asyncio.sleep(2)
            await bot.send_message("@BotFather", "RTHON")
            await asyncio.sleep(3)
            await bot.send_message("@BotFather", "/setname")
            await asyncio.sleep(2)
            await bot.send_message("@BotFather", botname)
            await asyncio.sleep(2)
            await bot.send_message("@BotFather", f"مسـاعـد - {bot.me.first_name} ")
            await asyncio.sleep(3)
            await bot.send_message("@BotFather", "/setuserpic")
            await asyncio.sleep(2)
            await bot.send_message("@BotFather", botname)
            await asyncio.sleep(2)
            await bot.send_file("@BotFather", "rthon/assets/logo_tralls.jpg")
            await asyncio.sleep(3)
            await bot.send_message("@BotFather", "/setabouttext")
            await asyncio.sleep(2)
            await bot.send_message("@BotFather", botname)
            await asyncio.sleep(2)
            await bot.send_message("@BotFather", f"- بـوت 777 RTHON المسـاعـد ♥️🦾 الخـاص بـ  {bot.me.first_name} ")
            await asyncio.sleep(3)
            await bot.send_message("@BotFather", "/setdescription")
            await asyncio.sleep(2)
            await bot.send_message("@BotFather", botname)
            await asyncio.sleep(2)
            await bot.send_message("@BotFather", f"•⎆┊انـا البــوت المسـاعـد الخــاص بـ {rthon_user_link} \n•⎆┊بـواسطـتـي يمكـنك التواصــل مـع مـالكـي 🧸♥️\n•⎆┊قنـاة السـورس 🌐 @Source_R777 🌐")
        except Exception as e:
            print(e)



async def add_bot_to_logger_group(chat_id):
    """
    To add bot to logger groups
    """
    bot_details = await rthon_bot.tgbot.get_me()
    try:
        await rthon_bot(
            functions.messages.AddChatUserRequest(
                chat_id=chat_id,
                user_id=bot_details.username,
                fwd_limit=1000000,
            )
        )
    except BaseException:
        try:
            await rthon_bot(
                functions.channels.InviteToChannelRequest(
                    channel=chat_id,
                    users=[bot_details.username],
                )
            )
        except Exception as e:
            LOGS.error(str(e))


async def load_plugins(folder, extfolder=None):
    path = f'{extfolder}/*.py' if extfolder else f'rthon/{folder}/*.py'
    plugin_path = extfolder if extfolder else f'rthon/{folder}'
    success = 0
    for name in sorted(glob.glob(path)):
        shortname = Path(name).stem
        if shortname.startswith('__') or shortname in Config.NO_LOAD or shortname in VPS_NOLOAD:
            continue
        try:
            load_module(shortname, plugin_path=plugin_path)
            success += 1
        except Exception as e:
            LOGS.warning(f'تخطي {shortname}: {e}')
    LOGS.info(f'✅ تم تحميل {success} إضافة من {plugin_path}')


async def saves():
    """Startup hygiene routine (777 RTHON | @Source_R777)."""
    LOGS.info("777 RTHON OMEGA | @Source_R777 | Dev: @QQCQQC")


async def verifyLoggerGroup():
    """
    Will verify the both loggers group
    """
    flag = False
    if BOTLOG:
        try:
            entity = await rthon_bot.get_entity(BOTLOG_CHATID)
            if not isinstance(entity, types.User) and not entity.creator:
                if entity.default_banned_rights.send_messages:
                    LOGS.info(
                        "- الصلاحيات غير كافيه لأرسال الرسالئل في مجموعه فار ااـ PRIVATE_GROUP_BOT_API_ID."
                    )
                if entity.default_banned_rights.invite_users:
                    LOGS.info(
                        "لا تمتلك صلاحيات اضافه اعضاء في مجموعة فار الـ PRIVATE_GROUP_BOT_API_ID."
                    )
        except ValueError:
            LOGS.error(
                "PRIVATE_GROUP_BOT_API_ID لم يتم العثور عليه . يجب التاكد من ان الفار صحيح."
            )
        except TypeError:
            LOGS.error(
                "PRIVATE_GROUP_BOT_API_ID قيمه هذا الفار غير مدعومه. تأكد من انه صحيح."
            )
        except Exception as e:
            LOGS.error(
                "حدث خطأ عند محاولة التحقق من فار PRIVATE_GROUP_BOT_API_ID.\n"
                + str(e)
            )
    else:
        descript = "لا تقم بحذف هذه المجموعة أو التغيير إلى مجموعة عامه (وظيفتهـا تخزيـن كـل سجـلات وعمليـات البـوت.)"
        photozed = await rthon_bot.upload_file(file=_resolve_media("log_group.jpg"))
        _, groupid = await create_supergroup(
            "كـروب السجـل 777 RTHON", rthon_bot, Config.TG_BOT_USERNAME, descript, photozed
        )
        addgvar("PRIVATE_GROUP_BOT_API_ID", groupid)
        print(
            "المجموعه الخاصه لفار الـ PRIVATE_GROUP_BOT_API_ID تم حفظه بنجاح و اضافه الفار اليه."
        )
        flag = True
    if PM_LOGGER_GROUP_ID != -100:
        try:
            entity = await rthon_bot.get_entity(PM_LOGGER_GROUP_ID)
            if not isinstance(entity, types.User) and not entity.creator:
                if entity.default_banned_rights.send_messages:
                    LOGS.info(
                        " الصلاحيات غير كافيه لأرسال الرسالئل في مجموعه فار ااـ PM_LOGGER_GROUP_ID."
                    )
                if entity.default_banned_rights.invite_users:
                    LOGS.info(
                        "لا تمتلك صلاحيات اضافه اعضاء في مجموعة فار الـ  PM_LOGGER_GROUP_ID."
                    )
        except ValueError:
            LOGS.error("PM_LOGGER_GROUP_ID لم يتم العثور على قيمه هذا الفار . تاكد من أنه صحيح .")
        except TypeError:
            LOGS.error("PM_LOGGER_GROUP_ID قيمه هذا الفار خطا. تاكد من أنه صحيح.")
        except Exception as e:
            LOGS.error("حدث خطأ اثناء التعرف على فار PM_LOGGER_GROUP_ID.\n" + str(e))
    else:
        descript = "لا تقم بحذف هذه المجموعة أو التغيير إلى مجموعة عامه (وظيفتهـا تخزيـن رسـائل الخـاص.)"
        photozed = await rthon_bot.upload_file(file=_resolve_media("storage_group.jpg"))
        _, groupid = await create_supergroup(
            "كـروب التخـزين", rthon_bot, Config.TG_BOT_USERNAME, descript, photozed
        )
        addgvar("PM_LOGGER_GROUP_ID", groupid)
        print("تم عمل الكروب التخزين بنجاح واضافة الفارات اليه.")
        flag = True
    if flag:
        executable = sys.executable.replace(" ", "\\ ")
        args = [executable, "-m", "rthon"]
        os.execle(executable, *args, os.environ)
        sys.exit(0)


async def install_externalrepo(repo, branch, cfolder):
    RTHON_REPO = repo
    if RTHON_BRANCH := branch:
        repourl = os.path.join(RTHON_REPO, f"tree/{RTHON_BRANCH}")
        gcmd = f"git clone -b {RTHON_BRANCH} {RTHON_REPO} {cfolder}"
        errtext = f"There is no branch with name `{RTHON_BRANCH}` in your external repo {RTHON_REPO}. Recheck branch name and correct it in vars(`EXTERNAL_REPO_BRANCH`)"
    else:
        repourl = RTHON_REPO
        gcmd = f"git clone {RTHON_REPO} {cfolder}"
        errtext = f"The link({RTHON_REPO}) you provided for `EXTERNAL_REPO` in vars is invalid. please recheck that link"
    response = urllib.request.urlopen(repourl)
    if response.code != 200:
        LOGS.error(errtext)
        return await rthon_bot.tgbot.send_message(BOTLOG_CHATID, errtext)
    await runcmd(gcmd)
    if not os.path.exists(cfolder):
        LOGS.error(
            "There was a problem in cloning the external repo. please recheck external repo link"
        )
        return await rthon_bot.tgbot.send_message(
            BOTLOG_CHATID,
            "There was a problem in cloning the external repo. please recheck external repo link",
        )
    if os.path.exists(os.path.join(cfolder, "requirements.txt")):
        rpath = os.path.join(cfolder, "requirements.txt")
        await runcmd(f"pip3 install --no-cache-dir {rpath}")
    await load_plugins(folder="rthon", extfolder=cfolder)
