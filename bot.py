import os
import random
import secrets
import string

import telebot
from werkzeug.security import generate_password_hash

import db

ALPHABET = "abcdefghjkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def make_password(n=8):
    return "".join(secrets.choice(ALPHABET) for _ in range(n))


def make_login():
    while True:
        login = "user" + "".join(random.choice(string.digits) for _ in range(5))
        if not db.get_user_by_login(login):
            return login


def start_bot():
    token = os.getenv("BOT_TOKEN")
    if not token:
        print("[BOT] BOT_TOKEN topilmadi, bot ishga tushmadi.")
        return
    bot = telebot.TeleBot(token, parse_mode="HTML")
    admin_id = int(os.getenv("ADMIN_ID", "0") or 0)
    site = os.getenv("SITE_URL", "")

    @bot.message_handler(commands=["start"])
    def start(m):
        user = db.get_user_by_tg(m.from_user.id)
        if user:
            bot.reply_to(
                m,
                f"Siz allaqachon ro'yxatdan o'tgansiz.\nLogin: <code>{user['login']}</code>\n\n"
                "Parolni unutgan bo'lsangiz /newpass buyrug'ini yuboring.",
            )
            return
        login = make_login()
        password = make_password()
        db.create_user(
            m.from_user.id, m.from_user.first_name or "", login, generate_password_hash(password)
        )
        bot.reply_to(
            m,
            "✅ Ro'yxatdan o'tdingiz!\n\n"
            f"Login: <code>{login}</code>\nParol: <code>{password}</code>\n\n"
            "Shu ma'lumotlar bilan saytga kiring. Parolni hech kimga bermang."
            + (f"\n{site}" if site else ""),
        )

    @bot.message_handler(commands=["newpass"])
    def newpass(m):
        user = db.get_user_by_tg(m.from_user.id)
        if not user:
            bot.reply_to(m, "Avval /start bosing.")
            return
        password = make_password()
        db.set_password(m.from_user.id, generate_password_hash(password))
        bot.reply_to(m, f"Yangi parol: <code>{password}</code>\nLogin: <code>{user['login']}</code>")

    @bot.message_handler(commands=["addjob"])
    def addjob(m):
        if m.from_user.id != admin_id:
            return
        text = m.text.replace("/addjob", "", 1).strip()
        parts = [p.strip() for p in text.split("|")]
        if len(parts) < 4:
            bot.reply_to(
                m,
                "Format:\n<code>/addjob Lavozim | Kompaniya | Shahar | Maosh | Teglar(vergul bilan)</code>",
            )
            return
        tags = parts[4] if len(parts) > 4 else ""
        db.add_job(parts[0], parts[1], parts[2], parts[3], tags)
        bot.reply_to(m, "✅ Vakansiya qo'shildi.")

    print("[BOT] Telegram bot ishga tushdi.")
    bot.infinity_polling(skip_pending=True)
