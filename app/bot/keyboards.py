"""Inline keyboards for bot actions."""

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def order_button(callback_token: str) -> InlineKeyboardMarkup:
    """Build one-button keyboard for immediate order action."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Заказать", callback_data=f"order:{callback_token}")]
        ]
    )
