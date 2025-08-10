import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

BOT_TOKEN = "8317407283:AAHV1EbTvH4WMgBggJt0Yu9EPMUv8w3AclM"
ADMIN_ID = 833641774  # Ваш ID для получения сообщений

bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

class ChatStates(StatesGroup):
    waiting_user_message = State()
    waiting_admin_reply = State()
    waiting_user_reply = State()

active_chats = {}

def get_user_identifier(user: types.User):
    """Возвращает username или ID пользователя"""
    return f"@{user.username}" if user.username else f"ID:{user.id}"

@dp.message(Command("start"))
async def start(message: types.Message):
    kb = [
        [types.InlineKeyboardButton(text="тгк", url="https://t.me/qu3tt"),
         types.InlineKeyboardButton(text="связь", callback_data="start_chat")]
    ]
    await message.answer("выбирай", reply_markup=types.InlineKeyboardMarkup(inline_keyboard=kb))

@dp.callback_query(lambda c: c.data == "start_chat")
async def start_chat(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.answer("пиши")
    await state.set_state(ChatStates.waiting_user_message)
    await callback.answer()

@dp.message(ChatStates.waiting_user_message)
async def send_to_admin(message: types.Message, state: FSMContext):
    try:
        active_chats[message.from_user.id] = {
            "admin_id": ADMIN_ID,
            "last_user_msg": message.message_id
        }

        user_identifier = get_user_identifier(message.from_user)
        reply_btn = types.InlineKeyboardButton(
            text="ответить",
            callback_data=f"reply_{message.from_user.id}"
        )
        markup = types.InlineKeyboardMarkup(inline_keyboard=[[reply_btn]])
        
        await bot.send_message(
            chat_id=ADMIN_ID,
            text=f"от {message.from_user.full_name} ({user_identifier}):\n\n{message.text}",
            reply_markup=markup
        )
        
        await message.answer("отправлено")
    except Exception as e:
        await message.answer(f"ошибка: {e}")
    finally:
        await state.clear()

@dp.callback_query(lambda c: c.data.startswith("reply_"))
async def prepare_reply(callback: types.CallbackQuery, state: FSMContext):
    user_id = int(callback.data.split('_')[1])
    active_chats[ADMIN_ID] = {"user_id": user_id}
    
    await callback.message.answer("введите ваш ответ:")
    await state.set_state(ChatStates.waiting_admin_reply)
    await callback.answer()

@dp.message(ChatStates.waiting_admin_reply)
async def send_admin_reply(message: types.Message, state: FSMContext):
    try:
        chat_data = active_chats.get(ADMIN_ID)
        if not chat_data:
            await message.answer("диалог не найден")
            return
            
        user_id = chat_data["user_id"]
        user = await bot.get_chat(user_id)
        user_identifier = get_user_identifier(user)
        
        reply_btn = types.InlineKeyboardButton(
            text="ответить",
            callback_data=f"reply_{ADMIN_ID}"
        )
        markup = types.InlineKeyboardMarkup(inline_keyboard=[[reply_btn]])
        
        await bot.send_message(
            chat_id=user_id,
            text=f"ответ администратора:\n\n{message.text}",
            reply_markup=markup
        )
        
        await message.answer(f"ответ отправлен")
    except Exception as e:
        await message.answer(f"ошибка: {e}")
    finally:
        await state.clear()

@dp.callback_query(lambda c: c.data.startswith(f"reply_{ADMIN_ID}"))
async def prepare_user_reply(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.answer("напишите ваш ответ:")
    await state.set_state(ChatStates.waiting_user_reply)
    await callback.answer()

@dp.message(ChatStates.waiting_user_reply)
async def send_user_reply(message: types.Message, state: FSMContext):
    try:
        user_identifier = get_user_identifier(message.from_user)
        reply_btn = types.InlineKeyboardButton(
            text="ответить",
            callback_data=f"reply_{message.from_user.id}"
        )
        markup = types.InlineKeyboardMarkup(inline_keyboard=[[reply_btn]])
        
        await bot.send_message(
            chat_id=ADMIN_ID,
            text=f"ответ от {message.from_user.full_name} ({user_identifier}):\n\n{message.text}",
            reply_markup=markup
        )
        
        await message.answer("ответ отправлен!")
    except Exception as e:
        await message.answer(f"ошибка: {e}")
    finally:
        await state.clear()

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())