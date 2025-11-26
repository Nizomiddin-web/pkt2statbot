from datetime import datetime

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from config import ADMIN_IDS
from database import async_session
from keyboards import (
    get_back_keyboard,
    get_cancel_keyboard,
    get_channel_actions_keyboard,
    get_channels_keyboard,
    get_confirm_delete_keyboard,
    get_main_menu_keyboard,
    get_stats_menu_keyboard,
    get_stats_period_keyboard,
)
from repositories import ChannelRepository, PostRepository, UserRepository

router = Router()


class AddChannelStates(StatesGroup):
    waiting_for_channel = State()


# ==================== Helper Functions ====================

async def format_stats(stats: dict, channel_title: str) -> str:
    """Format statistics for display"""
    period_names = {
        "daily": "Kunlik",
        "weekly": "Haftalik",
        "monthly": "Oylik",
        "yearly": "Yillik",
    }
    
    period_name = period_names.get(stats.get("period", ""), "Barcha vaqt")
    
    text = f"📊 <b>{channel_title}</b>\n"
    text += f"📅 <b>{period_name} statistika</b>\n\n"
    
    if "start_date" in stats:
        text += f"🕐 Davr: {stats['start_date'].strftime('%d.%m.%Y')} - {stats['end_date'].strftime('%d.%m.%Y')}\n\n"
    elif "first_post_date" in stats and stats["first_post_date"]:
        text += f"🕐 Birinchi post: {stats['first_post_date'].strftime('%d.%m.%Y')}\n"
        if stats["last_post_date"]:
            text += f"🕐 Oxirgi post: {stats['last_post_date'].strftime('%d.%m.%Y')}\n\n"
    
    text += f"📝 Jami postlar: <b>{stats['total_posts']}</b>\n"
    text += f"💬 Muhokamali postlar: <b>{stats['posts_with_discussion']}</b>\n"
    text += f"🔇 Muhokamasi postlar: <b>{stats['posts_without_discussion']}</b>\n\n"
    text += f"📨 Jami muhokama xabarlari: <b>{stats['total_discussion_messages']}</b>\n"
    text += f"📈 O'rtacha muhokama/post: <b>{stats['avg_discussion_per_post']}</b>"
    
    return text


# ==================== Command Handlers ====================

@router.message(CommandStart())
async def cmd_start(message: Message):
    """Handle /start command"""
    async with async_session() as session:
        user_repo = UserRepository(session)
        is_admin = message.from_user.id in ADMIN_IDS
        await user_repo.get_or_create_user(
            user_id=message.from_user.id,
            username=message.from_user.username,
            full_name=message.from_user.full_name,
            is_admin=is_admin,
        )

    text = (
        f"👋 Salom, <b>{message.from_user.full_name}</b>!\n\n"
        "Men Telegram kanallaringiz statistikasini kuzatuvchi botman.\n\n"
        "🔹 Kanallarni qo'shing\n"
        "🔹 Postlar sonini kuzating\n"
        "🔹 Muhokamalar statistikasini ko'ring\n\n"
        "Boshlash uchun quyidagi tugmalardan birini tanlang:"
    )
    await message.answer(text, reply_markup=get_main_menu_keyboard())


@router.message(Command("help"))
async def cmd_help(message: Message):
    """Handle /help command"""
    text = (
        "📖 <b>Bot haqida qo'llanma</b>\n\n"
        "<b>Asosiy buyruqlar:</b>\n"
        "/start - Botni ishga tushirish\n"
        "/help - Yordam\n"
        "/stats - Statistika\n"
        "/channels - Kanallar ro'yxati\n"
        "/add - Kanal qo'shish\n\n"
        "<b>Kanal qo'shish:</b>\n"
        "1. Botni kanalingizga admin qiling\n"
        "2. /add buyrug'ini yuboring\n"
        "3. Kanaldan biror xabarni forward qiling\n\n"
        "<b>Statistika:</b>\n"
        "Bot quyidagi ma'lumotlarni kuzatadi:\n"
        "• Kunlik/haftalik/oylik/yillik postlar soni\n"
        "• Muhokamali va muhokamasi postlar\n"
        "• Jami muhokama xabarlari soni"
    )
    await message.answer(text, reply_markup=get_back_keyboard())


@router.message(Command("stats"))
async def cmd_stats(message: Message):
    """Handle /stats command"""
    async with async_session() as session:
        channel_repo = ChannelRepository(session)
        channels = await channel_repo.get_user_channels(message.from_user.id)

    if not channels:
        await message.answer(
            "📭 Sizda hali kanallar yo'q.\n\nKanal qo'shish uchun /add buyrug'ini yuboring.",
            reply_markup=get_back_keyboard()
        )
        return

    await message.answer(
        "📊 <b>Statistika ko'rish</b>\n\nKanalni tanlang:",
        reply_markup=get_stats_menu_keyboard(channels)
    )


@router.message(Command("channels"))
async def cmd_channels(message: Message):
    """Handle /channels command"""
    async with async_session() as session:
        channel_repo = ChannelRepository(session)
        channels = await channel_repo.get_user_channels(message.from_user.id)

    if not channels:
        await message.answer(
            "📭 Sizda hali kanallar yo'q.\n\nKanal qo'shish uchun /add buyrug'ini yuboring.",
            reply_markup=get_back_keyboard()
        )
        return

    await message.answer(
        "📢 <b>Sizning kanallaringiz</b>\n\nBoshqarish uchun kanalni tanlang:",
        reply_markup=get_channels_keyboard(channels)
    )


@router.message(Command("add"))
async def cmd_add(message: Message, state: FSMContext):
    """Handle /add command"""
    await state.set_state(AddChannelStates.waiting_for_channel)
    await message.answer(
        "📢 <b>Kanal qo'shish</b>\n\n"
        "Kanaldan biror xabarni shu yerga forward qiling.\n\n"
        "⚠️ <b>Muhim:</b> Bot kanalingizda admin bo'lishi kerak!",
        reply_markup=get_cancel_keyboard()
    )


# ==================== Callback Query Handlers ====================

@router.callback_query(F.data == "main_menu")
async def callback_main_menu(callback: CallbackQuery, state: FSMContext):
    """Handle main menu callback"""
    await state.clear()
    text = (
        f"👋 Salom, <b>{callback.from_user.full_name}</b>!\n\n"
        "Quyidagi tugmalardan birini tanlang:"
    )
    await callback.message.edit_text(text, reply_markup=get_main_menu_keyboard())
    await callback.answer()


@router.callback_query(F.data == "stats_menu")
async def callback_stats_menu(callback: CallbackQuery):
    """Handle stats menu callback"""
    async with async_session() as session:
        channel_repo = ChannelRepository(session)
        channels = await channel_repo.get_user_channels(callback.from_user.id)

    if not channels:
        await callback.message.edit_text(
            "📭 Sizda hali kanallar yo'q.\n\nKanal qo'shish uchun tugmani bosing.",
            reply_markup=get_back_keyboard()
        )
        await callback.answer()
        return

    await callback.message.edit_text(
        "📊 <b>Statistika ko'rish</b>\n\nKanalni tanlang:",
        reply_markup=get_stats_menu_keyboard(channels)
    )
    await callback.answer()


@router.callback_query(F.data == "channels_menu")
async def callback_channels_menu(callback: CallbackQuery):
    """Handle channels menu callback"""
    async with async_session() as session:
        channel_repo = ChannelRepository(session)
        channels = await channel_repo.get_user_channels(callback.from_user.id)

    if not channels:
        await callback.message.edit_text(
            "📭 Sizda hali kanallar yo'q.\n\nKanal qo'shish uchun tugmani bosing.",
            reply_markup=get_back_keyboard()
        )
        await callback.answer()
        return

    await callback.message.edit_text(
        "📢 <b>Sizning kanallaringiz</b>\n\nBoshqarish uchun kanalni tanlang:",
        reply_markup=get_channels_keyboard(channels)
    )
    await callback.answer()


@router.callback_query(F.data == "add_channel")
async def callback_add_channel(callback: CallbackQuery, state: FSMContext):
    """Handle add channel callback"""
    await state.set_state(AddChannelStates.waiting_for_channel)
    await callback.message.edit_text(
        "📢 <b>Kanal qo'shish</b>\n\n"
        "Kanaldan biror xabarni shu yerga forward qiling.\n\n"
        "⚠️ <b>Muhim:</b> Bot kanalingizda admin bo'lishi kerak!",
        reply_markup=get_cancel_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "help")
async def callback_help(callback: CallbackQuery):
    """Handle help callback"""
    text = (
        "📖 <b>Bot haqida qo'llanma</b>\n\n"
        "<b>Asosiy buyruqlar:</b>\n"
        "/start - Botni ishga tushirish\n"
        "/help - Yordam\n"
        "/stats - Statistika\n"
        "/channels - Kanallar ro'yxati\n"
        "/add - Kanal qo'shish\n\n"
        "<b>Kanal qo'shish:</b>\n"
        "1. Botni kanalingizga admin qiling\n"
        "2. ➕ Kanal qo'shish tugmasini bosing\n"
        "3. Kanaldan biror xabarni forward qiling\n\n"
        "<b>Statistika:</b>\n"
        "Bot quyidagi ma'lumotlarni kuzatadi:\n"
        "• Kunlik/haftalik/oylik/yillik postlar soni\n"
        "• Muhokamali va muhokamasi postlar\n"
        "• Jami muhokama xabarlari soni"
    )
    await callback.message.edit_text(text, reply_markup=get_back_keyboard())
    await callback.answer()


@router.callback_query(F.data == "cancel")
async def callback_cancel(callback: CallbackQuery, state: FSMContext):
    """Handle cancel callback"""
    await state.clear()
    await callback.message.edit_text(
        "❌ Amal bekor qilindi.",
        reply_markup=get_back_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data.startswith("channel:"))
async def callback_channel(callback: CallbackQuery):
    """Handle channel selection callback"""
    channel_id = int(callback.data.split(":")[1])
    
    async with async_session() as session:
        channel_repo = ChannelRepository(session)
        channel = await channel_repo.get_channel(channel_id)

    if not channel:
        await callback.answer("Kanal topilmadi!", show_alert=True)
        return

    text = (
        f"📢 <b>{channel.channel_title}</b>\n\n"
        f"🆔 ID: <code>{channel.channel_id}</code>\n"
    )
    if channel.channel_username:
        text += f"📎 Username: @{channel.channel_username}\n"
    text += f"📅 Qo'shilgan: {channel.added_at.strftime('%d.%m.%Y %H:%M')}"

    await callback.message.edit_text(
        text,
        reply_markup=get_channel_actions_keyboard(channel_id)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("channel_stats:"))
async def callback_channel_stats(callback: CallbackQuery):
    """Handle channel stats callback"""
    channel_id = int(callback.data.split(":")[1])
    
    async with async_session() as session:
        channel_repo = ChannelRepository(session)
        channel = await channel_repo.get_channel(channel_id)

    if not channel:
        await callback.answer("Kanal topilmadi!", show_alert=True)
        return

    await callback.message.edit_text(
        f"📊 <b>{channel.channel_title}</b>\n\nStatistika davrini tanlang:",
        reply_markup=get_stats_period_keyboard(channel_id)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("stats:"))
async def callback_stats(callback: CallbackQuery):
    """Handle stats period selection callback"""
    parts = callback.data.split(":")
    period = parts[1]
    channel_id = int(parts[2])
    
    async with async_session() as session:
        channel_repo = ChannelRepository(session)
        post_repo = PostRepository(session)
        
        channel = await channel_repo.get_channel(channel_id)
        if not channel:
            await callback.answer("Kanal topilmadi!", show_alert=True)
            return

        if period == "all":
            stats = await post_repo.get_all_time_stats(channel_id)
        else:
            stats = await post_repo.get_stats(channel_id, period)

    text = await format_stats(stats, channel.channel_title)
    await callback.message.edit_text(
        text,
        reply_markup=get_stats_period_keyboard(channel_id)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("delete_channel:"))
async def callback_delete_channel(callback: CallbackQuery):
    """Handle delete channel callback"""
    channel_id = int(callback.data.split(":")[1])
    
    async with async_session() as session:
        channel_repo = ChannelRepository(session)
        channel = await channel_repo.get_channel(channel_id)

    if not channel:
        await callback.answer("Kanal topilmadi!", show_alert=True)
        return

    await callback.message.edit_text(
        f"⚠️ <b>{channel.channel_title}</b> kanalini o'chirmoqchimisiz?\n\n"
        "Bu amalni qaytarib bo'lmaydi!",
        reply_markup=get_confirm_delete_keyboard(channel_id)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("confirm_delete:"))
async def callback_confirm_delete(callback: CallbackQuery):
    """Handle confirm delete callback"""
    channel_id = int(callback.data.split(":")[1])
    
    async with async_session() as session:
        channel_repo = ChannelRepository(session)
        result = await channel_repo.delete_channel(channel_id)

    if result:
        await callback.message.edit_text(
            "✅ Kanal muvaffaqiyatli o'chirildi!",
            reply_markup=get_back_keyboard("channels_menu")
        )
    else:
        await callback.answer("Xatolik yuz berdi!", show_alert=True)
    
    await callback.answer()


# ==================== Message Handlers (FSM) ====================

@router.message(AddChannelStates.waiting_for_channel)
async def process_channel_forward(message: Message, state: FSMContext, bot: Bot):
    """Process forwarded message from channel"""
    if not message.forward_origin:
        await message.answer(
            "❌ Iltimos, kanaldan xabar forward qiling!",
            reply_markup=get_cancel_keyboard()
        )
        return

    # Check if it's from a channel
    from aiogram.types import MessageOriginChannel
    if not isinstance(message.forward_origin, MessageOriginChannel):
        await message.answer(
            "❌ Bu xabar kanaldan emas. Iltimos, kanaldan xabar forward qiling!",
            reply_markup=get_cancel_keyboard()
        )
        return

    channel_id = message.forward_origin.chat.id
    channel_title = message.forward_origin.chat.title
    channel_username = message.forward_origin.chat.username

    # Check if bot is admin in the channel
    try:
        chat_member = await bot.get_chat_member(channel_id, bot.id)
        if chat_member.status not in ["administrator", "creator"]:
            await message.answer(
                "❌ Bot bu kanalda admin emas!\n\n"
                "Avval botni kanalga admin qilib qo'shing va qayta urinib ko'ring.",
                reply_markup=get_cancel_keyboard()
            )
            return
    except Exception as e:
        await message.answer(
            "❌ Bot bu kanalga kira olmadi!\n\n"
            "Avval botni kanalga admin qilib qo'shing va qayta urinib ko'ring.",
            reply_markup=get_cancel_keyboard()
        )
        return

    # Add channel to database
    async with async_session() as session:
        channel_repo = ChannelRepository(session)
        
        # Check if channel already exists
        existing = await channel_repo.get_channel(channel_id)
        if existing:
            await message.answer(
                f"⚠️ <b>{channel_title}</b> kanali allaqachon qo'shilgan!",
                reply_markup=get_back_keyboard("channels_menu")
            )
            await state.clear()
            return

        await channel_repo.add_channel(
            channel_id=channel_id,
            channel_title=channel_title,
            channel_username=channel_username,
            added_by=message.from_user.id,
        )

    await state.clear()
    await message.answer(
        f"✅ <b>{channel_title}</b> kanali muvaffaqiyatli qo'shildi!\n\n"
        "Endi bot kanaldan kelgan postlarni kuzatib boradi.",
        reply_markup=get_back_keyboard("channels_menu")
    )
