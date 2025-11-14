# bot.py

import os
import logging
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
from openai import OpenAI

# Импортируем наши модули
from character_prompt import get_character_prompt
from memory_handler import memory_handler

# Загружаем переменные из .env файла
load_dotenv()

# Настраиваем логирование
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Получаем токены из переменных окружения
TELEGRAM_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
DEEPSEEK_API_KEY = os.getenv('DEEPSEEK_API_KEY')
DEEPSEEK_API_BASE = os.getenv('DEEPSEEK_API_BASE', 'https://api.deepseek.com/v1')

# Инициализируем клиент DeepSeek
client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url=DEEPSEEK_API_BASE,
)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_message = update.message.text

    logging.info(f"Received message from {user_id}: {user_message}")

    # 1. Получаем контекст из памяти
    conversation_context = memory_handler.get_recent_context(user_id)

    # 2. Формируем полный промпт для DeepSeek
    full_prompt = get_character_prompt()

    if conversation_context:
        full_prompt += f"\n\nПредыдущий разговор:\n{conversation_context}\n\nНовое сообщение: {user_message}"
    else:
        full_prompt += f"\n\nНовое сообщение: {user_message}"

    try:
        # 3. Отправляем запрос в DeepSeek
        response = client.chat.completions.create(
            model="deepseek-chat", # Уточните актуальную модель в документации DeepSeek
            messages=[
                {"role": "system", "content": full_prompt},
                {"role": "user", "content": user_message}
            ],
            max_tokens=500,
            temperature=0.8, # Немного креативности для живости диалога
            stream=False
        )

        # 4. Получаем ответ от AI
        bot_reply = response.choices[0].message.content

    except Exception as e:
        logger.error(f"Error with DeepSeek API: {e}")
        bot_reply = "Черт, у меня в голове опять каша... Дай минутку прийти в себя."

    # 5. Сохраняем диалог в память
    memory_handler.add_memory(user_id, user_message, bot_reply)

    # 6. Отправляем ответ пользователю
    await update.message.reply_text(bot_reply)

def main():
    # Создаем Application и передаем ему токен бота
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    # Обрабатываем все текстовые сообщения, кроме команд
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Запускаем бота
    print("Бот Йен Галлагер запущен...")
    application.run_polling()

if __name__ == '__main__':
    main()
