from datetime import datetime, timedelta
from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from models import Channel, Post, User


class ChannelRepository:
    """Repository for channel operations"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def add_channel(
        self, channel_id: int, channel_title: str, added_by: int, channel_username: str | None = None
    ) -> Channel:
        """Add a new channel"""
        channel = Channel(
            channel_id=channel_id,
            channel_title=channel_title,
            channel_username=channel_username,
            added_by=added_by,
        )
        self.session.add(channel)
        await self.session.commit()
        await self.session.refresh(channel)
        return channel

    async def get_channel(self, channel_id: int) -> Channel | None:
        """Get channel by ID"""
        result = await self.session.execute(
            select(Channel).where(Channel.channel_id == channel_id)
        )
        return result.scalar_one_or_none()

    async def get_all_channels(self) -> list[Channel]:
        """Get all active channels"""
        result = await self.session.execute(
            select(Channel).where(Channel.is_active == True).order_by(Channel.added_at.desc())
        )
        return list(result.scalars().all())

    async def get_user_channels(self, user_id: int) -> list[Channel]:
        """Get channels added by user"""
        result = await self.session.execute(
            select(Channel).where(
                and_(Channel.added_by == user_id, Channel.is_active == True)
            ).order_by(Channel.added_at.desc())
        )
        return list(result.scalars().all())

    async def remove_channel(self, channel_id: int) -> bool:
        """Remove channel (soft delete)"""
        channel = await self.get_channel(channel_id)
        if channel:
            channel.is_active = False
            await self.session.commit()
            return True
        return False

    async def delete_channel(self, channel_id: int) -> bool:
        """Permanently delete channel"""
        channel = await self.get_channel(channel_id)
        if channel:
            await self.session.delete(channel)
            await self.session.commit()
            return True
        return False


class PostRepository:
    """Repository for post operations"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def add_post(
        self,
        message_id: int,
        channel_id: int,
        post_date: datetime,
        has_discussion: bool = False,
        discussion_count: int = 0,
        text_preview: str | None = None,
    ) -> Post:
        """Add a new post"""
        post = Post(
            message_id=message_id,
            channel_id=channel_id,
            post_date=post_date,
            has_discussion=has_discussion,
            discussion_count=discussion_count,
            text_preview=text_preview[:500] if text_preview else None,
        )
        self.session.add(post)
        await self.session.commit()
        await self.session.refresh(post)
        return post

    async def get_post(self, message_id: int, channel_id: int) -> Post | None:
        """Get post by message ID and channel ID"""
        result = await self.session.execute(
            select(Post).where(
                and_(Post.message_id == message_id, Post.channel_id == channel_id)
            )
        )
        return result.scalar_one_or_none()

    async def update_discussion(self, message_id: int, channel_id: int, discussion_count: int):
        """Update discussion count for a post"""
        post = await self.get_post(message_id, channel_id)
        if post:
            post.has_discussion = discussion_count > 0
            post.discussion_count = discussion_count
            await self.session.commit()

    async def get_stats(
        self, channel_id: int, period: str = "daily"
    ) -> dict:
        """Get statistics for a channel"""
        now = datetime.utcnow()
        
        if period == "daily":
            start_date = now - timedelta(days=1)
        elif period == "weekly":
            start_date = now - timedelta(weeks=1)
        elif period == "monthly":
            start_date = now - timedelta(days=30)
        elif period == "yearly":
            start_date = now - timedelta(days=365)
        else:
            start_date = now - timedelta(days=1)

        # Total posts in period
        total_posts_result = await self.session.execute(
            select(func.count(Post.id)).where(
                and_(
                    Post.channel_id == channel_id,
                    Post.post_date >= start_date
                )
            )
        )
        total_posts = total_posts_result.scalar() or 0

        # Posts with discussions
        posts_with_discussion_result = await self.session.execute(
            select(func.count(Post.id)).where(
                and_(
                    Post.channel_id == channel_id,
                    Post.post_date >= start_date,
                    Post.has_discussion == True
                )
            )
        )
        posts_with_discussion = posts_with_discussion_result.scalar() or 0

        # Total discussion messages
        total_discussion_result = await self.session.execute(
            select(func.sum(Post.discussion_count)).where(
                and_(
                    Post.channel_id == channel_id,
                    Post.post_date >= start_date
                )
            )
        )
        total_discussion = total_discussion_result.scalar() or 0

        return {
            "period": period,
            "start_date": start_date,
            "end_date": now,
            "total_posts": total_posts,
            "posts_with_discussion": posts_with_discussion,
            "posts_without_discussion": total_posts - posts_with_discussion,
            "total_discussion_messages": total_discussion,
            "avg_discussion_per_post": round(total_discussion / total_posts, 2) if total_posts > 0 else 0,
        }

    async def get_all_time_stats(self, channel_id: int) -> dict:
        """Get all-time statistics for a channel"""
        # Total posts
        total_posts_result = await self.session.execute(
            select(func.count(Post.id)).where(Post.channel_id == channel_id)
        )
        total_posts = total_posts_result.scalar() or 0

        # Posts with discussions
        posts_with_discussion_result = await self.session.execute(
            select(func.count(Post.id)).where(
                and_(
                    Post.channel_id == channel_id,
                    Post.has_discussion == True
                )
            )
        )
        posts_with_discussion = posts_with_discussion_result.scalar() or 0

        # Total discussion messages
        total_discussion_result = await self.session.execute(
            select(func.sum(Post.discussion_count)).where(Post.channel_id == channel_id)
        )
        total_discussion = total_discussion_result.scalar() or 0

        # First and last post dates
        first_post_result = await self.session.execute(
            select(func.min(Post.post_date)).where(Post.channel_id == channel_id)
        )
        first_post_date = first_post_result.scalar()

        last_post_result = await self.session.execute(
            select(func.max(Post.post_date)).where(Post.channel_id == channel_id)
        )
        last_post_date = last_post_result.scalar()

        return {
            "total_posts": total_posts,
            "posts_with_discussion": posts_with_discussion,
            "posts_without_discussion": total_posts - posts_with_discussion,
            "total_discussion_messages": total_discussion,
            "avg_discussion_per_post": round(total_discussion / total_posts, 2) if total_posts > 0 else 0,
            "first_post_date": first_post_date,
            "last_post_date": last_post_date,
        }


class UserRepository:
    """Repository for user operations"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_or_create_user(
        self, user_id: int, username: str | None, full_name: str, is_admin: bool = False
    ) -> User:
        """Get or create user"""
        result = await self.session.execute(
            select(User).where(User.user_id == user_id)
        )
        user = result.scalar_one_or_none()

        if user:
            # Update user info
            user.username = username
            user.full_name = full_name
            await self.session.commit()
        else:
            user = User(
                user_id=user_id,
                username=username,
                full_name=full_name,
                is_admin=is_admin,
            )
            self.session.add(user)
            await self.session.commit()
            await self.session.refresh(user)

        return user

    async def get_user(self, user_id: int) -> User | None:
        """Get user by ID"""
        result = await self.session.execute(
            select(User).where(User.user_id == user_id)
        )
        return result.scalar_one_or_none()
