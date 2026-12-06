# 🎄 NewYear 2027 Telegram Bot

Python 3.10+ va Aiogram 3 asosida yaratilgan Yangi yil ko‘ngilochar Telegram boti.

## Imkoniyatlar

- 🎁 Sirli sovg‘a — kuniga bir marta tasodifiy sovg‘a va ball.
- 😂 Haqiqat yoki jasorat — tasodifiy savol yoki topshiriq.
- 💌 Tabrik generatori — ism va uslub asosida tabrik.
- 🧠 Viktorina — interaktiv savollar va ball.
- 🎅 Secret Santa — kod orqali guruh yaratish, qo‘shilish va maxfiy qur’a.
- 🎮 Emoji topishmoq — emojilar ma’nosini topish.
- 🏆 TOP-10 reyting.
- 👥 Referal havola — har bir yangi taklif uchun 10 ball.
- ⭐ Foydalanuvchi ballari SQLite bazasida saqlanadi.

## 1. Talablar

- Python 3.10 yoki undan yuqori
- Telegram akkaunt
- BotFather orqali yaratilgan bot tokeni
- Git va Git Bash (GitHub'ga yuklash uchun)

## 2. O‘rnatish (Windows / Git Bash)

```bash
git clone YOUR_REPOSITORY_URL
cd NewYear2027

python -m venv venv
source venv/Scripts/activate

pip install -r requirements.txt
cp .env.example .env
```

Windows CMD ishlatsangiz virtual muhitni faollashtirish:
```cmd
venv\Scripts\activate
```

## 3. Token sozlash

`.env` faylini oching va quyidagilarni kiriting:

```env
BOT_TOKEN=BotFather_bergan_token
BOT_USERNAME=BotUsername
ADMIN_IDS=
```

Tokenni hech qachon GitHub'ga joylamang. `.env` `.gitignore` ichida.

## 4. Botni ishga tushirish

```bash
python bot.py
```

Telegram'da botga `/start` yuboring.

## 5. Secret Santa buyruqlari

1. Har bir ishtirokchi botga `/start` yuborishi kerak.
2. Tashkilotchi `/santa_create` yuborib, o‘yin nomini kiritadi.
3. Bot bergan kodni do‘stlarga yuboring.
4. Do‘stlar `/santa_join KOD` orqali qo‘shiladi.
5. Kamida 3 kishi yig‘ilgach, tashkilotchi `/santa_draw KOD` yuboradi.
6. Har bir ishtirokchiga kimga sovg‘a berishi shaxsiy xabar orqali yuboriladi.

Eslatma: Telegram bot foydalanuvchiga birinchi bo‘lib shaxsiy xabar yubora olmaydi. Shuning uchun Secret Santa qatnashchilari qur’adan oldin botni ochib `/start` yuborishi shart.

## 6. GitHub'ga yuklash

GitHub'da yangi repository yarating. Keyin loyiha papkasida:

```bash
git init
git add .
git commit -m "Initial NewYear 2027 bot"
git branch -M main
git remote add origin https://github.com/USERNAME/REPOSITORY.git
git push -u origin main
```

`USERNAME` va `REPOSITORY` o‘rniga o‘zingizning GitHub ma'lumotlaringizni yozing.

## 7. Muhim

- Bot hozir polling rejimida ishlaydi. Kompyuter o‘chiq bo‘lsa bot ham to‘xtaydi.
- Doimiy ishlashi uchun keyin VPS yoki mos hostingga joylashtiring.
- SQLite kichik va o‘rta loyihalar uchun qulay. Katta yuklama uchun PostgreSQL'ga o‘tish tavsiya etiladi.
- Secret Santa natijalari maxfiy xabar bilan yuboriladi; botni avval ochmagan a'zolarga yuborib bo‘lmaydi.

## Loyiha tuzilishi

```text
NewYear2027/
├── bot.py
├── config.py
├── database.py
├── games.py
├── keyboards.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```
