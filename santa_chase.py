"""
Qorboboni yetib ol — NewYear 2027 Telegram bot uchun mini-o'yin.
Aiogram 3 bilan ishlaydi.

Integratsiya:
    from santa_chase import router as santa_chase_router
    dp.include_router(santa_chase_router)

Eslatma: ballar SQLite bazasida saqlanadi (santa_chase.db).
"""
import random
import sqlite3
from pathlib import Path

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

router = Router(name="santa_chase")
DB_PATH = Path(__file__).with_name("santa_chase.db")

# Har bir foydalanuvchining joriy o'yini xotirada turadi.
games = {}
DISTANCE_START = 6


def init_db():
    with sqlite3.connect(DB_PATH) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS santa_chase_scores (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                wins INTEGER NOT NULL DEFAULT 0,
                points INTEGER NOT NULL DEFAULT 0
            )
        """)
init_db()


def game_keyboard():
    kb = InlineKeyboardBuilder()
    kb.button(text="🏃 Quvishni davom ettirish", callback_data="santa_chase:run")
    kb.button(text="🛑 O‘yinni to‘xtatish", callback_data="santa_chase:stop")
    kb.adjust(1)
    return kb.as_markup()


def start_text():
    return (
        "🎅 <b>QORBOBONI YETIB OL!</b>\n\n"
        "Qorbobo sovg‘alar qopini olib qochib ketdi!\n"
        "Unga yetib olish uchun <b>6 qadam</b> bosishing kerak.\n\n"
        "Har bosishda tasodifiy hodisa yuz beradi:\n"
        "🎁 Sovg‘a — qo‘shimcha ball\n"
        "⚡ Tezlik — yana bir qadam oldinga\n"
        "❄️ Muz — bir qadam yo‘qotishing mumkin\n\n"
        "Tayyor bo‘lsang, boshlaymiz!"
    )


@router.message(Command("santa"))
async def santa_command(message: Message):
    games.pop(message.from_user.id, None)
    await message.answer(start_text(), reply_markup=game_keyboard())


@router.callback_query(F.data == "santa_chase:run")
async def santa_run(callback: CallbackQuery):
    uid = callback.from_user.id
    state = games.get(uid)

    if state is None:
        state = {"distance": DISTANCE_START, "gifts": 0, "steps": 0}
        games[uid] = state

    state["steps"] += 1
    event = random.choices(
        ["normal", "gift", "speed", "ice"],
        weights=[55, 25, 12, 8],
        k=1
    )[0]

    lines = []
    if event == "gift":
        state["gifts"] += 1
        lines.append("🎁 Yo‘lda sovg‘a topding! +10 bonus ball.")
    elif event == "speed":
        state["distance"] -= 1
        lines.append("⚡ Sehrli tezlik! Qorboboga bir qadam yaqinlashding.")
    elif event == "ice":
        state["distance"] += 1
        lines.append("❄️ Muzlab qolding! Qorbobo biroz uzoqlashdi.")
    else:
        lines.append("👣 Yana bir qadam oldinga!")

    state["distance"] -= 1

    if state["distance"] <= 0:
        points = 50 + state["gifts"] * 10
        with sqlite3.connect(DB_PATH) as con:
            con.execute("""
                INSERT INTO santa_chase_scores
                    (user_id, username, full_name, wins, points)
                VALUES (?, ?, ?, 1, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    username=excluded.username,
                    full_name=excluded.full_name,
                    wins=wins+1,
                    points=points+excluded.points
            """, (uid, callback.from_user.username,
                  callback.from_user.full_name, points))
        games.pop(uid, None)
        await callback.message.edit_text(
            "🎉 <b>QORBOBONI TUTDING!</b>\n\n"
            + "\n".join(lines)
            + f"\n\n🏆 Yutuq: <b>{points} ball</b>"
            + f"\n🎁 Topilgan sovg‘alar: {state['gifts']}"
            + "\n\nYana o‘ynash uchun /santa buyrug‘ini yubor!",
        )
        await callback.answer("Qorbobo ushlandi! 🎅")
        return

    await callback.message.edit_text(
        "🎅 <b>Qorboboni quvish davom etmoqda!</b>\n\n"
        + "\n".join(lines)
        + f"\n\n📍 Qolgan masofa: <b>{state['distance']} qadam</b>"
        + f"\n🎁 Sovg‘alar: <b>{state['gifts']}</b>"
        + f"\n👣 Bosilgan qadam: <b>{state['steps']}</b>",
        reply_markup=game_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "santa_chase:stop")
async def santa_stop(callback: CallbackQuery):
    games.pop(callback.from_user.id, None)
    await callback.message.edit_text(
        "🛑 O‘yin to‘xtatildi.\nYana o‘ynash uchun /santa buyrug‘ini yubor."
    )
    await callback.answer("O‘yin to‘xtatildi")


@router.message(Command("santa_top"))
async def santa_top(message: Message):
    with sqlite3.connect(DB_PATH) as con:
        rows = con.execute("""
            SELECT full_name, wins, points
            FROM santa_chase_scores
            ORDER BY points DESC, wins DESC
            LIMIT 10
        """).fetchall()

    if not rows:
        await message.answer("🏆 Hozircha reyting bo‘sh. /santa bilan o‘yinni boshlang!")
        return

    text = ["🏆 <b>QORBOBONI TUTGANLAR REYTINGI</b>\n"]
    for i, (name, wins, points) in enumerate(rows, 1):
        text.append(f"{i}. {name or 'Foydalanuvchi'} — {points} ball ({wins} g‘alaba)")
    await message.answer("\n".join(text))
