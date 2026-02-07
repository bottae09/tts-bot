import asyncio
import os
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import FSInputFile
import edge_tts
from aiohttp import web

# --- БАПТАУЛАР ---
# Render-де TOKEN-ді осылай қалдырамыз, бірақ GitHub-қа салғанда абай болыңыз
API_TOKEN = '8472943523:AAHekHhBNp_nx2TLY-psIk5QS7gDjftNpmg'

bot = Bot(token=API_TOKEN)
dp = Dispatcher()
logging.basicConfig(level=logging.INFO)

user_settings = {}

# Дауыстар (Сапалы нұсқалары)
VOICES = {
    'kk': 'kk-KZ-DauletNeural',
    'ru': 'ru-RU-SvetlanaNeural',
    'en': 'en-US-ChristopherNeural'
}

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    kb = [
        [types.KeyboardButton(text="🇰🇿 Қазақша"), types.KeyboardButton(text="🇷🇺 Русский")],
        [types.KeyboardButton(text="🇺🇸 English")]
    ]
    keyboard = types.ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)
    await message.answer("Сәлем! Тілді таңдаңыз:", reply_markup=keyboard)

@dp.message(F.text.in_({"🇰🇿 Қазақша", "🇷🇺 Русский", "🇺🇸 English"}))
async def set_lang(message: types.Message):
    lang_map = {"🇰🇿 Қазақша": "kk", "🇷🇺 Русский": "ru", "🇺🇸 English": "en"}
    user_settings[message.from_user.id] = lang_map[message.text]
    await message.answer(f"Тіл ауыстырылды: {message.text}")

@dp.message()
async def handle_text(message: types.Message):
    if not message.text or message.text.startswith('/'): return

    user_id = message.from_user.id
    lang = user_settings.get(user_id, 'kk')
    voice = VOICES.get(lang, VOICES['kk'])
    
    file_name = f"audio_{user_id}.mp3"
    msg_wait = await message.answer("🎙...")

    try:
        communicate = edge_tts.Communicate(message.text, voice)
        await communicate.save(file_name)
        
        audio_file = FSInputFile(file_name)
        await message.answer_audio(audio=audio_file, caption="✅")
        
    except Exception as e:
        await message.answer(f"Error: {e}")
    
    finally:
        try:
            await msg_wait.delete()
        except: pass
        if os.path.exists(file_name):
            os.remove(file_name)

# --- WEB SERVER (Бот өшпеуі үшін керек) ---
async def handle(request):
    return web.Response(text="Bot is active!")

async def start_web_server():
    app = web.Application()
    app.router.add_get('/', handle)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()

async def main():
    await asyncio.gather(start_web_server(), dp.start_polling(bot))

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass