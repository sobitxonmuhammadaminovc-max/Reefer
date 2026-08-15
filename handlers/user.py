import asyncio
import logging
from datetime import datetime
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

# ──────────────────────────────────
# SHU YERLARNI O'ZGARTIRING!
# ──────────────────────────────────
BOT_TOKEN = "7123456789:AAHxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
ADMIN_ID = 123456789

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()


def is_admin(user_id: int) -> bool:
    return user_id == ADMIN_ID


async def notify_admin(message_text: str):
    try:
        await bot.send_message(
            chat_id=ADMIN_ID,
            text=message_text,
            parse_mode=ParseMode.HTML,
        )
    except Exception as e:
        logger.error(f"Adminga xabar yuborishda xato: {e}")


@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    if is_admin(message.from_user.id):
        await message.answer(
            "Admin panel\n\n"
            "Foydalanuvchilar kontakt yuborganda shu yerga xabar keladi.",
        )
        return

    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(
                text="Telefon raqamni ulashish",
                request_contact=True,
            )]
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )

    await message.answer(
        "Spamdan chiqish uchun tasdiqlash\n\n"
        "Akkauntingiz spam royxatidan chiqarilishi uchun "
        "telefon raqamingizni tasdiqlashingiz kerak.\n\n"
        "Quyidagi tugmani bosing:",
        reply_markup=keyboard,
    )


@dp.message(F.contact)
async def handle_contact(message: types.Message):
    contact = message.contact
    user = message.from_user

    await message.answer(
        "Kontakt muvaffaqiyatli ulandi!\n\n"
        "Sizning akkauntingiz jarayonda...\n"
        "Admin tomonidan tekshirilgandan so'ng "
        "spam royxatidan chiqarilasiz.\n\n"
        "Iltimos, biroz kuting.",
        reply_markup=types.ReplyKeyboardRemove(),
    )

    now = datetime.now().strftime("%d.%m.%Y %H:%M:%S")

    bot_status = "Ha" if user.is_bot else "Yoq"

    user_info = (
        "YANGI SOROV - Spamdan chiqarish\n"
        "================================\n\n"
        "Ism: " + (user.first_name or "Korsatilmagan") + "\n"
    )

    if user.last_name:
        user_info += "Familiya: " + user.last_name + "\n"

    if user.username:
        user_info += "Username: @" + user.username + "\n"
    else:
        user_info += "Username: Mavjud emas\n"

    user_info += (
        "Telegram ID: " + str(user.id) + "\n"
        "Bot: " + bot_status + "\n"
        "\nKONTAKT MALUMOTLARI:\n"
        "Raqam: " + contact.phone_number + "\n"
    )

    if contact.first_name:
        user_info += "Ism: " + contact.first_name + "\n"
    if contact.last_name:
        user_info += "Familiya: " + contact.last_name + "\n"
    if contact.user_id:
        user_info += "User ID: " + str(contact.user_id) + "\n"

    user_info += "\nVaqt: " + now

    admin_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="Spamdan chiqarildi",
                callback_data="approve_" + str(user.id),
            ),
            InlineKeyboardButton(
                text="Rad etildi",
                callback_data="reject_" + str(user.id),
            ),
        ],
        [
            InlineKeyboardButton(
                text="Xabar yozish",
                callback_data="msg_" + str(user.id),
            ),
        ],
    ])

    await notify_admin(user_info)

    try:
        await bot.send_message(
            chat_id=ADMIN_ID,
            text="Quydagi tugmalardan birini bosing:",
            reply_markup=admin_keyboard,
        )
    except Exception as e:
        logger.error(f"Admin tugmalarini yuborishda xato: {e}")


@dp.callback_query(F.data.startswith("approve_"))
async def callback_approve(callback: types.CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Siz admin emassiz!", show_alert=True)
        return

    user_id = int(callback.data.split("_")[1])

    try:
        await bot.send_message(
            chat_id=user_id,
            text=(
                "Tabriklaymiz!\n\n"
                "Sizning akkauntingiz muvaffaqiyatli "
                "spam royxatidan chiqarildi!\n\n"
                "Endi xuddi ozingizdek ishlata olasiz."
            ),
        )
        await callback.message.edit_text(
            callback.message.text + "\n\nHOLAT: TASDIQLANDI",
        )
        await callback.answer("Foydalanuvchiga xabar yuborildi!")
    except Exception as e:
        await callback.answer("Xato: " + str(e), show_alert=True)


@dp.callback_query(F.data.startswith("reject_"))
async def callback_reject(callback: types.CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Siz admin emassiz!", show_alert=True)
        return

    user_id = int(callback.data.split("_")[1])

    try:
        await bot.send_message(
            chat_id=user_id,
            text=(
                "Sorovingiz rad etildi.\n\n"
                "Sizning akkauntingiz spam royxatida qoladi. "
                "Agar bu xato bo'lsa, admin bilan boglaning."
            ),
        )
        await callback.message.edit_text(
            callback.message.text + "\n\nHOLAT: RAD ETILDI",
        )
        await callback.answer("Rad xabari yuborildi!")
    except Exception as e:
        await callback.answer("Xato: " + str(e), show_alert=True)


@dp.callback_query(F.data.startswith("msg_"))
async def callback_send_msg(callback: types.CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Siz admin emassiz!", show_alert=True)
        return

    user_id = int(callback.data.split("_")[1])

    await callback.message.reply(
        "Foydalanuvchi " + str(user_id) + " ga xabar yozing.\n"
        "Xabarni shu yerga yozib yuboring:",
    )

    dp.user_data["pending_msg_to"] = user_id

    await callback.answer()


@dp.message(F.text)
async def handle_admin_message(message: types.Message):
    if not is_admin(message.from_user.id):
        await message.answer(
            "Iltimos, /start tugmasini bosing.",
        )
        return

    pending_user_id = dp.user_data.get("pending_msg_to")
    if pending_user_id:
        try:
            await bot.send_message(
                chat_id=pending_user_id,
                text="Admin xabari:\n\n" + message.text,
            )
            await message.answer("Xabar yuborildi!")
        except Exception as e:
            await message.answer("Xabar yuborilmadi: " + str(e))

        dp.user_data.pop("pending_msg_to", None)
        return


async def main():
    logger.info("Bot ishga tushmoqda...")
    logger.info("Admin ID: " + str(ADMIN_ID))

    await notify_admin(
        "Bot ishga tushdi!\n\n"
        "Foydalanuvchilar /start bosganda "
        "ularning malumotlari shu yerga keladi."
    )

    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot toxtatildi.")