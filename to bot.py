import os
import asyncio
import logging
from aiohttp import web, ClientSession

from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

TOKEN = os.getenv("BOT_TOKEN")
RENDER_EXTERNAL_URL = os.getenv("RENDER_EXTERNAL_URL")
WEBHOOK_PATH = f"/webhook/{TOKEN}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Привет! Бот запущен и работает через Webhook.")

async def telegram_webhook(request):
    try:
        data = await request.json()
        update = Update.de_json(data, application.bot)
        await application.process_update(update)
    except Exception as e:
        logger.error(f"Ошибка при обработке обновления: {e}")
    return web.Response(text="OK")

async def health_check(request):
    return web.Response(text="OK")

async def self_ping():
    await asyncio.sleep(10)
    async with ClientSession() as session:
        while True:
            try:
                async with session.get(f"{RENDER_EXTERNAL_URL}/health") as response:
                    if response.status == 200:
                        logger.info("Пинг успешен, бот активен.")
                    else:
                        logger.warning(f"Пинг вернул статус: {response.status}")
            except Exception as e:
                logger.error(f"Ошибка при пинге: {e}")
            await asyncio.sleep(600)

async def main():
    global application
    application = ApplicationBuilder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    
    await application.initialize()
    await application.bot.set_webhook(url=f"{RENDER_EXTERNAL_URL}{WEBHOOK_PATH}")

    app = web.Application()
    app.router.add_post(WEBHOOK_PATH, telegram_webhook)
    app.router.add_get("/health", health_check)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", int(os.getenv("PORT", 8080)))
    await site.start()

    logger.info("Бот запущен и слушает Webhook.")
    
    asyncio.create_task(self_ping())
    
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())
