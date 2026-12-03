from aiogram.fsm.state import State, StatesGroup


class Client(StatesGroup):
    model = State()  # ждём марку/модель текстом
    phone = State()  # ждём контакт


class Master(StatesGroup):
    upload = State()  # мастер присылает фото/видео этапа
