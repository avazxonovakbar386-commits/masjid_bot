

import asyncio
import logging
import aiohttp
from aiogram import Bot, Dispatcher, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import CommandStart

BOT_TOKEN = "8155114133:AAGj_L7f4dYdLp2NXQebObIWIir8vl61cCA"

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# --- Asosiy menyu ---
def main_menu():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Masjid uchun ehson", callback_data="ehson")],
        [InlineKeyboardButton(text="Namoz vaqtlari", callback_data="namoz_vaqtlari")],
        [InlineKeyboardButton(text="Biz haqimizda", callback_data="biz_haqimizda")],
    ])
    return keyboard

# --- Namoz menyusi ---
def namoz_menu():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Bomdod", callback_data="bomdod")],
        [InlineKeyboardButton(text="Peshin", callback_data="peshin")],
        [InlineKeyboardButton(text="Asr", callback_data="asr")],
        [InlineKeyboardButton(text="Shom", callback_data="shom")],
        [InlineKeyboardButton(text="Hufton", callback_data="hufton")],
    ])
    return keyboard

# --- API orqali namoz vaqtlarini olish ---
async def get_prayer_times(city="Tashkent", country="Uzbekistan"):
    url = f"https://api.aladhan.com/v1/timingsByCity?city={city}&country={country}"
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            data = await resp.json()
            times = data["data"]["timings"]
            return {
                "bomdod": times["Fajr"],
                "peshin": times["Dhuhr"],
                "asr": times["Asr"],
                "shom": times["Maghrib"],
                "hufton": times["Isha"]
            }

# --- Bot gruppaga qo‘shilganda chiqadigan xabar ---
@dp.my_chat_member()
async def bot_added(event: types.ChatMemberUpdated):
    if event.new_chat_member.user.id == (await bot.me()).id:
        await bot.send_message(
            event.chat.id,
            "Assalomu alaykum! Men tayyorman.",
            reply_markup=main_menu()
        )

# --- /start buyrug‘i ---
@dp.message(CommandStart())
async def start_cmd(message: types.Message):
    await message.answer("Assalomu alaykum!", reply_markup=main_menu())

# --- Toshkentdagi barcha masjidlar ---
mosque_list = [
    ("Хожа Ахрар Вали", 41.32378, 69.23759),
    ("Шайх Зайнуддин", 41.32512, 69.23145),
    ("Ҳазрати Имoм", 41.31755, 69.27811),
    ("Тилля Шейх", 41.31022, 69.28034),
    ("Мир Араб", 41.31945, 69.24210),
    ("Бобо Масжиди", 41.31233, 69.24567),
    ("Султон Масжиди", 41.31888, 69.25022),
    ("Қурбон Масжиди", 41.32000, 69.23888),
    ("Соҳибқирон Масжиди", 41.31666, 69.23333),
    ("Янги Масжид", 41.32111, 69.23999)
]

# --- Callback handlerlar ---
@dp.callback_query()
async def callbacks(call: types.CallbackQuery):
    data = call.data

    if data == "ehson":
        await call.message.answer("""
Ассалому алайкум ва раҳматуллоҳи ва баракатуҳ!
🕊 Жума муборак! 🕊

🕌 "ХАСАН ИБН СОБИТ" 
        ЖОМЕ МАСЖИДИ!

🌙 ЭҲСОН АМАЛЛАРНИНГ ЭНГ ГЎЗАЛИ

Азиз биродарлар нимага қодирсиз, шунга яраша эҳсон қилинг. Эҳсоннинг миқдори йўқдир.

Фақатгина қилган гўзал амалларимиз орқали Аллоҳ ризолигига эришамиз. Аллоҳ эҳсон қилувчи бандаларини севувчидир.

Масжид қурилишига ҳисса қўшмоқчи бўлганлар учун:
💳 Uzcard: 5614 6805 7517 1133
💳 Uzcard: 5614 6819 1542 9520
💳 Visa: 4790 9122 1157 2989
Сидиков Усмонжон

PAYME 👇
https://payme.uz/fallback/merchant/?id=657fe2d27aff6eaacc087ca6 

CLICK 👇
https://indoor.click.uz/pay?id=051477&t=0

Alif 👇
https://alifmobi.page.link/payByQrNasiya?code=0002010102113120000439204208NA2234966216030453610704443263049e07

PAYNET 👇
https://app.paynet.uz/?m=36036

Унутманг, эҳсоннинг мукофоти фақат эҳсондир!

Масжид жойлашган манзил:
https://maps.app.goo.gl/1aqsacwivSiLNPyA9
""")

    elif data == "namoz_vaqtlari":
        await call.message.answer("Qaysi namoz vaqti kerak?", reply_markup=namoz_menu())

    elif data in ["bomdod", "peshin", "asr", "shom", "hufton"]:
        times = await get_prayer_times()
        vaqt = times[data]
        await call.message.answer(f"{data.capitalize()} vaqti: {vaqt}")

    elif data == "biz_haqimizda":
        await call.message.answer("Biz haqimizda:\nBu bot masjid jamoasi uchun xizmat qiladi,\n bu yerda siz Namoz vaqtlari, Masjid ehson kartasi, Atrofdagi masjidlarni korsangiz boladi ")

    elif data == "atrof_masjid":
        keyboard = InlineKeyboardMarkup()
        for name, lat, lon in mosque_list:
            keyboard.add(InlineKeyboardButton(text=name, callback_data=f"mosque_{name}"))
        await call.message.answer("Тошкентдаги масжидлар:", reply_markup=keyboard)

    elif data.startswith("mosque_"):
        mosque_name = data.replace("mosque_", "")
        for name, lat, lon in mosque_list:
            if name == mosque_name:
                await call.message.answer_location(latitude=lat, longitude=lon)
                break

    await call.answer()

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
