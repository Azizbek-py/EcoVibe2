import os
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters
)
from settings import *
from user.handlers import start, contact, text, button_callbacks, location



app = Application.builder().token(TOKEN).build()



app.add_handler(CallbackQueryHandler(button_callbacks))
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.CONTACT, contact))
# app.add_handler(MessageHandler(filters.UpdateType.CHANNEL_POST, ignore_channel_posts))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text))
app.add_handler(MessageHandler(filters.LOCATION, location))

if __name__ == "__main__":
    print("Pooling ishlayapti...")
    app.run_polling(
    allowed_updates=[Update.MESSAGE, Update.CALLBACK_QUERY],
    drop_pending_updates=True,
    )