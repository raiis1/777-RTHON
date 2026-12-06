import json
import os
import re

from telethon.events import CallbackQuery

from rthon import rthon_bot


@rthon_bot.tgbot.on(CallbackQuery(data=re.compile(b"troll_(.*)")))
async def on_plug_in_callback_query_handler(event):
    timestamp = int(event.pattern_match.group(1).decode("UTF-8"))
    if os.path.exists("./rthon/troll.txt"):
        jsondata = json.load(open("./rthon/troll.txt"))
        try:
            message = jsondata[f"{timestamp}"]
            userid = message["userid"]
            ids = [userid]
            if event.query.user_id in ids:
                reply_pop_up_alert = (
                    "دعبـل مطـي الرسـاله مـو الك 🧑🏻‍🦯🦓"
                )
            else:
                encrypted_tcxt = message["text"]
                reply_pop_up_alert = encrypted_tcxt
        except KeyError:
            reply_pop_up_alert = "اووبس .. هذه الرسـالة لم تعد موجـوده"
    else:
        reply_pop_up_alert = "اووبس .. هذه الرسـالة لم تعد موجـوده"
    await event.answer(reply_pop_up_alert, cache_time=0, alert=True)
