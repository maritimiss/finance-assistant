import telebot
import logging

from telebot import TeleBot

from bot.api_clients import FinanceApiClient, InvalidCurrencyCode

from telebot.types import ReplyKeyboardRemove
from common.currency_rates import get_currency_data
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import psycopg2
from telebot.types import Message, ReplyKeyboardMarkup, KeyboardButton
from db_config import DB_URL
from bot.bot_config import TOKEN, FINANCE_API_URL
import requests
from db import DB


class SuperBot(TeleBot):
    def __init__(self, api_client: FinanceApiClient, *args, **kwargs):
        self.api_client = api_client
        super().__init__(*args, **kwargs)


db_client = DB(DB_URL)
api_client = FinanceApiClient(FINANCE_API_URL)
bot = SuperBot(api_client, TOKEN)
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)

POSITIVE_ANSWER_BUTTON = "Да ✅"
NEGATIVE_ANSWER_BUTTON = "Нет ❌"


@bot.message_handler(commands=["start"])
def send_message_start(message):
    bot.reply_to(message, "Вас приветствует бот для учета финансов!")
    data = bot.api_client.ping()
    bot.reply_to(message, f"{data}")
    logging.info(f"Курсы валют получены из основного источника ({data}).")


@bot.message_handler(commands=["get_rates"])
def send_message_get_rates(message):
    logging.info("Команда /get_rates получена")
    data = bot.api_client.get_rates()
    bot.reply_to(message, f"{data}")
    logging.info("Курсы актуальных валют получены из основного источника (%s)", data)


def start_bot():
    while True:
        try:
            logging.info("Бот работает!")
            bot.polling(non_stop=True)
        except Exception as e:
            logging.error(f"Произошла ошибка: {e}")
            logging.info("Бот перезапускается!")


@bot.message_handler(commands=["add_purpose"])
def ask_purpose(message):
    bot.send_message(message.chat.id, "Введите название новой статьи расходов:")
    bot.register_next_step_handler(message, process_purpose_creation)


def process_purpose_creation(message):
    new_purpose = message.text.strip().lower()
    logging.info(f"Отправка запроса для новой категории: {new_purpose}")
    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton(
            POSITIVE_ANSWER_BUTTON, callback_data=f"confirm_{new_purpose}"
        ),
        InlineKeyboardButton(NEGATIVE_ANSWER_BUTTON, callback_data="cancel"),
    )
    bot.send_message(
        message.chat.id,
        f"Будет добавлена категория {new_purpose}. Подтвердить?",
        reply_markup=markup,
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith("confirm_"))
def confirm_add_purpose(call):
    new_purpose = call.data.replace("confirm_", "")
    logging.info(f"Подтверждено добавление категории: {new_purpose}")
    try:
        currency_data = bot.api_client.add_purpose(new_purpose)
        logging.info(
            f"Ответ от сервера: {currency_data.status_code}, {currency_data.json()}"
        )
        if currency_data.status_code == 200:
            bot.send_message(
                call.message.chat.id,
                f"Категория '{new_purpose}' добавлена успешно.",
                reply_markup=telebot.types.ReplyKeyboardRemove(),
            )
        else:
            bot.send_message(call.message.chat.id, "Не удалось добавить категорию.")
            logging.error(f"Ошибка при добавлении категории: {currency_data.json()}")
    except requests.exceptions.RequestException as e:
        bot.send_message(
            call.message.chat.id, "Ошибка связи с сервером. Попробуйте позже."
        )
        logging.error(f"Ошибка запроса к API: {e}")

    bot.edit_message_reply_markup(
        call.message.chat.id, call.message.message_id, reply_markup=None
    )


@bot.callback_query_handler(func=lambda call: call.data == "cancel")
def cancel_add_purpose(call):
    bot.send_message(call.message.chat.id, "Добавление отменено.")
    bot.edit_message_reply_markup(
        call.message.chat.id, call.message.message_id, reply_markup=None
    )


def add_purpose_to_db(message, new_purpose):
    with db_client.connection:
        with db_client.connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO expense_purposes (purpose) VALUES (%s)", (new_purpose,)
            )
    bot.send_message(
        message.chat.id,
        "Добавление успешно.",
        reply_markup=telebot.types.ReplyKeyboardRemove(),
    )


@bot.message_handler(commands=["new_transactions"])
def creating_buttons_for_available_currencies(message: Message) -> None:
    """Создание кнопок доступных валют"""
    markup = ReplyKeyboardMarkup(one_time_keyboard=True, resize_keyboard=True)
    try:
        currencies = get_currency_data(db_client)
        if not currencies:
            raise ValueError("Валюта отсутствует в базе данных")
        for currency in currencies.keys():
            markup.add(currency)
        bot.send_message(message.chat.id, "Выберите валюту:", reply_markup=markup)
        bot.register_next_step_handler(message, get_currency_input, currencies)
    except Exception as e:
        logging.error(f"Ошибка при получении валют: {e}")
        bot.send_message(
            message.chat.id,
            "⚠️ Нет доступных валют в базе данных. Сначала добавьте валюту, затем повторите попытку.",
        )


def get_currency_input(message: Message, currencies: dict) -> None:
    """Записываем id_валюты в словарь для вставки в БД и запрашиваем сумму транзакции"""
    currency = message.text
    currency_id = currencies[currency]
    bot.send_message(
        message.chat.id, "Введите сумму транзакции:", reply_markup=ReplyKeyboardRemove()
    )
    bot.register_next_step_handler(message, get_amount_input, currency, currency_id)


def get_amount_input(message: Message, currency: str, currency_id: int) -> None:
    """Записываем сумму транзакции в словарь для вставки в БД, выводим из БД категории расходов"""
    try:
        amount = float(message.text)
    except ValueError:
        bot.send_message(message.chat.id, "Введите корректную сумму:")
        return bot.register_next_step_handler(
            message, get_amount_input, currency, currency_id
        )

    markup = ReplyKeyboardMarkup(one_time_keyboard=True, resize_keyboard=True)
    try:
        expense_categories = get_expense_categories()
        if not expense_categories.keys():
            raise ValueError("Категория расходов отсутствует в базе данных")
        for expense in expense_categories:
            markup.add(expense)
        bot.send_message(
            message.chat.id, "Выберите категорию расходов:", reply_markup=markup
        )
        bot.register_next_step_handler(
            message, get_category, currency, currency_id, amount, expense_categories
        )
    except Exception as e:
        logging.error(f"Ошибка при получении категорий расходов: {e}")
        bot.send_message(
            message.chat.id,
            "⚠️ Нет доступных категорий расходов в базе данных. Сначала добавьте валюту, затем повторите попытку.",
        )


def get_category(
    message: Message,
    currency: str,
    currency_id: int,
    amount: float,
    expense_categories: dict,
) -> None:
    """Записываем id_категории в словарь для вставки в БД, выводим кнопки для добавления комментария"""
    category = message.text
    category_id = expense_categories[category]
    markup = ReplyKeyboardMarkup(one_time_keyboard=True, resize_keyboard=True)
    markup.add(POSITIVE_ANSWER_BUTTON, NEGATIVE_ANSWER_BUTTON)
    bot.send_message(
        message.chat.id, "Хотите добавить комментарий?", reply_markup=markup
    )
    bot.register_next_step_handler(
        message, comment_input, currency, currency_id, amount, category, category_id
    )


def comment_input(
    message: Message,
    currency: str,
    currency_id: int,
    amount: float,
    category: str,
    category_id: int,
) -> None:
    """Если да - просим ввести комментарий, если нет - отдаем пустую строку"""
    if message.text == POSITIVE_ANSWER_BUTTON:
        bot.send_message(
            message.chat.id, "Введите комментарий:", reply_markup=ReplyKeyboardRemove()
        )
        bot.register_next_step_handler(
            message, get_comment, currency, currency_id, amount, category, category_id
        )
    else:
        comment = None
        confirm_transaction(
            message, currency, currency_id, amount, category, category_id, comment
        )


def get_comment(
    message: Message,
    currency: str,
    currency_id: int,
    amount: float,
    category: str,
    category_id: int,
) -> None:
    """Вводим комментарий, записываем его в словарь для вставки в БД"""
    comment = message.text
    confirm_transaction(
        message, currency, currency_id, amount, category, category_id, comment
    )


def confirm_transaction(
    message: Message,
    currency: str,
    currency_id: int,
    amount: float,
    category: str,
    category_id: int,
    comment: str or None,
) -> None:
    """Выводим пользователю информационное сообщение с всей его транзакцией,
    на кнопках запрашиваем подтверждение на запись в БД"""
    text = (
        "Подтвердите транзакцию:\n"
        f"Сумма: {amount} {currency}\n"
        f"Категория: {category}\n"
        f"Комментарий: {comment or 'Нет'}"
    )
    markup = ReplyKeyboardMarkup(one_time_keyboard=True, resize_keyboard=True)
    markup.add(POSITIVE_ANSWER_BUTTON, NEGATIVE_ANSWER_BUTTON)
    bot.send_message(message.chat.id, text, reply_markup=markup)
    bot.register_next_step_handler(
        message, process_confirmation, currency_id, amount, category_id, comment
    )


def process_confirmation(
    message: Message, currency_id: int, amount: float, category_id: int, comment: str
) -> None:
    """Записываем транзакцию в БД или все стираем"""
    if message.text == POSITIVE_ANSWER_BUTTON:
        with db_client.connection:
            with db_client.connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO user_transaction (currency_id, amount, notes, expense_purpose_id, user_telegram_id)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (currency_id, amount, comment, category_id, message.chat.id),
                )
        logging.info(
            f"Сохраняем транзакцию: user={message.chat.id}, currency_id={currency_id}, amount={amount}, "
            f"category_id={category_id}, comment={comment}"
        )
        bot.send_message(
            message.chat.id,
            "Транзакция сохранена ✅",
            reply_markup=ReplyKeyboardRemove(),
        )
    else:
        bot.send_message(
            message.chat.id,
            "Транзакция отменена ❌",
            reply_markup=ReplyKeyboardRemove(),
        )


def get_expense_categories() -> dict:
    """Получает id и список категорий расходов из БД."""
    with db_client.connection:
        with db_client.connection.cursor() as cursor:
            cursor.execute("SELECT id, purpose FROM expense_purposes")
            expense_data = cursor.fetchall()
            return {purpose: exp_id for exp_id, purpose in expense_data}


@bot.message_handler(commands=["list_purposes"])
def list_purposes(message) -> None:
    try:
        currency_data = bot.api_client.list_purposes()
        purposes = currency_data.get("data", [])
    except Exception as e:
        bot.send_message(message.chat.id, f"{str(e)}")
        logging.error(f"Ошибка запроса к API: {e}")
        return
    if purposes:
        bot.send_message(message.chat.id, "Печатаю список статей расходов:")
        purpose_text = "\n".join(
            f"{idx} - {purpose.capitalize()}"
            for idx, purpose in enumerate(purposes, start=1)
        )
    else:
        purpose_text = "Ничего не найдено. Добавьте новую статью расходов с помощью команды /add_purpose."
        logging.info("Список статей расходов пустой.")
    bot.send_message(message.chat.id, purpose_text)


@bot.message_handler(commands=["add_new_currency"])
def add_currency_command(message: Message):
    bot.send_message(message.chat.id, "Введите новую валюту, например: EUR")
    bot.register_next_step_handler(message, processing_currency)


def processing_currency(message: Message):
    code = message.text.strip().upper()
    try:
        api_client.validate_currency_code(code)
        save_new_currency_to_db(code)
    except InvalidCurrencyCode:
        markup = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        markup.add(KeyboardButton("✅"), (KeyboardButton("❌")))
        bot.send_message(
            message.chat.id,
            f"Валюты {code} не существует! Попробуйте снова.",
            reply_markup=markup,
        )
        bot.register_next_step_handler(message, retry_currency_input)
    except psycopg2.errors.UniqueViolation:
        bot.send_message(message.chat.id, f"Валюта {code} уже существует!")
    except ValueError as e:
        bot.send_message(message.chat.id, str(e))
        bot.register_next_step_handler(message, processing_currency)
    else:
        bot.send_message(message.chat.id, f"Валюта {code} добавлена!")


def retry_currency_input(message: Message):
    if message.text == "✅":
        bot.send_message(message.chat.id, "Введите валюту снова:")
        bot.register_next_step_handler(message, processing_currency)
    elif message.text == "❌":
        bot.send_message(
            message.chat.id,
            "Операция отменена.",
            reply_markup=telebot.types.ReplyKeyboardRemove(),
        )
    else:
        markup = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        markup.add(KeyboardButton("✅"), KeyboardButton("❌"))
        bot.send_message(
            message.chat.id,
            "Пожалуйста, нажмите ✅ чтобы повторить или ❌ чтобы отменить.",
            reply_markup=markup,
        )
        bot.register_next_step_handler(message, retry_currency_input)


def save_new_currency_to_db(code):
    code = code.strip().upper()
    currency_info = api_client.validate_currency_code(code)
    with db_client.connection as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO currency (name, code, symbol) VALUES (%s, %s, %s);",
                (currency_info["name"], code, currency_info["symbol"]),
            )


if __name__ == "__main__":
    bot.polling(none_stop=True, skip_pending=True)
    start_bot()

    db_client.connection.close()
