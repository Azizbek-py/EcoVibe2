from telegram import InlineKeyboardButton, KeyboardButton

channel_but = [
    [InlineKeyboardButton("Telegram ❌", url="https://t.me/kinesisup_uz")],
    [InlineKeyboardButton("Instagram ❌", url="https://www.instagram.com/kinesisup.uz?igsh=YTA0MnV2ZnR4dHp3")],
    [InlineKeyboardButton("Tekshirish ♻️", callback_data="check")]
]

start_but = [
    ["Hashar|Tadbir"],
]

phone_number_but = [
    [KeyboardButton("Telefon raqamni yuborish📞", request_contact=True)]
]