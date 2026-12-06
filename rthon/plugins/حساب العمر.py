# 777 RTHON — @Source_R777 Edition (Dev: @QQCQQC)

from datetime import datetime

from rthon import rthon_bot
from ..core.managers import edit_or_reply


@rthon_bot.rthon_cmd(pattern="حساب العمر(?:\s|$)([\s\S]*)")
async def _(event):
    yar = (event.pattern_match.group(1) or "").strip()
    if not yar or not yar.isdigit():
        return await edit_or_reply(event, "**✾╎استخـدم الامـر كالتالـي .. `.حساب العمر 2000`**")
    year_now = datetime.now().year
    my_age = year_now - int(yar)
    await edit_or_reply(event, f"**🚹╎عمرك هـو :** `{my_age}` سنة")
