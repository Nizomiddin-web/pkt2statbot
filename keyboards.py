from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from models import Channel


def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    """Main menu keyboard"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📊 Statistika", callback_data="stats_menu"),
        InlineKeyboardButton(text="📢 Kanallar", callback_data="channels_menu"),
    )
    builder.row(
        InlineKeyboardButton(text="➕ Kanal qo'shish", callback_data="add_channel"),
        InlineKeyboardButton(text="ℹ️ Yordam", callback_data="help"),
    )
    return builder.as_markup()


def get_channels_keyboard(channels: list[Channel]) -> InlineKeyboardMarkup:
    """Channels list keyboard"""
    builder = InlineKeyboardBuilder()
    
    for channel in channels:
        title = channel.channel_title[:25] + "..." if len(channel.channel_title) > 25 else channel.channel_title
        builder.row(
            InlineKeyboardButton(
                text=f"📢 {title}",
                callback_data=f"channel:{channel.channel_id}"
            )
        )
    
    builder.row(
        InlineKeyboardButton(text="➕ Kanal qo'shish", callback_data="add_channel")
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Orqaga", callback_data="main_menu")
    )
    return builder.as_markup()


def get_channel_actions_keyboard(channel_id: int) -> InlineKeyboardMarkup:
    """Channel actions keyboard"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📊 Statistika", callback_data=f"channel_stats:{channel_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🗑 O'chirish", callback_data=f"delete_channel:{channel_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Orqaga", callback_data="channels_menu")
    )
    return builder.as_markup()


def get_stats_period_keyboard(channel_id: int) -> InlineKeyboardMarkup:
    """Statistics period selection keyboard"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📅 Kunlik", callback_data=f"stats:daily:{channel_id}"),
        InlineKeyboardButton(text="📆 Haftalik", callback_data=f"stats:weekly:{channel_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🗓 Oylik", callback_data=f"stats:monthly:{channel_id}"),
        InlineKeyboardButton(text="📊 Yillik", callback_data=f"stats:yearly:{channel_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🌐 Barcha vaqt", callback_data=f"stats:all:{channel_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Orqaga", callback_data=f"channel:{channel_id}")
    )
    return builder.as_markup()


def get_stats_menu_keyboard(channels: list[Channel]) -> InlineKeyboardMarkup:
    """Stats menu keyboard with channel selection"""
    builder = InlineKeyboardBuilder()
    
    for channel in channels:
        title = channel.channel_title[:25] + "..." if len(channel.channel_title) > 25 else channel.channel_title
        builder.row(
            InlineKeyboardButton(
                text=f"📊 {title}",
                callback_data=f"channel_stats:{channel.channel_id}"
            )
        )
    
    builder.row(
        InlineKeyboardButton(text="🔙 Orqaga", callback_data="main_menu")
    )
    return builder.as_markup()


def get_confirm_delete_keyboard(channel_id: int) -> InlineKeyboardMarkup:
    """Confirm channel deletion keyboard"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Ha, o'chirish", callback_data=f"confirm_delete:{channel_id}"),
        InlineKeyboardButton(text="❌ Bekor qilish", callback_data=f"channel:{channel_id}"),
    )
    return builder.as_markup()


def get_back_keyboard(callback_data: str = "main_menu") -> InlineKeyboardMarkup:
    """Simple back button keyboard"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🔙 Orqaga", callback_data=callback_data)
    )
    return builder.as_markup()


def get_cancel_keyboard() -> InlineKeyboardMarkup:
    """Cancel action keyboard"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel")
    )
    return builder.as_markup()
