import asyncio
import logging
import aiohttp

BOT_TOKEN = "8711000288:AAH29gQ3Z_AY4SsgafOQfboKXlf4ni6tu0Y"

try:
    from aiogram import Bot, Dispatcher, F
    from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
    from aiogram.filters import CommandStart
    from aiogram.fsm.storage.memory import MemoryStorage
except ImportError:
    print("pip install aiogram aiohttp — CMD da yuring!")
    input("Enter bosing...")
    exit()

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

JANRLAR = {
    "Fiction": "Badiiy adabiyot",
    "Science Fiction": "Fantastika",
    "Fantasy": "Fanteziya",
    "Mystery": "Detektiv",
    "Thriller": "Triller",
    "Horror": "Dahshat",
    "Romance": "Romantika",
    "Historical Fiction": "Tarixiy roman",
    "Biography": "Biografiya",
    "Self-help": "O'z-o'zini rivojlantirish",
    "Psychology": "Psixologiya",
    "Philosophy": "Falsafa",
    "History": "Tarix",
    "Science": "Fan",
    "Business": "Biznes",
    "Poetry": "She'riyat",
    "Comics": "Komiks",
    "Manga": "Manga",
    "Children": "Bolalar uchun",
    "Young Adult": "O'smirlar uchun",
    "Adventure": "Sarguzasht",
    "Classics": "Klassika",
}

TILLAR = {
    "uz": "🇺🇿 O'zbek",
    "ru": "🇷🇺 Rus",
    "en": "🇬🇧 Ingliz",
    "tr": "🇹🇷 Turk",
    "ar": "🇸🇦 Arab",
    "ja": "🇯🇵 Yapon",
    "fr": "🇫🇷 Fransuz",
    "de": "🇩🇪 Nemis",
}

def menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📚 Kitob qidirish")],
            [KeyboardButton(text="❓ Yordam"), KeyboardButton(text="ℹ️ Haqida")],
        ],
        resize_keyboard=True,
        input_field_placeholder="Kitob nomini yozing..."
    )

def janr_tarjima(janr):
    for eng, uzb in JANRLAR.items():
        if eng.lower() in janr.lower():
            return uzb
    return janr

async def kitob_qidir(query):
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                "https://openlibrary.org/search.json",
                params={"q": query, "limit": 1},
                timeout=aiohttp.ClientTimeout(total=10)
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    if data.get("numFound", 0) > 0:
                        return data["docs"][0]
    except Exception as e:
        logging.error(f"Xato: {e}")
    return None

def kitob_format(book):
    title    = book.get("title", "Noma'lum")
    authors  = book.get("author_name", ["Noma'lum muallif"])
    year     = str(book.get("first_publish_year", ""))
    subjects = book.get("subject", []) or book.get("subject_facet", []) or book.get("topic", [])
    subjects = subjects[:5]
    language = book.get("language", [""])[0] if book.get("language") else ""

    janrlar = []
    for s in subjects:
        t = janr_tarjima(s)
        if t not in janrlar:
            janrlar.append(t)

    til = TILLAR.get(language, language.upper() if language else "")

    qatorlar = [f"📖 <b>{title}</b>", ""]
    qatorlar.append(f"✍️ <b>Muallif:</b> {', '.join(authors[:2])}")

    if janrlar:
        qatorlar.append(f"🎭 <b>Janr:</b> {' · '.join(janrlar[:3])}")
    else:
        qatorlar.append("🎭 <b>Janr:</b> Aniqlanmadi")

    if year:
        qatorlar.append(f"📅 <b>Yil:</b> {year}")
    if til:
        qatorlar.append(f"🌍 <b>Til:</b> {til}")

    return "\n".join(qatorlar)

@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "📚 <b>Kitob Janr Botiga xush kelibsiz!</b>\n\n"
        "Kitob nomini yozing — janrini va tavsifini ko'rsataman!\n\n"
        "💡 <i>Misol: Harry Potter, 1984, O'tkan kunlar</i>",
        parse_mode="HTML",
        reply_markup=menu()
    )

@dp.message(F.text == "❓ Yordam")
async def yordam(message: Message):
    await message.answer(
        "❓ <b>Yordam</b>\n\n"
        "Istalgan kitob nomini yozing:\n\n"
        "• Harry Potter\n"
        "• 1984\n"
        "• O'tkan kunlar\n"
        "• Sherlock Holmes\n\n"
        "🌍 Har qanday tilda yozsa bo'ladi!",
        parse_mode="HTML"
    )

@dp.message(F.text == "ℹ️ Haqida")
async def haqida(message: Message):
    await message.answer(
        "ℹ️ <b>Bot haqida</b>\n\n"
        "📡 Open Library API\n"
        "🆓 Butunlay bepul\n"
        "🌍 Millionlab kitob bazasi",
        parse_mode="HTML"
    )

@dp.message(F.text)
async def kitob_handler(message: Message):
    skip = ["📚 Kitob qidirish", "❓ Yordam", "ℹ️ Haqida"]
    if message.text in skip:
        await message.answer("📝 Kitob nomini yozing:")
        return

    query = message.text.strip()
    if len(query) < 2:
        await message.answer("❗ Kitob nomini to'liq yozing.")
        return

    yuklanmoqda = await message.answer(
        f"🔍 <b>«{query}»</b> qidirilmoqda...", parse_mode="HTML"
    )
    kitob = await kitob_qidir(query)
    await yuklanmoqda.delete()

    if not kitob:
        await message.answer(
            f"❌ <b>«{query}»</b> topilmadi.\n\n💡 Inglizcha yozib ko'ring",
            parse_mode="HTML",
            reply_markup=menu()
        )
        return

    natija = kitob_format(kitob)
    await message.answer(natija, parse_mode="HTML", reply_markup=menu())

async def main():
    print("=" * 40)
    print("✅ Bot ishga tushdi!")
    print("Toxtatish: Ctrl + C")
    print("=" * 40)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
