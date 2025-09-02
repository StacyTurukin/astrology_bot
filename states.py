from aiogram.fsm.state import State, StatesGroup

class NumerologyStates(StatesGroup):
    GET_NAME = State()
    GET_BIRTH_DATE = State()
    GET_BIRTH_TIME = State()

class AstrologyStates(StatesGroup):
    GET_NAME = State()
    GET_BIRTH_DATE = State()
    GET_BIRTH_TIME = State()
    GET_BIRTH_CITY = State()
    GET_BIRTH_COUNTRY = State()

class ArchetypeStates(StatesGroup):
    GET_NAME = State()
    GET_BIRTH_DATE = State()
    GET_BIRTH_TIME = State()
    GET_BIRTH_CITY = State()
    GET_BIRTH_COUNTRY = State()