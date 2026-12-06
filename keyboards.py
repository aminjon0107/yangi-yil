from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

MAIN_MENU = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🎁 Sirli sovg‘a"), KeyboardButton(text="😂 Haqiqat yoki jasorat")],
        [KeyboardButton(text="💌 Tabrik yaratish"), KeyboardButton(text="🧠 Viktorina")],
        [KeyboardButton(text="🎅 Secret Santa"), KeyboardButton(text="🎮 Emoji topishmoq")],
        [KeyboardButton(text="🏆 Reyting"), KeyboardButton(text="👥 Do‘st taklif qilish")],
        [KeyboardButton(text="⭐ Mening ballarim"), KeyboardButton(text="ℹ️ Yordam")],
    ],
    resize_keyboard=True,
    input_field_placeholder="Bayram menyusidan tanlang..."
)


def quiz_keyboard(options: list[str], quiz_id: str):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=option, callback_data=f"quiz:{quiz_id}:{i}")]
        for i, option in enumerate(options)
    ])
