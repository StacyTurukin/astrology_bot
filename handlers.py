from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardRemove
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from states import NumerologyStates, AstrologyStates, ArchetypeStates
from database import (
    save_numerology_prediction,
    save_astrology_prediction,
    save_archetype_prediction,
    create_or_update_user,
    increment_prediction_count
)
from services import get_deepseek_response
from validators import (
    validate_name, validate_date, validate_time,
    validate_city, validate_country
)
from aiogram.utils.keyboard import ReplyKeyboardBuilder

router = Router()


# ---------- Клавиатуры ----------
def main_menu_kb():
    builder = ReplyKeyboardBuilder()
    builder.button(text="🔢 Нумерология")
    builder.button(text="♈ Астрология")
    builder.button(text="🦸 Архетип личности")
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)


back_kb = ReplyKeyboardBuilder()
back_kb.button(text="🔙 Назад")
back_kb.button(text="🌟 Приступим")
back_kb.adjust(1)


# ---------- Обработчики ----------
@router.message(CommandStart())
async def start(message: Message):
    # Создаем/обновляем пользователя
    create_or_update_user(
        user_id=message.from_user.id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name
    )
    await message.answer(
        "🔮 Добро пожаловать в бота-предсказателя! Выберите раздел:",
        reply_markup=main_menu_kb()
    )


@router.message(F.text == "🔙 Назад")
async def back_to_menu(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "🔮 Вы вернулись в главное меню",
        reply_markup=main_menu_kb()
    )


# Нумерология
@router.message(F.text == "🔢 Нумерология")
async def numerology_start(message: Message, state: FSMContext):
    await message.answer(
        "✨ Вы выбрали раздел нумерологии. Здесь мы рассчитаем ваши жизненные числа.\n\n"
        "Нажмите '🌟 Приступим', чтобы начать!",
        reply_markup=back_kb.as_markup(resize_keyboard=True)
    )
    await state.set_state(NumerologyStates.GET_NAME)


@router.message(NumerologyStates.GET_NAME, F.text == "🌟 Приступим")
async def start_numerology(message: Message, state: FSMContext):
    await message.answer("📝 Введите ваше имя:", reply_markup=ReplyKeyboardRemove())


@router.message(NumerologyStates.GET_NAME)
async def get_name_numerology(message: Message, state: FSMContext):
    if await validate_name(message, state):
        await state.update_data(name=message.text)
        await state.set_state(NumerologyStates.GET_BIRTH_DATE)
        await message.answer("📅 Введите дату рождения (ДД.ММ.ГГГГ):")


@router.message(NumerologyStates.GET_BIRTH_DATE)
async def get_birth_date_numerology(message: Message, state: FSMContext):
    if await validate_date(message, state):
        await state.update_data(birth_date=message.text)
        await state.set_state(NumerologyStates.GET_BIRTH_TIME)
        await message.answer("⏰ Введите время рождения (ЧЧ:ММ):")


@router.message(NumerologyStates.GET_BIRTH_TIME)
async def get_birth_time_numerology(message: Message, state: FSMContext):
    if await validate_time(message, state):
        await state.update_data(birth_time=message.text)
        data = await state.get_data()
        await message.answer("🌀 Ваши данные приняты. Сейчас я подключусь к космическим энергиям...")

        # Генерация промта (без форматирования)
        prompt = (
            f"Представь, ты нумеролог, профессиональный. Сделай прогноз для {data['name']}, "
            f"рожденного {data['birth_date']} в {data['birth_time']}. "
            "Ответ должен быть четким, понятным, без использования markdown или других знаков форматирования (*, **, - и т.п.). "
            "Только по существу, без вопросов к пользователю. Ограничься 1500 токенами. "
            "Оформи ответ в виде простых абзацев без специальных символов."
        )

        # Отправка в DeepSeek
        response = get_deepseek_response(prompt)

        # Сохранение в БД
        save_numerology_prediction(
            user_id=message.from_user.id,
            name=data['name'],
            birth_date=data['birth_date'],
            birth_time=data['birth_time'],
            response=response
        )

        # Увеличиваем счетчик
        increment_prediction_count(message.from_user.id, 'numerology')

        # Отправка результата
        await message.answer(f"🔮 Нумерологический прогноз:\n\n{response}")
        await state.clear()
        await message.answer("🔮 Выберите раздел:", reply_markup=main_menu_kb())


# Астрология
@router.message(F.text == "♈ Астрология")
async def astrology_start(message: Message, state: FSMContext):
    await message.answer(
        "🌌 Вы выбрали астрологию. Составлю ваш натальный гороскоп!\n\n"
        "Нажмите '🌟 Приступим', чтобы начать!",
        reply_markup=back_kb.as_markup(resize_keyboard=True)
    )
    await state.set_state(AstrologyStates.GET_NAME)


@router.message(AstrologyStates.GET_NAME, F.text == "🌟 Приступим")
async def start_astrology(message: Message, state: FSMContext):
    await message.answer("📝 Введите ваше имя:", reply_markup=ReplyKeyboardRemove())


@router.message(AstrologyStates.GET_NAME)
async def get_name_astrology(message: Message, state: FSMContext):
    if await validate_name(message, state):
        await state.update_data(name=message.text)
        await state.set_state(AstrologyStates.GET_BIRTH_DATE)
        await message.answer("📅 Введите дату рождения (ДД.ММ.ГГГГ):")


@router.message(AstrologyStates.GET_BIRTH_DATE)
async def get_birth_date_astrology(message: Message, state: FSMContext):
    if await validate_date(message, state):
        await state.update_data(birth_date=message.text)
        await state.set_state(AstrologyStates.GET_BIRTH_TIME)
        await message.answer("⏰ Введите время рождения (ЧЧ:ММ):")


@router.message(AstrologyStates.GET_BIRTH_TIME)
async def get_birth_time_astrology(message: Message, state: FSMContext):
    if await validate_time(message, state):
        await state.update_data(birth_time=message.text)
        await state.set_state(AstrologyStates.GET_BIRTH_CITY)
        await message.answer("🏙️ Введите город рождения:")


@router.message(AstrologyStates.GET_BIRTH_CITY)
async def get_birth_city_astrology(message: Message, state: FSMContext):
    if await validate_city(message, state):
        await state.update_data(birth_city=message.text)
        await state.set_state(AstrologyStates.GET_BIRTH_COUNTRY)
        await message.answer("🌍 Введите страну рождения:")


@router.message(AstrologyStates.GET_BIRTH_COUNTRY)
async def get_birth_country_astrology(message: Message, state: FSMContext):
    if await validate_country(message, state):
        await state.update_data(birth_country=message.text)
        data = await state.get_data()
        await message.answer("🌀 Ваши данные приняты. Сейчас я подключусь к звездам...")

        # Генерация промта (без форматирования)
        prompt = (
            f"Представь, ты профессиональный астролог. Сделай натальный прогноз для {data['name']}, "
            f"рожденного {data['birth_date']} в {data['birth_time']} в городе {data['birth_city']}, {data['birth_country']}. "
            "Ответ должен быть четким, понятным, без использования markdown или других знаков форматирования (*, **, - и т.п.). "
            "Только по существу, без вопросов к пользователю. Ограничься 1500 токенами. "
            "Оформи ответ в виде простых абзацев без специальных символов."
        )

        # Отправка в DeepSeek
        response = get_deepseek_response(prompt)

        # Сохранение в БД
        save_astrology_prediction(
            user_id=message.from_user.id,
            name=data['name'],
            birth_date=data['birth_date'],
            birth_time=data['birth_time'],
            city=data['birth_city'],
            country=data['birth_country'],
            response=response
        )

        # Увеличиваем счетчик
        increment_prediction_count(message.from_user.id, 'astrology')

        # Отправка результата
        await message.answer(f"🌌 Астрологический прогноз:\n\n{response}")
        await state.clear()
        await message.answer("🔮 Выберите раздел:", reply_markup=main_menu_kb())


# Архетип личности
@router.message(F.text == "🦸 Архетип личности")
async def archetype_start(message: Message, state: FSMContext):
    await message.answer(
        "🦸 Вы выбрали архетип личности. Определю ваш глубинный психотип!\n\n"
        "Нажмите '🌟 Приступим', чтобы начать!",
        reply_markup=back_kb.as_markup(resize_keyboard=True)
    )
    await state.set_state(ArchetypeStates.GET_NAME)


@router.message(ArchetypeStates.GET_NAME, F.text == "🌟 Приступим")
async def start_archetype(message: Message, state: FSMContext):
    await message.answer("📝 Введите ваше имя:", reply_markup=ReplyKeyboardRemove())


@router.message(ArchetypeStates.GET_NAME)
async def get_name_archetype(message: Message, state: FSMContext):
    if await validate_name(message, state):
        await state.update_data(name=message.text)
        await state.set_state(ArchetypeStates.GET_BIRTH_DATE)
        await message.answer("📅 Введите дату рождения (ДД.ММ.ГГГГ):")


@router.message(ArchetypeStates.GET_BIRTH_DATE)
async def get_birth_date_archetype(message: Message, state: FSMContext):
    if await validate_date(message, state):
        await state.update_data(birth_date=message.text)
        await state.set_state(ArchetypeStates.GET_BIRTH_TIME)
        await message.answer("⏰ Введите время рождения (ЧЧ:ММ):")


@router.message(ArchetypeStates.GET_BIRTH_TIME)
async def get_birth_time_archetype(message: Message, state: FSMContext):
    if await validate_time(message, state):
        await state.update_data(birth_time=message.text)
        await state.set_state(ArchetypeStates.GET_BIRTH_CITY)
        await message.answer("🏙️ Введите город рождения:")


@router.message(ArchetypeStates.GET_BIRTH_CITY)
async def get_birth_city_archetype(message: Message, state: FSMContext):
    if await validate_city(message, state):
        await state.update_data(birth_city=message.text)
        await state.set_state(ArchetypeStates.GET_BIRTH_COUNTRY)
        await message.answer("🌍 Введите страну рождения:")


@router.message(ArchetypeStates.GET_BIRTH_COUNTRY)
async def get_birth_country_archetype(message: Message, state: FSMContext):
    if await validate_country(message, state):
        await state.update_data(birth_country=message.text)
        data = await state.get_data()
        await message.answer("🌀 Ваши данные приняты. Сейчас я подключусь к коллективному бессознательному...")

        # Генерация промта (без форматирования)
        prompt = (
            f"Представь, ты психолог-аналитик. Определи архетип личности для {data['name']}, "
            f"рожденного {data['birth_date']} в {data['birth_time']} в городе {data['birth_city']}, {data['birth_country']}. "
            "Приведи пример знаменитости с таким же архетипом. "
            "Ответ должен быть четким, без использования markdown или других знаков форматирования (*, **, - и т.п.). "
            "Ограничься 1500 токенами. "
            "Оформи ответ в виде простых абзацев без специальных символов."
        )

        # Отправка в DeepSeek
        response = get_deepseek_response(prompt)

        # Сохранение в БД
        save_archetype_prediction(
            user_id=message.from_user.id,
            name=data['name'],
            birth_date=data['birth_date'],
            birth_time=data['birth_time'],
            city=data['birth_city'],
            country=data['birth_country'],
            response=response
        )

        # Увеличиваем счетчик
        increment_prediction_count(message.from_user.id, 'archetype')

        # Отправка результата
        await message.answer(f"🦸 Ваш архетип личности:\n\n{response}")
        await state.clear()
        await message.answer("🔮 Выберите раздел:", reply_markup=main_menu_kb())