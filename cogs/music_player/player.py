import asyncio
import random
from collections import deque

import discord
import yt_dlp
from discord.ext import commands

from .models import LoopMode, Song
from .utils import (
    FFMPEG_BEFORE_OPTIONS,
    FFMPEG_OPTIONS_ARGS,
    IDLE_TIMEOUT,
    YDL_OPTIONS,
    YDL_STREAM_OPTIONS,
    is_url,
)


class MusicPlayer:
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.queues: dict[int, deque] = {}
        self.now_playing: dict[int, Song | None] = {}
        self.loop_modes: dict[int, LoopMode] = {}
        self.idle_timers: dict[int, asyncio.Task | None] = {}
        self.idle_warnings_sent: dict[int, bool] = {}
        self.idle_timeout = IDLE_TIMEOUT

    def get_queue(self, channel_id: int) -> deque:
        if channel_id not in self.queues:
            self.queues[channel_id] = deque()
        return self.queues[channel_id]

    def clear_queue(self, channel_id: int):
        if channel_id in self.queues:
            self.queues[channel_id].clear()

        self.now_playing[channel_id] = None
        self.loop_modes[channel_id] = LoopMode.OFF

        self.cancel_idle_timer(channel_id)

        if channel_id in self.idle_warnings_sent:
            del self.idle_warnings_sent[channel_id]

    async def extract_song_info(
        self, search_or_url: str, requester: discord.Member
    ) -> Song | None:
        try:
            loop = asyncio.get_event_loop()
            query = search_or_url if is_url(search_or_url) else f"ytsearch:{search_or_url}"
            with yt_dlp.YoutubeDL(YDL_OPTIONS) as ydl:  # type: ignore
                info = await loop.run_in_executor(
                    None, lambda: ydl.extract_info(query, download=False)
                )

                if not info:
                    return None

                if "entries" in info:
                    if not info["entries"]:
                        return None
                    info = info["entries"][0]

                webpage_url = info.get("webpage_url") or info.get("url")
                title = info.get("title", "Unknown Song")
                duration = info.get("duration")

                if not webpage_url:
                    return None

                return Song(
                    title=title or "Unknown",
                    url=webpage_url,
                    requester=requester,
                    duration=duration,
                )
        except Exception:
            return None

    async def _get_stream_url(self, url: str) -> str | None:
        try:
            loop = asyncio.get_event_loop()
            with yt_dlp.YoutubeDL(YDL_STREAM_OPTIONS) as ydl:  # type: ignore
                info = await loop.run_in_executor(
                    None, lambda: ydl.extract_info(url, download=False)
                )
                if not info:
                    return None
                if "entries" in info:
                    info = info["entries"][0] if info["entries"] else None
                if not info:
                    return None
                return info.get("url")
        except Exception:
            return None

    async def play_next(self, voice_client: discord.VoiceClient):
        channel_id = voice_client.channel.id
        queue = self.get_queue(channel_id)
        loop_mode = self.loop_modes.get(channel_id, LoopMode.OFF)
        current_song = self.now_playing.get(channel_id)

        if loop_mode == LoopMode.ONE and current_song:
            next_song = current_song
        elif loop_mode == LoopMode.ALL and current_song:
            queue.append(current_song)
            next_song = queue.popleft() if queue else None
        else:
            next_song = queue.popleft() if queue else None

        if not next_song:
            self.now_playing[channel_id] = None
            await self.start_idle_timer(voice_client)
            return

        self.now_playing[channel_id] = next_song

        def after_playing(error):
            if error:
                print(f"Player error: {error}")

            asyncio.run_coroutine_threadsafe(
                self.play_next(voice_client), self.bot.loop
            )

        try:
            stream_url = await self._get_stream_url(next_song.url)
            if not stream_url:
                print(f"Could not get stream URL for: {next_song.title}")
                await self.play_next(voice_client)
                return

            source = discord.FFmpegPCMAudio(
                stream_url,
                before_options=FFMPEG_BEFORE_OPTIONS,
                options=FFMPEG_OPTIONS_ARGS,
            )
            voice_client.play(source, after=after_playing)

            self.cancel_idle_timer(channel_id)

        except Exception as e:
            print(f"Error playing song: {e}")
            await self.play_next(voice_client)

    async def add_to_queue(self, song: Song, voice_client: discord.VoiceClient) -> bool:
        channel_id = voice_client.channel.id
        queue = self.get_queue(channel_id)

        if not voice_client.is_playing() and not voice_client.is_paused():
            self.now_playing[channel_id] = song

            def after_playing(error):
                if error:
                    print(f"Player error: {error}")

                asyncio.run_coroutine_threadsafe(
                    self.play_next(voice_client), self.bot.loop
                )

            try:
                stream_url = await self._get_stream_url(song.url)
                if not stream_url:
                    print(f"Could not get stream URL for: {song.title}")
                    return False

                source = discord.FFmpegPCMAudio(
                    stream_url,
                    before_options=FFMPEG_BEFORE_OPTIONS,
                    options=FFMPEG_OPTIONS_ARGS,
                )
                voice_client.play(source, after=after_playing)

                self.cancel_idle_timer(channel_id)
                return True

            except Exception as e:
                print(f"Error playing song: {e}")
                return False
        else:
            queue.append(song)
            return True

    def shuffle_queue(self, channel_id: int):
        queue = self.get_queue(channel_id)
        if len(queue) > 1:
            queue_list = list(queue)
            random.shuffle(queue_list)
            self.queues[channel_id] = deque(queue_list)

    def remove_from_queue(self, channel_id: int, position: int) -> Song | None:
        queue = self.get_queue(channel_id)
        if 1 <= position <= len(queue):
            queue_list = list(queue)
            removed_song = queue_list.pop(position - 1)
            self.queues[channel_id] = deque(queue_list)
            return removed_song
        return None

    async def start_idle_timer(self, voice_client: discord.VoiceClient):
        channel_id = voice_client.channel.id

        self.cancel_idle_timer(channel_id)

        async def idle_timeout():
            try:
                await asyncio.sleep(IDLE_TIMEOUT)

                if (
                    voice_client.is_connected()
                    and not voice_client.is_playing()
                    and not voice_client.is_paused()
                ):
                    notification_channel = await self.find_notification_channel(
                        voice_client.guild
                    )

                    if notification_channel:
                        embed = discord.Embed(
                            title="🔇 Auto-Disconnected",
                            description=f"Left **{voice_client.channel.name}** due to {IDLE_TIMEOUT // 60} minutes of inactivity.",
                            color=0xFF6B6B,
                        )
                        await notification_channel.send(embed=embed)

                    self.clear_queue(channel_id)
                    await voice_client.disconnect()

            except asyncio.CancelledError:
                pass

        self.idle_timers[channel_id] = asyncio.create_task(idle_timeout())

    def cancel_idle_timer(self, channel_id: int):
        if channel_id in self.idle_timers:
            timer = self.idle_timers[channel_id]
            if timer is not None:
                timer.cancel()
            self.idle_timers[channel_id] = None

        if channel_id in self.idle_warnings_sent:
            self.idle_warnings_sent[channel_id] = False

    async def find_notification_channel(
        self, guild: discord.Guild
    ) -> discord.TextChannel | None:
        preferred_names = ["music", "bot", "commands", "general"]

        for name in preferred_names:
            for channel in guild.text_channels:
                if name in channel.name.lower():
                    if channel.permissions_for(guild.me).send_messages:
                        return channel

        for channel in guild.text_channels:
            if channel.permissions_for(guild.me).send_messages:
                return channel

        return None

    async def check_empty_channel(self, voice_client: discord.VoiceClient):
        if not voice_client or not voice_client.channel:
            return

        human_members = [
            member for member in voice_client.channel.members if not member.bot
        ]

        if not human_members:
            await self.start_idle_timer(voice_client)
        else:
            self.cancel_idle_timer(voice_client.channel.id)
