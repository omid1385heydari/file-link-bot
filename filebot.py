import os
import logging
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
from http.server import HTTPServer, SimpleHTTPRequestHandler
import threading
import uuid

# ===== تنظیمات =====
BOT_TOKEN = "7808334944:AAF5wuXnDwP5itVr5eP_BDQQknLbKcxy4gQ"  # توکن جدیدت رو اینجا بذار
BASE_URL = "https://file-link-bot-production.up.railway.app"  # آدرس سرورت (بعد از deploy)
FILES_DIR = "downloads"
PORT = int(os.environ.get("PORT", 8080))

os.makedirs(FILES_DIR, exist_ok=True)
logging.basicConfig(level=logging.INFO)

# ===== سرور فایل =====
def start_file_server():
    os.chdir(FILES_DIR)
    server = HTTPServer(("0.0.0.0", PORT), SimpleHTTPRequestHandler)
    server.serve_forever()

# ===== هندلر بات =====
async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    file = None
    filename = None

    if msg.document:
        file = await msg.document.get_file()
        filename = msg.document.file_name or f"{uuid.uuid4()}"
    elif msg.video:
        file = await msg.video.get_file()
        filename = f"video_{uuid.uuid4()}.mp4"
    elif msg.audio:
        file = await msg.audio.get_file()
        filename = msg.audio.file_name or f"audio_{uuid.uuid4()}.mp3"
    elif msg.photo:
        file = await msg.photo[-1].get_file()
        filename = f"photo_{uuid.uuid4()}.jpg"
    else:
        await msg.reply_text("❌ فایل پشتیبانی‌شده‌ای پیدا نکردم.")
        return

    await msg.reply_text("⏳ در حال پردازش...")

    # ذخیره فایل
    save_path = os.path.join(FILES_DIR, filename)
    await file.download_to_drive(save_path)

    # ساخت لینک
    link = f"{BASE_URL}/{filename}"
    await msg.reply_text(
        f"✅ فایل آماده‌ست!\n\n"
        f"📎 **{filename}**\n\n"
        f"🔗 لینک دانلود:\n`{link}`",
        parse_mode="Markdown"
    )

# ===== اجرا =====
def main():
    # شروع سرور فایل در thread جداگانه
    t = threading.Thread(target=start_file_server, daemon=True)
    t.start()

    # شروع بات
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(MessageHandler(
        filters.Document.ALL | filters.VIDEO | filters.AUDIO | filters.PHOTO,
        handle_file
    ))

    print("🤖 بات شروع به کار کرد!")
    app.run_polling()

if __name__ == "__main__":
    main()
