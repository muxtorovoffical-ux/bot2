import asyncio
import sys
import logging
import requests
import json
from datetime import datetime
import random
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters, CallbackQueryHandler

# Windows asyncio fix
if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# Logging sozlamasi
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Motivatsion gaplar
MOTIVATIONAL_QUOTES = [
    "Ishonch bilan boshlang – yarim yo'lni bosib o'tgansiz. - Roosevelt",
    "Orzu qilganingni bajarsang, boshqalar ham ergashadi. - Jobs",
    "Hech qachon to'xtama – qadam kichkina bo'lsa ham muhim. - Confucius",
    "Muvaffaqiyat sarguzashtdir, maqsad emas. - Dener",
    "Dunyo senga yo'l ochadi, agar qayerga borishingni bilsang. - T. Hill"
]

# Latifalar
JOKES = [
    "👨‍💻 Dasturchi: «Men bugni topdim!» Kompyuter: «Men esa seni topdim 😅»",
    "O'qituvchi: 'Kod nega ishlamaydi?' Talaba: 'Chunki u dam olyapti.' 🤣",
    "Bir dasturchi boshqa dasturchiga: 'Hayot bug'siz ishlamaydigan kodga o'xshaydi.'",
    "Nega dasturchilar qorong'uda ishlay oladi? Chunki ular Light mode dan qo'rqishadi!",
    "Dasturchi oilasi: Xotin, 2 farzand, 1 iPhone, 1 Android... Va 1000 ta muammo!"
]

# Faktlar
FACTS = [
    "🐝 Asal hech qachon buzilmaydi.",
    "🌍 Yerning 70% qismi suv bilan qoplangan.",
    "🧠 Odam miyasi 1 sekundda 1000 signal yubora oladi.",
    "📱 Bir kunda 500 milliondan ortiq Telegram xabarlari almashinadi.",
    "💻 Birinchi kompyuter bugi haqiqiy hasharot (kapalak) edi."
]

# O'yin holatlari
user_games = {}
user_notes = {}

# /start komandasi
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    welcome_message = f"Salom {user.first_name}! 👋\n\n"
    welcome_message += "🤖 Men yangi imkoniyatlarga ega super botman.\n"
    welcome_message += "📝 Barcha komandalarni ko'rish uchun /help bosing."
    
    # Shaxsiylashtirilgan keyboard
    keyboard = [
        ['⏰ Vaqt', '💭 Motivatsiya'],
        ['😂 Latifa', '🧐 Fakt'],
        ['🎮 Oʻyin', 'ℹ️ Yordam'],
        ['📝 Eslatma qoʻshish', '📋 Eslatmalarim']
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    await update.message.reply_text(welcome_message, reply_markup=reply_markup)
    
    # Foydalanuvchi haqida ma'lumot
    logger.info(f"Yangi foydalanuvchi: {user.full_name} (@{user.username})")

# /help komandasi
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = """
🤖 *Bot Komandalari:*

/start - Botni ishga tushirish
/help - Yordam oynasini ko'rsatish
/time - Joriy vaqt va sana
/quote - Motivatsion gap
/echo <matn> - Siz yozgan matnni qaytaradi
/joke - Random latifa 😂
/fact - Qiziqarli fakt 🧐
/math <ifoda> - Matematik hisoblash (masalan: /math 5+7*2)
/game - 1 dan 10 gacha son topish o'yini 🎮
/weather <shahar> - Shahar ob-havosi 🌤️
/quote2 - Yangi motivatsion gap (onlayn)
/cat - Tasodifiy mushuk rasmi 🐱
/dog - Tasodifiy it rasmi 🐶
/note <matn> - Eslatma qo'shish 📝
/notes - Barcha eslatmalarni ko'rsatish 📋
/currency <miqdor> <valyuta> - Valyuta ayirboshlash 💰
/advice - Maslahat olish 🧠
/news - So'nggi yangiliklar 📰

📌 *Keyboard orqali ham barcha funksiyalardan foydalanishingiz mumkin!*
    """
    await update.message.reply_text(help_text, parse_mode='Markdown')

# /time
async def time_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    now = datetime.now()
    current_time = now.strftime("%H:%M:%S")
    current_date = now.strftime("%d-%B, %Y-yil")
    weekday = now.strftime("%A")
    
    # Hafta kunini o'zbekchiga tarjima qilish
    weekdays = {
        "Monday": "Dushanba",
        "Tuesday": "Seshanba",
        "Wednesday": "Chorshanba",
        "Thursday": "Payshanba",
        "Friday": "Juma",
        "Saturday": "Shanba",
        "Sunday": "Yakshanba"
    }
    
    weekday_uz = weekdays.get(weekday, weekday)
    
    time_message = f"📅 Sana: {current_date}\n"
    time_message += f"🕒 Vaqt: {current_time}\n"
    time_message += f"📆 Hafta kuni: {weekday_uz}"
    
    await update.message.reply_text(time_message)

# /quote
async def quote_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    random_quote = random.choice(MOTIVATIONAL_QUOTES)
    await update.message.reply_text(f"💫 *Motivatsion gap:*\n\n_{random_quote}_", parse_mode='Markdown')

# /echo
async def echo_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Iltimos, /echo dan keyin matn yozing.\nMasalan: /echo Salom!")
        return
    user_text = ' '.join(context.args)
    await update.message.reply_text(f"🔁 Siz yozdingiz: *{user_text}*", parse_mode='Markdown')

# /joke
async def joke_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    joke = random.choice(JOKES)
    await update.message.reply_text(f"😂 *Latifa:*\n\n{joke}", parse_mode='Markdown')

# /fact
async def fact_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    fact = random.choice(FACTS)
    await update.message.reply_text(f"🧐 *Qiziqarli fakt:*\n\n{fact}", parse_mode='Markdown')

# /math
async def math_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Masalan: /math 2+3*5")
        return
    try:
        expression = ''.join(context.args)
        # Xavfsiz eval
        allowed_names = {}
        result = eval(expression, {"__builtins__": {}}, allowed_names)
        await update.message.reply_text(f"📐 *Hisob:* {expression} = *{result}*", parse_mode='Markdown')
    except Exception as e:
        logger.error(f"Math error: {e}")
        await update.message.reply_text("❌ Xatolik: noto'g'ri ifoda!")

# /game
async def game_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    number = random.randint(1, 10)
    user_games[user_id] = number
    
    await update.message.reply_text(
        "🎮 Men 1 dan 10 gacha son o'yladim, topishga urinib ko'ring!\n"
        "Javobingizni shunchaki yuboring (masalan: 5)",
        reply_markup=ReplyKeyboardRemove()
    )

# /weather
async def weather_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Iltimos, shahar nomini kiriting. Masalan: /weather Toshkent")
        return
        
    city = ' '.join(context.args)
    try:
        # OpenWeatherMap API dan ob-havo ma'lumotlari
        api_key = "your_api_key_here"  # API kalitini qo'shing
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric&lang=uz"
        response = requests.get(url)
        data = response.json()
        
        if data["cod"] != "404":
            main = data["main"]
            weather = data["weather"][0]
            temp = main["temp"]
            feels_like = main["feels_like"]
            humidity = main["humidity"]
            description = weather["description"].capitalize()
            
            weather_info = f"🌤️ Ob-havo ma'lumoti: {city}\n\n"
            weather_info += f"🌡️ Harorat: {temp}°C\n"
            weather_info += f"🤔 Hissiyot: {feels_like}°C\n"
            weather_info += f"💧 Namlik: {humidity}%\n"
            weather_info += f"📝 Tavsif: {description}"
            
            await update.message.reply_text(weather_info)
        else:
            await update.message.reply_text(f"❌ {city} shahri topilmadi. Iltimos, qayta urinib ko'ring.")
    except Exception as e:
        logger.error(f"Weather error: {e}")
        await update.message.reply_text("❌ Ob-havo ma'lumotlarini olishda xatolik yuz berdi.")

# /quote2 - Onlayn motivatsion gap
async def quote2_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        response = requests.get("https://api.quotable.io/random")
        if response.status_code == 200:
            data = response.json()
            quote = f"'{data['content']}' - {data['author']}"
            await update.message.reply_text(f"💫 *Yangi motivatsion gap:*\n\n_{quote}_", parse_mode='Markdown')
        else:
            await quote_command(update, context)  # Agar API ishlamasa, lokal gaplardan
    except:
        await quote_command(update, context)  # Agar internet muammosi bo'lsa

# /cat - Tasodifiy mushuk rasmi
async def cat_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        response = requests.get("https://api.thecatapi.com/v1/images/search")
        if response.status_code == 200:
            data = response.json()
            photo_url = data[0]['url']
            await update.message.reply_photo(photo_url, caption="🐱 Sizga tasodifiy mushuk!")
        else:
            await update.message.reply_text("❌ Mushuk rasmlari hozircha mavjud emas.")
    except Exception as e:
        logger.error(f"Cat error: {e}")
        await update.message.reply_text("❌ Mushuk rasmini olishda xatolik.")

# /dog - Tasodifiy it rasmi
async def dog_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        response = requests.get("https://api.thedogapi.com/v1/images/search")
        if response.status_code == 200:
            data = response.json()
            photo_url = data[0]['url']
            await update.message.reply_photo(photo_url, caption="🐶 Sizga tasodifiy it!")
        else:
            await update.message.reply_text("❌ It rasmlari hozircha mavjud emas.")
    except Exception as e:
        logger.error(f"Dog error: {e}")
        await update.message.reply_text("❌ It rasmini olishda xatolik.")

# /note - Eslatma qo'shish
async def note_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Iltimos, eslatma matnini kiriting. Masalan: /note Ertaga doktorga borish")
        return
        
    user_id = update.effective_user.id
    note_text = ' '.join(context.args)
    
    if user_id not in user_notes:
        user_notes[user_id] = []
    
    user_notes[user_id].append(note_text)
    await update.message.reply_text(f"📝 Eslatma qo'shildi: *{note_text}*", parse_mode='Markdown')

# /notes - Eslatmalarni ko'rsatish
async def notes_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    if user_id not in user_notes or not user_notes[user_id]:
        await update.message.reply_text("📋 Sizda hali eslatmalar mavjud emas.")
        return
    
    notes_text = "📋 Sizning eslatmalaringiz:\n\n"
    for i, note in enumerate(user_notes[user_id], 1):
        notes_text += f"{i}. {note}\n"
    
    await update.message.reply_text(notes_text)

# /currency - Valyuta ayirboshlash
async def currency_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 2:
        await update.message.reply_text("Iltimos, miqdor va valyuta kodini kiriting. Masalan: /currency 100 USD")
        return
    
    try:
        amount = float(context.args[0])
        currency = context.args[1].upper()
        
        # Valyuta kurslarini olish
        response = requests.get(f"https://api.exchangerate-api.com/v4/latest/{currency}")
        data = response.json()
        
        if 'rates' not in data:
            await update.message.reply_text("❌ Noto'g'ri valyuta kodi yoki xatolik yuz berdi.")
            return
        
        rates = data['rates']
        uzs_rate = rates.get('UZS', 0)
        
        if uzs_rate:
            result = amount * uzs_rate
            await update.message.reply_text(f"💰 {amount} {currency} = {result:,.2f} so'm")
        else:
            await update.message.reply_text("❌ UZS valyutasi topilmadi.")
            
    except Exception as e:
        logger.error(f"Currency error: {e}")
        await update.message.reply_text("❌ Xatolik yuz berdi. Iltimos, qayta urinib ko'ring.")

# /advice - Maslahat olish
async def advice_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        response = requests.get("https://api.adviceslip.com/advice")
        if response.status_code == 200:
            data = response.json()
            advice = data['slip']['advice']
            await update.message.reply_text(f"🧠 *Maslahat:*\n\n_{advice}_", parse_mode='Markdown')
        else:
            await update.message.reply_text("❌ Hozircha maslahat yo'q. Keyinroq urunib ko'ring.")
    except Exception as e:
        logger.error(f"Advice error: {e}")
        await update.message.reply_text("❌ Maslahat olishda xatolik yuz berdi.")

# /news - Yangiliklar
async def news_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        # News API kaliti kerak (https://newsapi.org/)
        api_key = "your_news_api_key_here"
        url = f"https://newsapi.org/v2/top-headlines?country=us&apiKey={api_key}"
        
        response = requests.get(url)
        data = response.json()
        
        if data['status'] == 'ok' and data['totalResults'] > 0:
            articles = data['articles'][:5]  # Faqat 5 ta yangilik
            news_text = "📰 So'nggi yangiliklar:\n\n"
            
            for i, article in enumerate(articles, 1):
                title = article['title']
                source = article['source']['name']
                news_text += f"{i}. {title} - {source}\n\n"
            
            await update.message.reply_text(news_text)
        else:
            await update.message.reply_text("❌ Yangiliklar hozircha mavjud emas.")
    except Exception as e:
        logger.error(f"News error: {e}")
        await update.message.reply_text("❌ Yangiliklarni olishda xatolik yuz berdi.")

# Inline keyboard handler
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if query.data == 'new_game':
        await game_command(update, context)
    elif query.data == 'help':
        await help_command(update, context)

# Foydalanuvchi xabarlarini qayta ishlash
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text
    
    # O'yin holatini tekshirish
    if user_id in user_games:
        try:
            guess = int(text)
            target = user_games[user_id]
            
            if guess == target:
                keyboard = [
                    [InlineKeyboardButton("🎮 Yangi oʻyin", callback_data='new_game')],
                    [InlineKeyboardButton("ℹ️ Yordam", callback_data='help')]
                ]
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                await update.message.reply_text(
                    f"🎉 Tabriklayman! Siz {target} sonini topdingiz!", 
                    reply_markup=reply_markup
                )
                del user_games[user_id]
            elif guess < target:
                await update.message.reply_text("📈 Men o'ylagan son bundan kattaroq. Qayta urinib ko'ring!")
            else:
                await update.message.reply_text("📉 Men o'ylagan son bundan kichikroq. Qayta urinib ko'ring!")
        except ValueError:
            await update.message.reply_text("Iltimos, faqat raqam kiriting!")
        return
    
    # Eslatma qo'shish holati
    if text == '📝 Eslatma qoʻshish':
        await update.message.reply_text("Eslatma matnini kiriting:")
        context.user_data['awaiting_note'] = True
        return
        
    if 'awaiting_note' in context.user_data and context.user_data['awaiting_note']:
        if user_id not in user_notes:
            user_notes[user_id] = []
        
        user_notes[user_id].append(text)
        context.user_data['awaiting_note'] = False
        await update.message.reply_text(f"📝 Eslatma qo'shildi: *{text}*", parse_mode='Markdown')
        return
    
    # Keyboard tugmalariga javob berish
    if text == '⏰ Vaqt':
        await time_command(update, context)
    elif text == '💭 Motivatsiya':
        await quote_command(update, context)
    elif text == '😂 Latifa':
        await joke_command(update, context)
    elif text == '🧐 Fakt':
        await fact_command(update, context)
    elif text == '🎮 Oʻyin':
        await game_command(update, context)
    elif text == 'ℹ️ Yordam':
        await help_command(update, context)
    elif text == '📋 Eslatmalarim':
        await notes_command(update, context)
    else:
        # Agar foydalanuvchi oddiy xabar yozsa
        if random.random() < 0.3:  # 30% ehtimollik bilan
            await update.message.reply_text("Agar botdan to'liq foydalanishni istasangiz, @im_muxtorov ga murojat qiling!")
        else:
            await update.message.reply_text(f"🤔 Tushunmadim: '{text}'. /help buyrug'i yordam beradi.")

# Xato handler
async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.error(f"Xato: {context.error}")
    if update and update.effective_message:
        await update.effective_message.reply_text("❌ Uzr, xatolik yuz berdi!")

# Asosiy funksiya
def main():
    BOT_TOKEN = "8361888562:AAHI7mtG_m8FV_Uj9UcOoUCtZXhwyua6Bv8"  # 👉 Bu yerga o'zing tokenni qo'y
    
    application = Application.builder().token("8361888562:AAHI7mtG_m8FV_Uj9UcOoUCtZXhwyua6Bv8").build()
    
    # Command handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("time", time_command))
    application.add_handler(CommandHandler("quote", quote_command))
    application.add_handler(CommandHandler("echo", echo_command))
    application.add_handler(CommandHandler("joke", joke_command))
    application.add_handler(CommandHandler("fact", fact_command))
    application.add_handler(CommandHandler("math", math_command))
    application.add_handler(CommandHandler("game", game_command))
    application.add_handler(CommandHandler("weather", weather_command))
    application.add_handler(CommandHandler("quote2", quote2_command))
    application.add_handler(CommandHandler("cat", cat_command))
    application.add_handler(CommandHandler("dog", dog_command))
    application.add_handler(CommandHandler("note", note_command))
    application.add_handler(CommandHandler("notes", notes_command))
    application.add_handler(CommandHandler("currency", currency_command))
    application.add_handler(CommandHandler("advice", advice_command))
    application.add_handler(CommandHandler("news", news_command))
    
    # Message handler
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Callback query handler
    application.add_handler(CallbackQueryHandler(button_handler))
    
    # Error handler
    application.add_error_handler(error_handler)
    
    print("🤖 Bot ishga tushdi...")
    application.run_polling()

if __name__ == "__main__":
    main()