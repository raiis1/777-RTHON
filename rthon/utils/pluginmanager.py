"""Secure plugin loader for 777 RTHON (@Source_R777 Edition | Dev: @QQCQQC)."""

import importlib
import sys
from pathlib import Path

from rthon import CMD_HELP, LOAD_PLUG

from ..Config import Config
from ..core import LOADED_CMDS, PLG_INFO
from ..core.logger import logging
from ..core.managers import edit_delete, edit_or_reply
from ..core.session import rthon_bot
from ..helpers.tools import media_type
from ..helpers.utils import _rthontools, _rthonutils, _format, install_pip, reply_id
from .decorators import admin_cmd, sudo_cmd

LOGS = logging.getLogger("777")


def load_module(shortname, plugin_path=None):
    if shortname.startswith("__"):
        return
    if shortname.endswith("_"):
        path = Path(f"rthon/plugins/{shortname}.py")
        name = f"rthon.plugins.{shortname}"
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        LOGS.info(f"تـم تثبيت ملـف {shortname}")
    else:
        if plugin_path is None:
            path = Path(f"rthon/plugins/{shortname}.py")
            name = f"rthon.plugins.{shortname}"
        else:
            path = Path(f"{plugin_path}/{shortname}.py")
            name = f"{plugin_path}/{shortname}".replace("/", ".")
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        mod.bot = rthon_bot
        mod.LOGS = LOGS
        mod.Config = Config
        mod._format = _format
        mod.tgbot = rthon_bot.tgbot
        mod.sudo_cmd = sudo_cmd
        mod.CMD_HELP = CMD_HELP
        mod.reply_id = reply_id
        mod.admin_cmd = admin_cmd
        mod._rthonutils = _rthonutils
        mod._rthontools = _rthontools
        mod.media_type = media_type
        mod.edit_delete = edit_delete
        mod.install_pip = install_pip
        mod.parse_pre = _format.parse_pre
        mod.edit_or_reply = edit_or_reply
        mod.logger = logging.getLogger(shortname)
        mod.borg = rthon_bot
        spec.loader.exec_module(mod)
        sys.modules[f"rthon.plugins.{shortname}"] = mod
        LOGS.info(f"تـم تثبيت ملـف {shortname}")


def remove_plugin(shortname):
    try:
        cmd = []
        if shortname in PLG_INFO:
            cmd += PLG_INFO[shortname]
        else:
            cmd = [shortname]
        for cmdname in cmd:
            if cmdname in LOADED_CMDS:
                for i in LOADED_CMDS[cmdname]:
                    rthon_bot.remove_event_handler(i)
                del LOADED_CMDS[cmdname]
        return True
    except Exception as e:
        LOGS.error(e)
    try:
        for i in LOAD_PLUG[shortname]:
            rthon_bot.remove_event_handler(i)
        del LOAD_PLUG[shortname]
    except BaseException:
        pass
    try:
        name = f"rthon.plugins.{shortname}"
        for i in reversed(range(len(rthon_bot._event_builders))):
            ev, cb = rthon_bot._event_builders[i]
            if cb.__module__ == name:
                del rthon_bot._event_builders[i]
    except BaseException as exc:
        raise ValueError from exc
