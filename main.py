
import os
import re
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton

API_ID = int(os.getenv("API_ID", "0"))
API_HASH = os.getenv("API_HASH", "")
BOT_TOKEN = os.getenv("BOT_TOKEN", "")

app = Client(
    "classplus_player_bot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)

@app.on_message(filters.command("start"))
async def start(client, message):
    await message.reply_text(
        "Welcome! 🎬\n\n"
        "Use /play to upload your TXT file."
    )

@app.on_message(filters.command("play"))
async def play(client, message):
    await message.reply_text(
        "📄 Please send your TXT file containing authorized video links."
    )

@app.on_message(filters.document & filters.private)
async def process_txt(client, message):
    if not message.document.file_name.lower().endswith(".txt"):
        return await message.reply_text("Please send a .txt file.")

    path = await message.download()

    try:
        with open(path, "r", encoding="utf-8") as file:
            content = file.read()

        matches = re.findall(r"https?://[^\s<>\"']+", content)
        videos = []

        for line in content.splitlines():
            urls = re.findall(r"https?://[^\s<>\"']+", line)
            for url in urls:
                url = url.rstrip("),]}>")
                if "master.m3u8" in url:
                    title = line[:line.find(url)].strip()
                    title = title.rstrip(":| -")
                    videos.append((title or "Video", url))

        if not videos:
            return await message.reply_text(
                "❌ No M3U8 links found in this TXT file."
            )

        await message.reply_text(
            f"✅ Found {len(videos)} video links."
        )

        for index, (title, url) in enumerate(videos, 1):
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton("▶️ PLAY VIDEO", url=url)]
            ])

            await message.reply_text(
                f"🎬 {index}. {title[:150]}",
                reply_markup=keyboard,
                disable_web_page_preview=True
            )

    except Exception as e:
        await message.reply_text(f"Error: {e}")

    finally:
        if os.path.exists(path):
            os.remove(path)

app.run()
