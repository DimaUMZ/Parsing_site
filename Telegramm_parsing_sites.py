#!/usr/bin/env python3
import os
import logging
import aiohttp
import asyncio
import json
from datetime import datetime
from telegram import Bot, ReplyKeyboardMarkup, Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

class AsyncParsing:
    """Парсим три сайта, китайские сайты с биржевыми ценами на сельхоз продукцию, 
    выводим текущую цену по запросу в телеграмм бота"""
    def __init__(self):
        self.session = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session and not self.session.closed:
            await self.session.close()
    
    @staticmethod
    def logi() -> None:
        os.makedirs("Logs", exist_ok=True)
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s, %(message)s",  
            handlers=[
                logging.FileHandler("Logs/logs.log")
            ]
        )

    async def raps_oil(self):
        api_url = "https://api.jijinhao.com/quoteCenter/realTime.htm"
        await asyncio.sleep(1)
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 YaBrowser/25.4.0.0 Safari/537.36',
                'Accept': '*/*',
                'Accept-Language': 'ru,en;q=0.9',
                'Referer': 'https://m.cngold.org//',
            }
            
            params = {"codes": "JO_166042"}
            
            async with self.session.get(api_url, params=params, headers=headers) as response:
                if response.status == 200:
                    text = await response.text()
                    json_str = text.replace("var quote_json = ", "").strip()
                    data = json.loads(json_str)
                    now = datetime.now()
                    return f'{now.strftime("%d.%m.%Y %H:%M:%S")}\nНазвание: Рапсовое масло\nЦена: {data["JO_166042"]["q5"]}\n'
                return f"Ошибка HTTP {response.status} при получении рапсового масла"
        except Exception as e:
            return f"Ошибка при получении рапсового масла: {str(e)}"
    
    async def soevoe_oil(self):
        api_url = "https://api.jijinhao.com/sQuoteCenter/realTime.htm"
        await asyncio.sleep(1)
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 YaBrowser/25.4.0.0 Safari/537.36',
                'Accept': '*/*',
                'Accept-Language': 'ru,en;q=0.9',
                'Referer': 'https://m.cngold.org//',
            }
            
            params = {"codes": "JO_165951"}
            
            async with self.session.get(api_url, params=params, headers=headers) as response:
                if response.status == 200:
                    text = await response.text()
                    json_str = text.replace("var hq_str_JO_165951 = ", "").strip().split(',')
                    now = datetime.now()
                    return f'{now.strftime("%d.%m.%Y %H:%M:%S")}\nНазвание: Соевое масло\nЦена: {json_str[3]}\n'
                return f"Ошибка HTTP {response.status} при получении соевого масла"
        except Exception as e:
            return f"Ошибка при получении соевого масла: {str(e)}"
    
    async def raps_shrot(self):
        api_url = "https://api.jijinhao.com/sQuoteCenter/realTime.htm"
        await asyncio.sleep(1)
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 YaBrowser/25.4.0.0 Safari/537.36',
                'Accept': '*/*',
                'Accept-Language': 'ru,en;q=0.9',
                'Referer': 'https://m.cngold.org//',
            }
            
            params = {"codes": "JO_166106"}
            
            async with self.session.get(api_url, params=params, headers=headers) as response: 
                if response.status == 200:
                    text = await response.text()
                    json_str = text.replace("var hq_str_JO_166106 = ", "").strip().split(',')
                    now = datetime.now()
                    return f'{now.strftime("%d.%m.%Y %H:%M:%S")}\nНазвание: Рапсовый шрот\nЦена: {json_str[3]}\n'
                return f"Ошибка HTTP {response.status} при получении рапсового шрота"
        except Exception as e:
            return f"Ошибка при получении рапсового шрота: {str(e)}"

class PriceBot:
    def __init__(self, token):
        self.token = token
        self.application = Application.builder().token(token).build()
        
        # Регистрация обработчиков
        self.application.add_handler(CommandHandler("start", self.start))
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        keyboard = [['Получить цены']]
        reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        await update.message.reply_text( 
            "Нажмите кнопку ниже для получения актуальных цен:",
            reply_markup=reply_markup
        )
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if update.message.text == 'Получить цены': 
            await self.send_prices(update)
    
    async def send_prices(self, update: Update):
        async with AsyncParsing() as parser:
            raps_oil, soevoe_oil, raps_shrot = await asyncio.gather(
                parser.raps_oil(),
                parser.soevoe_oil(),
                parser.raps_shrot()
            )
            
            message = (
                "Актуальные цены:\n\n"
                f"{raps_oil}\n"
                f"{soevoe_oil}\n"
                f"{raps_shrot}"
            )
            
            await update.message.reply_text(message) 
    
    def run(self):
        self.application.run_polling()

def main():
    TELEGRAM_TOKEN = "сюда токен вставлять"
    
    bot = PriceBot(TELEGRAM_TOKEN)
    bot.run()

if __name__ == '__main__':
    main()