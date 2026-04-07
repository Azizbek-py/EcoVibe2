from telegram import Update, InlineKeyboardMarkup, ReplyKeyboardMarkup
from telegram.constants import ParseMode
from settings import *
from .user_buttons import *
from .user_messages import *
from .database.db import insert, get, upd, delete


# ================= LOG =================
async def log_deleter(type, user_id, context):
    messages = []

    for t in type:
        messages += context.user_data.get(t, [])

    for msg_id in messages:
        try:
            await context.bot.delete_message(chat_id=user_id, message_id=msg_id)
        except:
            pass

    # tozalash
    for t in type:
        context.user_data[t] = []


async def log_adder(type, msg_id, context):
    for m in msg_id:
        context.user_data.setdefault(str(type), []).append(m)


# ================= START =================
async def start(update: Update, context):
    user_id = update.effective_chat.id
    user = get(table="users", user_id=user_id)
    full_name = update.effective_chat.full_name

    member = await context.bot.get_chat_member(
        chat_id=NEWS_CHANNEL_ID,
        user_id=user_id
    )

    if member.status not in ['member', 'administrator', 'creator']:
        msg = await update.message.reply_text(
            text=join_channel_mes,
            reply_markup=InlineKeyboardMarkup(channel_but)
        )
        await log_adder("temp", [msg.message_id], context)
        return

    # ADMIN
    if user_id == int(ADMIN_ID):
        msg = await update.message.reply_text(
            "Admin panel",
            reply_markup=ReplyKeyboardMarkup(
                [["Hammaga xabar"], ["Ro'yxatdan o'tganlar"], ["Qo'shish", "O'chirish"]],
                resize_keyboard=True
            )
        )
        insert(table="users", user_id=user_id, data={
            "name": full_name,
            "id": user_id,
            "stage": "start"
        })

        await log_deleter(["temp", "messages"], user_id, context)
        await log_adder("messages", [msg.message_id, update.message.message_id], context)
        return

    # USER
    if user and user.get("number"):
        upd(table="users", user_id=user_id, data={"stage": "start"})

        msg = await update.message.reply_text(
            text=start_mes.format(user.get("fname")),
            parse_mode=ParseMode.HTML,
            reply_markup=ReplyKeyboardMarkup(start_but, resize_keyboard=True)
        )

        await log_deleter(["temp", "messages"], user_id, context)
        await log_adder("messages", [msg.message_id, update.message.message_id], context)

    else:
        insert(table="users", user_id=user_id, data={
            "name": full_name,
            "id": user_id,
            "stage": "get_name"
        })

        msg = await update.message.reply_text(
            text=get_full_name_mes,
            parse_mode=ParseMode.HTML
        )

        await log_deleter(["messages"], user_id, context)
        await log_adder("temp", [msg.message_id, update.message.message_id], context)


# ================= TEXT =================
async def text(update: Update, context):
    user_id = update.effective_chat.id
    message = update.message.text

    user = get(table="users", user_id=user_id)
    try:
        stage = user.get("stage")
    except:
        stage = "start"
    # ========= HASHARLAR =========
    if message == "Hashar|Tadbir":
        missions = get(table="missions")


        if not missions:
            msg = await update.message.reply_text("Hozircha hashar yo‘q", reply_markup=ReplyKeyboardMarkup(start_but, resize_keyboard=True))
            await log_adder("temp", [msg.message_id, update.message.message_id], context)
            return

        for m in missions:
            loc = await context.bot.send_location(
                chat_id=user_id,
                latitude=m["latitude"],
                longitude=m["longitude"]
            )

            cap = await context.bot.send_message(
                chat_id=user_id,
                text=m["caption"],
                reply_markup=ReplyKeyboardMarkup(start_but, resize_keyboard=True)
            )
            await log_deleter(["temp"], user_id, context)
            await log_adder("temp", [loc.message_id, cap.message_id, update.message.message_id], context)

        return

    # ========= QO‘SHISH =========
    if message == "Qo'shish":
        upd(table="users", user_id=user_id, data={"stage": "add_location"})

        msg = await update.message.reply_text("Lokatsiya yuboring")
        await log_adder("temp", [msg.message_id], context)
        return

    # ========= O‘CHIRISH =========
    if message == "O'chirish":
        missions = get(table="missions")

        

        if not missions:
            await log_adder(type="temp", msg_id=[update.message.message_id], context=context)
            await log_deleter(type=['temp'], user_id=user_id, context=context)
            return
        
        await log_deleter(["messages"], user_id, context)
        for m in missions:
            kb = InlineKeyboardMarkup([
                [{"text": "O'chirish", "callback_data": f"del_{m['msg_id']}"}],
                [{"text": "Orqaga", "callback_data": "back"}]
            ])

            loc = await context.bot.send_location(
                chat_id=user_id,
                latitude=m["latitude"],
                longitude=m["longitude"]
            )

            cap = await context.bot.send_message(
                chat_id=user_id,
                text=m["caption"],
                reply_markup=kb
            )

            await log_adder("messages", [loc.message_id, cap.message_id, update.message.message_id], context)

        return

    # ========= HAMMAGA XABAR =========
    if message == "Hammaga xabar":
        upd(table="users", user_id=user_id, data={"stage": "broadcast"})

        msg = await update.message.reply_text("Xabar yuboring")
        await log_adder("temp", [msg.message_id], context)
        return

    # ========= USER LIST =========
    if message == "Ro'yxatdan o'tganlar":
        users = get(table="users")

        text_data = ""
        for i, u in enumerate(users, start=1):
            name = u.get("fname") or u.get("name")
            phone = u.get("number") or u.get("phone")
            text_data += f"{i}-{name}: {phone}\n"

        file_name = "users.txt"
        with open(file_name, "w", encoding="utf-8") as f:
            f.write(text_data)

        await context.bot.send_document(chat_id=user_id, document=open(file_name, "rb"))
        return

    # ========= CAPTION =========
    if stage == "add_caption":
        data = context.user_data.get("new_mission")

        insert(table="missions", user_id=user_id, data={
            "latitude": data["latitude"],
            "longitude": data["longitude"],
            "caption": message,
            "msg_id": update.message.message_id
        })

        users = get(table="users")

        for u in users:
            try:
                await context.bot.send_location(
                    chat_id=u["id"],
                    latitude=data["latitude"],
                    longitude=data["longitude"],

                )
                await context.bot.send_message(
                    chat_id=u["id"],
                    text=message
                )
            except:
                pass

        upd(table="users", user_id=user_id, data={"stage": "start"})

        msg = await update.message.reply_text("Qo‘shildi ✅")
        await log_adder("messages", [msg.message_id], context)
        return

    # ========= BROADCAST =========
    if stage == "broadcast":
        users = get(table="users")

        for u in users:
            try:
                await context.bot.send_message(chat_id=u["id"], text=message)
            except:
                pass

        upd(table="users", user_id=user_id, data={"stage": "start"})

        msg = await update.message.reply_text("Yuborildi ✅")
        await log_adder("messages", [msg.message_id], context)
        return

    # ========= REGISTER =========
    if stage == "get_name":
        upd(table="users", user_id=user_id, data={"fname": message, "stage": "get_number"})

        msg = await update.message.reply_text(get_number_mes, reply_markup=ReplyKeyboardMarkup(phone_number_but, resize_keyboard=True))
        await log_adder("temp", [msg.message_id], context)
        return

    if stage == "get_number":
        upd(table="users", user_id=user_id, data={"number": message, "stage": "start"})

        msg = await update.message.reply_text(
            start_mes.format(message),
            reply_markup=ReplyKeyboardMarkup(start_but, resize_keyboard=True)
        )

        await log_deleter(["temp"], user_id, context)
        await log_adder("messages", [msg.message_id], context)
        return


# ================= LOCATION =================
async def location(update: Update, context):
    user_id = update.effective_chat.id
    user = get(table="users", user_id=user_id)

    if user.get("stage") == "add_location":
        loc = update.message.location

        context.user_data["new_mission"] = {
            "latitude": loc.latitude,
            "longitude": loc.longitude
        }

        upd(table="users", user_id=user_id, data={"stage": "add_caption"})

        msg = await update.message.reply_text("Caption kiriting")
        await log_adder("temp", [msg.message_id, update.message.message_id], context)


async def contact(update: Update, context):
    user_id = update.message.chat_id
    user = get(table="users", user_id=user_id)
    contact = update.message.contact
    stage = user.get("stage")

    if stage == "get_number":
        upd(table="users", user_id=user_id, data={"stage": "start", "phone": contact.phone_number})

        msg = await update.message.reply_text(
            text=start_mes.format(user.get("fname")),
            reply_markup=ReplyKeyboardMarkup(start_but, resize_keyboard=True)
        )

        await log_deleter(type=["temp"], user_id=user_id, context=context)
        await log_adder(type="messages", msg_id=[msg.message_id, update.message.message_id], context=context) 

# ================= CALLBACK =================
async def button_callbacks(update: Update, context):
    query = update.callback_query
    data = query.data
    user_id = update.effective_chat.id
    user = get(table="users", user_id=user_id)

    await query.answer()

    if data.startswith("del_"):
        mid = int(data.split("_")[1])
        delete(table="missions", item_id=mid)

        await query.delete_message()
            
        msg = await query.message.reply_text(
            text="O‘chirildi ✅",
            reply_markup=ReplyKeyboardMarkup(
                [["Hammaga xabar"], ["Ro'yxatdan o'tganlar"], ["Qo'shish", "O'chirish"]],
                resize_keyboard=True
            ))
        await log_deleter(type=["messages", "temp"], user_id=user_id, context=context)
        await log_adder(type="temp", msg_id=[msg.message_id], context=context)
    if data == "back":
        await query.delete_message()
        msg = await query.message.reply_text(
            text="Admin Panel",
            reply_markup=ReplyKeyboardMarkup(
                [["Hammaga xabar"], ["Ro'yxatdan o'tganlar"], ["Qo'shish", "O'chirish"]],
                resize_keyboard=True
            ))
        await log_deleter(type=["messages", "temp"], user_id=user_id, context=context)
        await log_adder(type="temp", msg_id=[msg.message_id], context=context)
        
    if data == "check":
        member = await context.bot.get_chat_member(chat_id=NEWS_CHANNEL_ID, user_id=user_id)
        if member.status not in ['member', 'administrator', 'creator']:
            await query.answer("Siz hali kanallarimizga a'zo bo'lmadingiz", show_alert=True)
        else:
            if user_id != int(ADMIN_ID):
                
                if user and user.get("number"):
                    upd(table="users", user_id=user_id, data={"stage": "start"})

                    msg = await query.message.reply_text(
                        text=start_mes.format(user.get("fname")),
                        parse_mode=ParseMode.HTML,
                        reply_markup=ReplyKeyboardMarkup(start_but, resize_keyboard=True)
                    )

                    await log_deleter(type=["temp"], user_id=user_id, context=context)
                    await log_adder(type="messages", msg_id=[msg.message_id], context=context)
                
                else:
                    insert(table="users", user_id=user_id, data={
                            "name": update.effective_chat.full_name,
                            "id": user_id,
                            "stage": "get_name"
                        })
                    
                    msg = await query.message.reply_text(
                        text=get_full_name_mes,
                        parse_mode=ParseMode.HTML,
                    )

                    await log_deleter(type=["temp", "messages"], user_id=user_id, context=context)
                    await log_adder(type="temp", msg_id=[msg.message_id, query.message.message_id], context=context)
