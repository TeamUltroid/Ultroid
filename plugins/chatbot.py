# Ultroid - UserBot
# Copyright (C) 2021-2026 TeamUltroid
#
# This file is a part of < https://github.com/TeamUltroid/Ultroid/ >
# PLease read the GNU Affero General Public License in
# <https://www.github.com/TeamUltroid/Ultroid/blob/main/LICENSE/>.

from . import get_help

__doc__ = get_help("help_chatbot")


from pyUltroid.fns.tools import get_chatbot_reply

from . import LOGS, eod, get_string, inline_mention, udB, ultroid_cmd


@ultroid_cmd(pattern="repai")
async def im_lonely_chat_with_me(event):
    reply = await event.get_reply_message() if event.reply_to else None
    parts = event.text.split(" ", 1)
    message = reply.message if reply else (parts[1] if len(parts) > 1 else "")
    if not message:
        return await eod(event, get_string("tban_1"), time=10)
    reply_ = await get_chatbot_reply(message=message)
    await event.eor(reply_ or "`ChatBot: all AI providers failed, check logs.`")


@ultroid_cmd(pattern="addai")
async def add_chatBot(event):
    await chat_bot_fn(event, type_="add")


@ultroid_cmd(pattern="remai")
async def rem_chatBot(event):
    await chat_bot_fn(event, type_="remov")


@ultroid_cmd(pattern="listai")
async def lister(event):
    key = udB.get_key("CHATBOT_USERS") or {}
    users = key.get(event.chat_id, [])
    if not users:
        return await event.eor(get_string("chab_2"), time=5)
    personas = (udB.get_key("CHATBOT_PERSONAS") or {}).get(event.chat_id, {})
    msg = "**Total List Of AI Enabled Users In This Chat :**\n\n"
    for i in users:
        try:
            user = await event.client.get_entity(int(i))
            user = inline_mention(user)
        except BaseException:
            user = f"`{i}`"
        msg += f"• {user}\n"
        if persona := personas.get(i):
            msg += f"   __{persona}__\n"
    await event.eor(msg, link_preview=False)


async def chat_bot_fn(event, type_):
    reply = await event.get_reply_message() if event.reply_to else None
    # `.addai [user] | personality`
    parts = event.text.split(maxsplit=1)
    target, _, persona = (x.strip() for x in (parts[1] if len(parts) > 1 else "").partition("|"))
    if reply:
        user_ = reply.sender
        persona = persona or target  # replying: the whole text is the personality
    elif target:
        try:
            user_ = await event.client.get_entity(await event.client.parse_id(target))
        except Exception as er:
            if event.is_private and not persona:
                # in a DM, `.addai <text>` with no `|` means a personality for the chat partner
                user_, persona = await event.get_chat(), target
            else:
                LOGS.info(f"chatbot: can't resolve {target}: {er}")
                user_ = None
    else:
        # event.chat is only a cache lookup and is often None for outgoing msgs
        user_ = await event.get_chat() if event.is_private else None
    if not user_:
        return await eod(
            event,
            get_string("chab_1"),
        )
    key = udB.get_key("CHATBOT_USERS") or {}
    personas = udB.get_key("CHATBOT_PERSONAS") or {}
    chat = event.chat_id
    user = user_.id
    if type_ == "add":
        if persona:
            personas.setdefault(chat, {})[user] = persona
        if key.get(chat):
            if user not in key[chat]:
                key[chat].append(user)
        else:
            key.update({chat: [user]})
    elif type_ == "remov":
        if key.get(chat):
            if user in key[chat]:
                key[chat].remove(user)
            if chat in key and not key[chat]:
                del key[chat]
        personas.get(chat, {}).pop(user, None)
        if chat in personas and not personas[chat]:
            del personas[chat]
    udB.set_key("CHATBOT_USERS", key)
    udB.set_key("CHATBOT_PERSONAS", personas)
    msg = f"**ChatBot:**\n{type_}ed {inline_mention(user_)}"
    if type_ == "add" and (p := personas.get(chat, {}).get(user)):
        msg += f"\n**Personality:** __{p}__"
    await event.eor(msg)
