import telebot
import logging
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from db_config import DB_URL
from bot.bot_config import TOKEN
from db import DB

db_client = DB(DB_URL)
bot = telebot.TeleBot(TOKEN)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


@bot.message_handler(commands=['start'])
def send_message_start(message):
    bot.reply_to(message, 'Вас приветствует бот для учета финансов!')


def start_bot():
    while True:
        try:
            logging.info('Бот работает!')
            bot.polling(non_stop=True)
        except Exception as e:
            logging.error(f'Произошла ошибка: {e}')
            logging.info('Бот перезапускается!')


@bot.message_handler(commands=['add_purpose'])
def ask_purpose(message):
    bot.send_message(message.chat.id, "Введите название новой статьи расходов:")
    bot.register_next_step_handler(message, process_purpose_creation)


def process_purpose_creation(message):
    new_purpose = message.text.strip().lower()
    with db_client.connection:
        with db_client.connection.cursor() as cursor:
            cursor.execute("SELECT * FROM expense_purposes WHERE purpose = %s", (new_purpose,))
            if cursor.fetchone():
                bot.send_message(message.chat.id, "Такая категория уже существует.")
            else:
                markup = InlineKeyboardMarkup()
                markup.add(InlineKeyboardButton("✅", callback_data=f"confirm_{new_purpose}"),
                           InlineKeyboardButton("❌", callback_data="cancel"))
                bot.send_message(message.chat.id, f"Будет добавлена категория {new_purpose}. Подтвердить?",
                                 reply_markup=markup)


@bot.callback_query_handler(func=lambda call: call.data.startswith("confirm_"))
def confirm_add_purpose(call):
    new_purpose = call.data.replace("confirm_", "")
    add_purpose_to_db(call.message, new_purpose)
    bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=None)


@bot.callback_query_handler(func=lambda call: call.data == "cancel")
def cancel_add_purpose(call):
    bot.send_message(call.message.chat.id, "Добавление отменено.")
    bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=None)


def add_purpose_to_db(message, new_purpose):
    with db_client.connection:
        with db_client.connection.cursor() as cursor:
            cursor.execute("INSERT INTO expense_purposes (purpose) VALUES (%s)", (new_purpose,))
    bot.send_message(message.chat.id, "Добавление успешно.", reply_markup=telebot.types.ReplyKeyboardRemove())


@bot.message_handler(commands=['list_purposes'])
def list_purposes(message):
    with db_client.connection:
        with db_client.connection.cursor() as cursor:
            cursor.execute("SELECT purpose FROM expense_purposes")
            purposes = cursor.fetchall()
    if purposes:
        bot.send_message(message.chat.id, "Печатаю список статей расходов:")
        purpose_text = "\n".join(
            f"{idx} - {purpose[0].capitalize()}" for idx, purpose in enumerate(purposes, start=1))
    else:
        purpose_text = "Ничего не найдено. Добавьте новую статью расходов с помощью команды /add_purpose."
    bot.send_message(message.chat.id, purpose_text)


if __name__ == '__main__':
    start_bot()

    db_client.connection.close()
