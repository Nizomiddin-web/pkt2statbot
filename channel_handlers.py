from datetime import datetime, timezone

from aiogram import Bot, F, Router
from aiogram.types import Message

from database import async_session
from repositories import ChannelRepository, PostRepository

channel_router = Router()


def make_naive(dt: datetime | None) -> datetime:
    """Convert timezone-aware datetime to naive (UTC)"""
    if dt is None:
        return datetime.utcnow()
    if dt.tzinfo is not None:
        # Convert to UTC and remove timezone info
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


@channel_router.channel_post()
async def handle_channel_post(message: Message, bot: Bot):
    """Handle new posts in tracked channels"""
    channel_id = message.chat.id

    async with async_session() as session:
        channel_repo = ChannelRepository(session)
        post_repo = PostRepository(session)

        # Check if channel is tracked
        channel = await channel_repo.get_channel(channel_id)
        if not channel:
            return

        # Get text preview
        text_preview = None
        if message.text:
            text_preview = message.text
        elif message.caption:
            text_preview = message.caption

        # Check for discussion (reply to message)
        has_discussion = False
        discussion_count = 0

        # Get message info for discussion check
        if message.reply_to_message:
            has_discussion = True

        # Check if post already exists
        existing = await post_repo.get_post(message.message_id, channel_id)
        if existing:
            return

        # Convert datetime to naive UTC
        post_date = make_naive(message.date)

        # Add post to database
        await post_repo.add_post(
            message_id=message.message_id,
            channel_id=channel_id,
            post_date=post_date,
            has_discussion=has_discussion,
            discussion_count=discussion_count,
            text_preview=text_preview,
        )


@channel_router.edited_channel_post()
async def handle_edited_channel_post(message: Message):
    """Handle edited posts in tracked channels"""
    # We don't need to do anything special for edited posts
    # The original post is already tracked
    pass


# Handler for discussion group messages
discussion_router = Router()


@discussion_router.message(F.reply_to_message)
async def handle_discussion_message(message: Message):
    """Handle messages in discussion groups linked to channels"""
    if not message.reply_to_message:
        return

    # Check if this is a reply to a channel post
    reply = message.reply_to_message

    # Get the original channel message
    if reply.forward_from_chat and reply.forward_from_chat.type == "channel":
        channel_id = reply.forward_from_chat.id
        original_message_id = reply.forward_from_message_id

        if not original_message_id:
            return

        async with async_session() as session:
            channel_repo = ChannelRepository(session)
            post_repo = PostRepository(session)

            # Check if channel is tracked
            channel = await channel_repo.get_channel(channel_id)
            if not channel:
                return

            # Get current post
            post = await post_repo.get_post(original_message_id, channel_id)
            if post:
                # Increment discussion count
                await post_repo.update_discussion(
                    original_message_id,
                    channel_id,
                    post.discussion_count + 1
                )
            else:
                # Create post if it doesn't exist
                # Convert datetime to naive UTC
                post_date = make_naive(reply.forward_date)

                await post_repo.add_post(
                    message_id=original_message_id,
                    channel_id=channel_id,
                    post_date=post_date,
                    has_discussion=True,
                    discussion_count=1,
                    text_preview=reply.text or reply.caption,
                )