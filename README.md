# IshTop — ish topish sayti

Sayt + Telegram bot + Gemini AI yordamchi. Hammasi bitta dasturda ishlaydi.

## Qanday ishlaydi
1. Foydalanuvchi botga /start yozadi → bot unga **login va parol** beradi.
2. Foydalanuvchi shu login/parol bilan saytga kiradi.
3. Kirgach vakansiyalarga ariza yuboradi.
4. Pastki o'ng burchakdagi 💬 tugma — Gemini AI karyera yordamchisi.

## 1-qadam. Kerakli narsalarni oling
- **Python 3.10+** — https://www.python.org/downloads/ (o'rnatishda "Add Python to PATH" ni belgilang)
- **Telegram bot tokeni** — Telegramda @BotFather ga /newbot yozing, nom bering. U sizga *token* va *username* beradi.
- **Gemini kaliti** — https://aistudio.google.com/apikey saytidan "Create API key".
- **O'z Telegram ID** (ixtiyoriy, vakansiya qo'shish uchun) — @userinfobot ga /start yozing.

## 2-qadam. Sozlash
1. `.env.example` faylini nusxalab, nomini `.env` ga o'zgartiring.
2. `.env` ichidagi qiymatlarni o'zingiznikiga almashtiring.

## 3-qadam. Ishga tushirish
Papka ichida terminal (CMD) oching:

```
pip install -r requirements.txt
python app.py
```

Brauzerda http://localhost:5000 oching. Botga /start yozib sinab ko'ring.

## Vakansiya qo'shish
`.env` da `ADMIN_ID` ni yozgan bo'lsangiz, botga shunday yuboring:

```
/addjob Python dasturchi | Kompaniya nomi | Toshkent | 1000-1500$ | IT,Masofaviy
```

## Internetga chiqarish (hosting)
Python qo'llab-quvvatlaydigan hostingga (masalan Render.com, Railway, PythonAnywhere yoki VPS) yuklang.
Start buyrug'i: `python app.py`. `.env` qiymatlarini hosting sozlamalariga kiriting.
Muhim: `SECRET_KEY` ni uzun tasodifiy matn qiling va saytni HTTPS orqali ishlating.

## Fayllar
- `app.py` — sayt serveri va API
- `bot.py` — Telegram bot (login/parol berish, /newpass, /addjob)
- `db.py` — SQLite baza (data.db avtomatik yaratiladi)
- `static/` — sayt dizayni (HTML, CSS, JS)

## Eslatma
Parollar bazada shifrlangan (hash) holda saqlanadi. Parol unutilsa, botga /newpass yuboring.
