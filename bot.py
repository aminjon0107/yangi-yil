import asyncio
import random
import secrets
import string
from datetime import datetime

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery

from config import BOT_TOKEN
from database import (
    init_db, upsert_user, add_points, get_points, claim_daily_action,
    leaderboard, register_referral, create_santa_room, get_santa_room,
    join_santa_room, santa_members, close_santa_room,
)
from keyboards import MAIN_MENU, quiz_keyboard
from games import GIFTS, TRUTH, DARE, QUIZZES, EMOJIS

router = Router()
active_quizzes = {}


class GreetingState(StatesGroup):
    name = State()
    style = State()


class EmojiState(StatesGroup):
    answer = State()


class SantaState(StatesGroup):
    title = State()


def display_name(message: Message):
    return message.from_user.full_name or message.from_user.first_name or "Do‘st"


@router.message(CommandStart())
async def start(message: Message):
    user = message.from_user
    upsert_user(user.id, display_name(message), user.username)

    args = (message.text or "").split(maxsplit=1)
    if len(args) > 1 and args[1].startswith("ref_"):
        try:
            inviter_id = int(args[1][4:])
            if register_referral(user.id, inviter_id):
                try:
                    await message.bot.send_message(
                        inviter_id,
                        "🎉 Do‘stingiz taklif havolangiz orqali qo‘shildi! Sizga 10 ball berildi."
                    )
                except Exception:
                    pass
        except ValueError:
            pass

    await message.answer(
        f"🎄 Assalomu alaykum, {user.first_name}!\n\n"
        "🎅 NewYear 2027 bayram botiga xush kelibsiz!\n"
        "O‘yinlarda qatnashing, ball to‘plang va do‘stlaringizni taklif qiling.\n\n"
        "👇 Kerakli bo‘limni tanlang:",
        reply_markup=MAIN_MENU
    )


@router.message(Command("help"))
@router.message(F.text == "ℹ️ Yordam")
async def help_message(message: Message):
    await message.answer(
        "ℹ️ BOT YORDAMI\n\n"
        "🎁 Sirli sovg‘a — kuniga bir marta sovg‘a oching.\n"
        "😂 Haqiqat yoki jasorat — tasodifiy savol yoki topshiriq.\n"
        "💌 Tabrik yaratish — ismga mos tabrik tayyorlang.\n"
        "🧠 Viktorina — savollarga javob berib ball oling.\n"
        "🎅 Secret Santa — maxsus kod bilan guruhga qo‘shiling.\n"
        "🎮 Emoji topishmoq — emojilar ma’nosini toping.\n"
        "🏆 Reyting — eng faol o‘yinchilar ro‘yxati.\n"
        "👥 Do‘st taklif qilish — havolangizni ulashing.\n\n"
        "Secret Santa buyruqlari: /santa_create, /santa_join KOD, /santa_draw KOD"
    )


@router.message(F.text == "🎁 Sirli sovg‘a")
async def mystery_gift(message: Message):
    uid = message.from_user.id
    if not claim_daily_action(uid, "gift"):
        await message.answer("🎁 Bugungi sovg‘angizni allaqachon ochgansiz. Ertaga yana urinib ko‘ring!")
        return
    gift, points = random.choice(GIFTS)
    add_points(uid, points)
    await message.answer(f"🎁 Sizning sirli sovg‘angiz:\n\n{gift}\n\n⭐ Hisobingizga {points} ball qo‘shildi!")


@router.message(F.text == "😂 Haqiqat yoki jasorat")
async def truth_dare(message: Message):
    if random.choice([True, False]):
        await message.answer("😂 HAQIQAT\n\n" + random.choice(TRUTH))
    else:
        await message.answer("🔥 JASORAT\n\n" + random.choice(DARE))
    add_points(message.from_user.id, 1)
    await message.answer("⭐ Ishtirokingiz uchun 1 ball!")


@router.message(F.text == "💌 Tabrik yaratish")
async def greeting_start(message: Message, state: FSMContext):
    await state.set_state(GreetingState.name)
    await message.answer("💌 Tabrik kim uchun? Ismini yozing:")


@router.message(GreetingState.name)
async def greeting_name(message: Message, state: FSMContext):
    name = (message.text or "").strip()[:40]
    if len(name) < 2:
        await message.answer("Iltimos, kamida 2 ta belgidan iborat ism kiriting.")
        return
    await state.update_data(name=name)
    await state.set_state(GreetingState.style)
    await message.answer("Qanday tabrik bo‘lsin?\n1 — Samimiy ❤️\n2 — Kulgili 😂\n3 — Rasmiy ✨")


@router.message(GreetingState.style)
async def greeting_style(message: Message, state: FSMContext):
    styles = {
        "1": "Yangi yilingiz muborak! ❤️ Sizga sog‘lik, baxt, xotirjamlik va barcha ezgu niyatlaringiz ro‘yobini tilayman. Har kuningiz quvonchga to‘lsin!",
        "2": "Yangi yil muborak! 😂 Yangi yilda hamyoningiz semirsin, muammolaringiz ozsin, Wi-Fi doim ishlasin va kayfiyatingiz 100% bo‘lsin!",
        "3": "Kirib kelayotgan Yangi yil bilan samimiy tabriklayman! Sizga mustahkam sog‘lik, oilaviy farovonlik, ulkan muvaffaqiyat va yangi zafarlar tilayman.",
    }
    choice = (message.text or "").strip()
    if choice not in styles:
        await message.answer("1, 2 yoki 3 raqamidan birini tanlang.")
        return
    data = await state.get_data()
    await message.answer(f"{data['name']} uchun tabrik:\n\n{styles[choice]}\n\n🎄 NewYear 2027")
    add_points(message.from_user.id, 2)
    await message.answer("⭐ Tabrik yaratganingiz uchun 2 ball!")
    await state.clear()


@router.message(F.text == "🧠 Viktorina")
async def quiz_start(message: Message):
    qid = secrets.token_hex(3)
    question = random.choice(QUIZZES)
    active_quizzes[qid] = {
        "user_id": message.from_user.id,
        "correct": question["correct"],
        "created": datetime.now().timestamp(),
    }
    await message.answer(
        "🧠 YANGI YIL VIKTORINASI\n\n" + question["q"],
        reply_markup=quiz_keyboard(question["a"], qid)
    )


@router.callback_query(F.data.startswith("quiz:"))
async def quiz_answer(callback: CallbackQuery):
    try:
        _, qid, answer = callback.data.split(":")
        quiz = active_quizzes.get(qid)
        if not quiz or quiz["user_id"] != callback.from_user.id:
            await callback.answer("Bu savol siz uchun emas yoki muddati tugagan.", show_alert=True)
            return
        if datetime.now().timestamp() - quiz["created"] > 180:
            active_quizzes.pop(qid, None)
            await callback.answer("Savol muddati tugadi.", show_alert=True)
            return
        active_quizzes.pop(qid, None)
        if int(answer) == quiz["correct"]:
            add_points(callback.from_user.id, 5)
            await callback.message.edit_text("🎉 To‘g‘ri javob! Siz 5 ball yutdingiz! ⭐")
        else:
            await callback.message.edit_text("🙂 Afsus, noto‘g‘ri javob. Keyingi safar omad!")
        await callback.answer()
    except (ValueError, AttributeError):
        await callback.answer("Xatolik yuz berdi.", show_alert=True)


@router.message(F.text == "🎮 Emoji topishmoq")
async def emoji_start(message: Message, state: FSMContext):
    emoji, answer = random.choice(EMOJIS)
    await state.set_state(EmojiState.answer)
    await state.update_data(answer=answer.lower())
    await message.answer(f"🎮 Bu emojilar nimani anglatadi?\n\n{emoji}\n\nJavobingizni yozing:")


@router.message(EmojiState.answer)
async def emoji_answer(message: Message, state: FSMContext):
    data = await state.get_data()
    answer = (message.text or "").strip().lower()
    expected = data.get("answer", "")
    if answer == expected or answer.replace(" ", "") == expected.replace(" ", ""):
        add_points(message.from_user.id, 5)
        await message.answer("🎉 To‘g‘ri! Siz 5 ball oldingiz! ⭐")
    else:
        await message.answer(f"🙂 To‘g‘ri javob: {expected.title()}")
    await state.clear()


@router.message(F.text == "⭐ Mening ballarim")
async def my_points(message: Message):
    await message.answer(f"⭐ Sizning jami ballaringiz: {get_points(message.from_user.id)}")


@router.message(F.text == "🏆 Reyting")
async def show_leaderboard(message: Message):
    rows = leaderboard(10)
    if not rows:
        await message.answer("Hozircha reyting bo‘sh.")
        return
    lines = ["🏆 TOP 10 YANGI YIL O‘YINCHILARI\n"]
    medals = ["🥇", "🥈", "🥉"]
    for index, row in enumerate(rows, start=1):
        medal = medals[index - 1] if index <= 3 else f"{index}."
        lines.append(f"{medal} {row['full_name']} — ⭐ {row['points']}")
    await message.answer("\n".join(lines))


@router.message(F.text == "👥 Do‘st taklif qilish")
async def invite_friend(message: Message, bot: Bot):
    me = await bot.get_me()
    link = f"https://t.me/{me.username}?start=ref_{message.from_user.id}"
    await message.answer(
        "👥 DO‘STINGIZNI TAKLIF QILING!\n\n"
        "Quyidagi havolani do‘stlaringizga yuboring. Har bir yangi taklif uchun 10 ball olasiz!\n\n"
        f"{link}"
    )


def make_santa_code():
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=6))


@router.message(Command("santa_create"))
async def santa_create(message: Message, state: FSMContext):
    await state.set_state(SantaState.title)
    await message.answer("🎅 Secret Santa guruhi uchun nom kiriting:")


@router.message(SantaState.title)
async def santa_title(message: Message, state: FSMContext):
    title = (message.text or "").strip()[:50]
    if len(title) < 2:
        await message.answer("Guruh nomi kamida 2 ta belgidan iborat bo‘lsin.")
        return
    code = make_santa_code()
    create_santa_room(code, message.from_user.id, title)
    join_santa_room(code, message.from_user.id, display_name(message))
    await state.clear()
    await message.answer(
        f"🎅 Secret Santa yaratildi!\n\n📌 Nomi: {title}\n🔑 Qo‘shilish kodi: {code}\n\n"
        f"Do‘stlaringiz botga kirib /santa_join {code} buyrug‘ini yuborsin. "
        f"Kamida 3 kishi yig‘ilgach, /santa_draw {code} bilan qur’a tashlang."
    )


@router.message(Command("santa_join"))
async def santa_join(message: Message):
    args = (message.text or "").split()
    if len(args) != 2:
        await message.answer("Foydalanish: /santa_join KOD")
        return
    code = args[1].upper()
    room = get_santa_room(code)
    if not room:
        await message.answer("Bunday kod topilmadi.")
        return
    if join_santa_room(code, message.from_user.id, display_name(message)):
        await message.answer(f"🎁 Siz «{room['title']}» Secret Santa o‘yiniga qo‘shildingiz!")
    else:
        await message.answer("Siz allaqachon qo‘shilgansiz yoki bu o‘yin yopilgan.")


@router.message(Command("santa_draw"))
async def santa_draw(message: Message, bot: Bot):
    args = (message.text or "").split()
    if len(args) != 2:
        await message.answer("Foydalanish: /santa_draw KOD")
        return
    code = args[1].upper()
    room = get_santa_room(code)
    if not room:
        await message.answer("Bunday Secret Santa topilmadi.")
        return
    if room["owner_id"] != message.from_user.id:
        await message.answer("Qur’ani faqat o‘yinni yaratgan odam tashlay oladi.")
        return
    if room["status"] != "open":
        await message.answer("Bu o‘yin uchun qur’a allaqachon tashlangan.")
        return
    members = santa_members(code)
    if len(members) < 3:
        await message.answer("Qur’a tashlash uchun kamida 3 ishtirokchi kerak.")
        return

    recipients = [member["user_id"] for member in members]
    for _ in range(200):
        random.shuffle(recipients)
        if all(member["user_id"] != recipients[i] for i, member in enumerate(members)):
            break
    else:
        await message.answer("Qur’a tashlashda xatolik. Qayta urinib ko‘ring.")
        return

    close_santa_room(code)
    sent = 0
    member_by_id = {member["user_id"]: member for member in members}
    for member, recipient_id in zip(members, recipients):
        recipient = member_by_id[recipient_id]
        try:
            await bot.send_message(
                member["user_id"],
                f"🎅 Secret Santa natijasi!\n\nSiz «{room['title']}» o‘yinida "
                f"{recipient['full_name']} uchun sovg‘a tayyorlaysiz! Sir saqlang 🤫"
            )
            sent += 1
        except Exception:
            pass
    await message.answer(
        f"🎉 Qur’a yakunlandi! {sent}/{len(members)} ishtirokchiga natija shaxsiy xabarda yuborildi.\n"
        "Eslatma: barcha ishtirokchilar botga oldindan /start yuborgan bo‘lishi kerak."
    )


@router.message()
async def fallback(message: Message):
    await message.answer("Menyudagi tugmalardan foydalaning yoki /help buyrug‘ini yuboring.")


async def main():
    init_db()
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)
    print("🎄 NewYear 2027 ishga tushdi!")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
