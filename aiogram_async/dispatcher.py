"""Configure aiogram's in-memory FSM and per-user event isolation."""

from aiogram import Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage, SimpleEventIsolation
from aiogram.fsm.strategy import FSMStrategy

from aiogram_async.handlers import get_router


def create_dispatcher() -> Dispatcher:
    """Serialize each user's steps across chats while allowing other users to proceed."""
    dispatcher = Dispatcher(
        storage=MemoryStorage(),
        events_isolation=SimpleEventIsolation(),
        fsm_strategy=FSMStrategy.GLOBAL_USER,
    )
    dispatcher.include_router(get_router())
    return dispatcher
