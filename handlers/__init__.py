from aiogram import Router
from .start import router as start_router
from .game import router as game_router

router = Router()
router.include_router(start_router)
router.include_router(game_router)