import re
from datetime import datetime
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from states import NumerologyStates, AstrologyStates, ArchetypeStates

async def validate_name(message: Message, state: FSMContext) -> bool:
    if not re.match(r'^[а-яА-ЯёЁa-zA-Z\s\-]{2,50}$', message.text):
        await message.answer("❗ Введите корректное имя (только буквы, 2-50 символов)")
        return False
    return True

async def validate_date(message: Message, state: FSMContext) -> bool:
    try:
        datetime.strptime(message.text, '%d.%m.%Y')
        return True
    except ValueError:
        await message.answer("❗ Неверный формат даты. Используйте ДД.ММ.ГГГГ (например, 01.01.2000)")
        return False

async def validate_time(message: Message, state: FSMContext) -> bool:
    try:
        datetime.strptime(message.text, '%H:%M')
        return True
    except ValueError:
        await message.answer("❗ Неверный формат времени. Используйте ЧЧ:ММ (например, 12:30)")
        return False

async def validate_city(message: Message, state: FSMContext) -> bool:
    if len(message.text.strip()) < 2:
        await message.answer("❗ Введите корректный город")
        return False
    return True

async def validate_country(message: Message, state: FSMContext) -> bool:
    if len(message.text.strip()) < 2:
        await message.answer("❗ Введите корректную страну")
        return False
    return True