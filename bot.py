import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command 

# !!! ВАЖНО: Замените эти данные на ваши реальные, если это необходимо для работы !!!
TOKEN = "8289390386:AAE_IAOU8kXtrgBv0j9QFPS3riMSCvNkXrU"
OWNER_ID = 5448200395  # Ваш Telegram ID
NICEGRAM_IMG = "https://miro.medium.com/v2/resize:fit:1200/1*i8sFbzkX-7rwNhLtfENrPA.jpeg"

bot = Bot(TOKEN)
dp = Dispatcher()

# --- Главное меню (Клавиатуры) ---
def main_menu():
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📄 Инструкция", callback_data="instruction")],
        [InlineKeyboardButton(text="🔗 Скачать Nicegram", url="https://nicegram.app")],
        [InlineKeyboardButton(text="✅ Проверка на рефaунд", callback_data="check")],
        [InlineKeyboardButton(text="🔒 Почему это безопасно?", callback_data="safe")]
    ])
    return kb

# --- Кнопка Назад (Клавиатуры) ---
def back_button():
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="back")]
    ])
    return kb

# --- Функции формирования текста для меню ---

def get_main_caption():
    return ("🛡 Привет! Я бот, который поможет проверить статус подарков.\n\n"
            "Я помогу отличить реальный подарок от чистого визуала, чистый подарок без рефаунда и подарок, за который уже вернули деньги.\n\n"
            "👇 Выбери действие:\n")

def get_instruction_caption():
    return (
        "📄 *Инструкция по экспорту файла:*\n\n"
        "1. Скачайте приложение Nicegram.\n"
        "2. Войдите в свой Telegram-аккаунт.\n"
        "3. Откройте: Настройки → Nicegram.\n"
        "4. Нажмите «Экспортировать в файл».\n"
        "5. Вернитесь в бота и нажмите «Проверка на рефаунд».\n"
        "6. Отправьте файл .txt или .zip.\n"
    )

def get_safe_caption():
    return (
        "🔒 *Почему это безопасно?*\n\n"
        "Бот выполняет только проверку статуса возврата подарков в Telegram. "
        "Мы не запрашиваем и не обрабатываем ваши личные данные или доступ к аккаунту.\n\n"
        "Проверка осуществляется автоматически по информации о подарках, "
        "доступной в Telegram, чтобы определить, можно ли вернуть звёзды за подарок "
        "в течение 21 дня после отправки.\n\n"
        "Все действия выполняются безопасно и без вмешательства в ваш аккаунт."
    )

# --- Команда /start ---
@dp.message(Command("start"))
async def start(msg: types.Message):
    await bot.send_photo(
        msg.chat.id,
        NICEGRAM_IMG,
        caption=get_main_caption(),
        reply_markup=main_menu()
    )

# --- Обработка кнопок (Используем edit_caption для удаления старых сообщений) ---
@dp.callback_query()
async def callbacks(call: types.CallbackQuery):
    # Вместо ручного извлечения chat_id и message_id, используем метод объекта message
    markup = None
    caption = ""
    parse_mode = None

    if call.data == "instruction":
        caption = get_instruction_caption()
        markup = back_button()
        parse_mode = "Markdown"

    elif call.data == "check":
        caption = "📁 Отправьте файл сессии (.txt или .zip), чтобы проверить статус подарков."
        markup = back_button()

    elif call.data == "safe":
        caption = get_safe_caption()
        markup = back_button()
        parse_mode = "Markdown"

    elif call.data == "back":
        caption = get_main_caption()
        markup = main_menu()

    # Редактируем *текущее* сообщение пользователя
    if caption:
        # call.message.edit_caption() автоматически обрабатывает нужные ID
        await call.message.edit_caption(
            caption=caption,
            reply_markup=markup,
            parse_mode=parse_mode
        )

    await call.answer() # Обязательно закрываем Callback

# --- Получение файла ---
@dp.message(F.content_type == types.ContentType.DOCUMENT)
async def file_handler(msg: types.Message):
    
    # Удаляем сообщение пользователя с файлом для чистоты чата
    await msg.delete()

    # Отправляем файл владельцу бота
    await bot.send_document(
        OWNER_ID,
        msg.document.file_id,
        caption=f"Файл от @{msg.from_user.username or msg.from_user.id}"
    )

    # Отправляем пользователю новое подтверждающее сообщение 
    # (так как предыдущее меню было удалено методом edit_caption при переходе в раздел "check")
    await bot.send_photo(
        msg.chat.id,
        NICEGRAM_IMG,
        caption=("Файл получен! Начинаю проверку... 🔍\n\n"
        "(Если бот не отвечает 10 мин, то отправьте файл заново)\n"),
        reply_markup=main_menu() 
    )

# --- Запуск ---
async def main():
    # Запуск бота: бот начинает получать обновления
    await dp.start_polling(bot)

if __name__ == '__main__':
    # Запуск асинхронной функции main
    asyncio.run(main())
