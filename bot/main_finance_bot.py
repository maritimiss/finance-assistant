import telebot
import logging
import os

TOKEN = os.getenv('BOT_TOKEN')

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


if __name__ == '__main__':
    start_bot()
