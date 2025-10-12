import asyncio
import random
import re
from collections import deque
from dataclasses import dataclass
from enum import Enum
from typing import Dict, Optional

import discord
import yt_dlp
from discord import app_commands
from discord.ext import commands

URL_REGEX = r"^(https?|ftp)://[^\s/$.?#].[^\s]*$"


def is_url(string):
    return re.match(URL_REGEX, string) is not None


YDL_OPTIONS = {
    "format": "bestaudio/best",
    "noplaylist": True,
    "quiet": True,
    "source_address": "0.0.0.0",
}

FFMPEG_OPTIONS = {
    "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
    "options": "-vn",
}


class LoopMode(Enum):
    OFF = "off"
    ONE = "one"
    ALL = "all"


@dataclass
class Song:
    title: str
    url: str
    requester: discord.Member
    duration: Optional[int] = None

    def __post_init__(self):
        # Ensure title is never None
        if self.title is None:
            self.title = "Unknown"


class Music(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        # Dictionary to store queues for each voice channel (key: channel_id, value: deque of Songs)
        self.queues: Dict[int, deque] = {}
        # Dictionary to track currently playing songs (key: channel_id, value: Song)
        self.now_playing: Dict[int, Optional[Song]] = {}
        # Dictionary to track loop modes for each voice channel (key: channel_id, value: LoopMode)
        self.loop_modes: Dict[int, LoopMode] = {}
        # Dictionary to track idle timers for each voice channel (key: channel_id, value: asyncio.Task)
        self.idle_timers: Dict[int, Optional[asyncio.Task]] = {}
        # Idle timeout in seconds (5 minutes)
        self.idle_timeout = 300
        # Track if we've sent idle warnings
        self.idle_warnings_sent: Dict[int, bool] = {}

    def get_queue(self, channel_id: int) -> deque:
        """Get or create a queue for a voice channel"""
        if channel_id not in self.queues:
            self.queues[channel_id] = deque()
        return self.queues[channel_id]

    def clear_queue(self, channel_id: int):
        """Clear queue and now playing for a voice channel"""
        if channel_id in self.queues:
            self.queues[channel_id].clear()
        self.now_playing[channel_id] = None
        self.loop_modes[channel_id] = LoopMode.OFF
        # Cancel idle timer if exists
        if channel_id in self.idle_timers and self.idle_timers[channel_id]:
            if not self.idle_timers[channel_id].done():
                self.idle_timers[channel_id].cancel()
        self.idle_timers[channel_id] = None
        self.idle_warnings_sent[channel_id] = False

    async def play_next(self, channel_id: int, voice_client):
        """Play the next song in the queue"""
        queue = self.get_queue(channel_id)
        loop_mode = self.loop_modes.get(channel_id, LoopMode.OFF)
        current_song = self.now_playing.get(channel_id)

        # Handle loop modes
        if current_song and loop_mode == LoopMode.ONE:
            # Loop one: replay the current song
            def after_playing(error):
                if error:
                    print(f"Player error: {error}")
                asyncio.create_task(self.play_next(channel_id, voice_client))

            voice_client.play(
                discord.FFmpegPCMAudio(current_song.url, **FFMPEG_OPTIONS),
                after=after_playing,
            )
            return
        elif current_song and loop_mode == LoopMode.ALL:
            # Loop all: add current song to end of queue
            queue.append(current_song)

        if queue:
            song = queue.popleft()
            self.now_playing[channel_id] = song

            def after_playing(error):
                if error:
                    print(f"Player error: {error}")
                # Play next song after current one finishes
                asyncio.create_task(self.play_next(channel_id, voice_client))

            voice_client.play(
                discord.FFmpegPCMAudio(song.url, **FFMPEG_OPTIONS), after=after_playing
            )
        else:
            # No more songs in queue
            self.now_playing[channel_id] = None
            # Start idle timer since queue is empty
            await self.start_idle_timer(channel_id)

    @commands.command(name="join")
    async def join_prefix(self, ctx: commands.Context):
        if not ctx.author.voice:
            await ctx.send("❌ You need to be in a voice channel to use this command!")
            return

        voice_channel = ctx.author.voice.channel

        if ctx.voice_client:
            if ctx.voice_client.channel == voice_channel:
                await ctx.send(f"🔊 I'm already connected to {voice_channel.name}!")
                return
            else:
                await ctx.voice_client.move_to(voice_channel)
                await ctx.send(f"🔄 Moved to {voice_channel.name}!")
                return

        try:
            await voice_channel.connect()
            await ctx.send(f"🔊 Connected to {voice_channel.name}!")
        except Exception as e:
            await ctx.send(f"❌ Failed to connect to voice channel: {str(e)}")

    @app_commands.command(name="join", description="Join your voice channel")
    async def join_slash(self, interaction: discord.Interaction):
        if not interaction.user.voice:
            await interaction.response.send_message(
                "❌ You need to be in a voice channel to use this command!"
            )
            return

        voice_channel = interaction.user.voice.channel

        if interaction.guild.voice_client:
            if interaction.guild.voice_client.channel == voice_channel:
                await interaction.response.send_message(
                    f"🔊 I'm already connected to {voice_channel.name}!"
                )
                return
            else:
                await interaction.guild.voice_client.move_to(voice_channel)
                await interaction.response.send_message(
                    f"🔄 Moved to {voice_channel.name}!"
                )
                return

        try:
            await voice_channel.connect()
            await interaction.response.send_message(
                f"🔊 Connected to {voice_channel.name}!"
            )
        except Exception as e:
            await interaction.response.send_message(
                f"❌ Failed to connect to voice channel: {str(e)}"
            )

    @commands.command(name="leave")
    async def leave_prefix(self, ctx: commands.Context):
        if not ctx.voice_client:
            await ctx.send("❌ I'm not connected to any voice channel!")
            return

        try:
            channel_name = ctx.voice_client.channel.name
            channel_id = ctx.voice_client.channel.id
            # Clear the queue when leaving
            self.clear_queue(channel_id)
            await ctx.voice_client.disconnect()
            await ctx.send(f"👋 Disconnected from {channel_name}!")
        except Exception as e:
            await ctx.send(f"❌ Failed to disconnect: {str(e)}")

    @app_commands.command(name="leave", description="Leave the current voice channel")
    async def leave_slash(self, interaction: discord.Interaction):
        if not interaction.guild.voice_client:
            await interaction.response.send_message(
                "❌ I'm not connected to any voice channel!"
            )
            return

        try:
            channel_name = interaction.guild.voice_client.channel.name
            channel_id = interaction.guild.voice_client.channel.id
            # Clear the queue when leaving
            self.clear_queue(channel_id)
            await interaction.guild.voice_client.disconnect()
            await interaction.response.send_message(
                f"👋 Disconnected from {channel_name}!"
            )
        except Exception as e:
            await interaction.response.send_message(
                f"❌ Failed to disconnect: {str(e)}"
            )

    @commands.command(name="play")
    async def play_prefix(self, ctx: commands.Context, *, search_or_url: str):
        if not ctx.author.voice or not ctx.author.voice.channel:
            await ctx.send("❌ You need to be in a voice channel to use this command!")
            return

        voice_channel = ctx.author.voice.channel
        if not ctx.voice_client:
            try:
                await voice_channel.connect()
            except Exception as e:
                await ctx.send(f"❌ Failed to connect to voice channel: {str(e)}")
                return

        try:
            with yt_dlp.YoutubeDL(YDL_OPTIONS) as ydl:
                if is_url(search_or_url):
                    info = ydl.extract_info(search_or_url, download=False)
                else:
                    info = ydl.extract_info(f"ytsearch:{search_or_url}", download=False)

                if not info:
                    await ctx.send("❌ Could not find a song to play.")
                    return

                if "entries" in info:
                    info = info["entries"][0]

                URL = info.get("url")
                title = info.get("title", "Unknown")
                duration = info.get("duration")

                if not URL:
                    await ctx.send("❌ Could not find a playable URL.")
                    return

                # Create song object
                song = Song(
                    title=title or "Unknown",
                    url=URL,
                    requester=ctx.author,
                    duration=duration,
                )

                if ctx.voice_client:
                    channel_id = ctx.voice_client.channel.id
                    queue = self.get_queue(channel_id)

                    if ctx.voice_client.is_playing() or ctx.voice_client.is_paused():
                        # Add to queue if something is already playing
                        queue.append(song)
                        position = len(queue)
                        await ctx.send(
                            f"📝 Added to queue (Position #{position}): **{title}**"
                        )
                        # Cancel idle timer since we have songs queued
                        self.cancel_idle_timer(channel_id)
                    else:
                        # Play immediately if nothing is playing
                        self.now_playing[channel_id] = song

                        def after_playing(error):
                            if error:
                                print(f"Player error: {error}")
                            # Play next song after current one finishes
                            asyncio.create_task(
                                self.play_next(channel_id, ctx.voice_client)
                            )

                        ctx.voice_client.play(
                            discord.FFmpegPCMAudio(URL, **FFMPEG_OPTIONS),
                            after=after_playing,
                        )
                        await ctx.send(f"🎵 Now playing: **{title}**")
                        # Cancel idle timer since we're playing music
                        self.cancel_idle_timer(channel_id)

        except Exception as e:
            await ctx.send(f"❌ Error playing song: {str(e)}")

    @app_commands.command(
        name="play",
        description="Play a song from YouTube by searching or using a direct URL",
    )
    async def play_slash(self, interaction: discord.Interaction, search_or_url: str):
        if not interaction.user.voice:
            await interaction.response.send_message(
                "❌ You need to be in a voice channel to use this command!"
            )
            return

        voice_channel = interaction.user.voice.channel
        if not interaction.guild.voice_client:
            try:
                await voice_channel.connect()
            except Exception as e:
                await interaction.response.send_message(
                    f"❌ Failed to connect to voice channel: {str(e)}"
                )
                return

        try:
            await interaction.response.defer()
            with yt_dlp.YoutubeDL(YDL_OPTIONS) as ydl:
                if is_url(search_or_url):
                    info = ydl.extract_info(search_or_url, download=False)
                else:
                    info = ydl.extract_info(f"ytsearch:{search_or_url}", download=False)

                if not info:
                    await interaction.followup.send("❌ Could not find a song to play.")
                    return

                if "entries" in info:
                    info = info["entries"][0]

                URL = info.get("url")
                title = info.get("title", "Unknown")
                duration = info.get("duration")

                if not URL:
                    await interaction.followup.send("❌ Could not find a playable URL.")
                    return

                # Create song object
                song = Song(
                    title=title or "Unknown",
                    url=URL,
                    requester=interaction.user,
                    duration=duration,
                )

                if interaction.guild.voice_client:
                    channel_id = interaction.guild.voice_client.channel.id
                    queue = self.get_queue(channel_id)

                    if (
                        interaction.guild.voice_client.is_playing()
                        or interaction.guild.voice_client.is_paused()
                    ):
                        # Add to queue if something is already playing
                        queue.append(song)
                        position = len(queue)
                        await interaction.followup.send(
                            f"📝 Added to queue (Position #{position}): **{title}**"
                        )
                        # Cancel idle timer since we have songs queued
                        self.cancel_idle_timer(channel_id)
                    else:
                        # Play immediately if nothing is playing
                        self.now_playing[channel_id] = song

                        def after_playing(error):
                            if error:
                                print(f"Player error: {error}")
                            # Play next song after current one finishes
                            asyncio.create_task(
                                self.play_next(
                                    channel_id, interaction.guild.voice_client
                                )
                            )

                        interaction.guild.voice_client.play(
                            discord.FFmpegPCMAudio(URL, **FFMPEG_OPTIONS),
                            after=after_playing,
                        )
                        await interaction.followup.send(f"🎵 Now playing: **{title}**")
                        # Cancel idle timer since we're playing music
                        self.cancel_idle_timer(channel_id)

        except Exception as e:
            await interaction.followup.send(f"❌ Error playing song: {str(e)}")

    @commands.command(name="pause")
    async def pause_prefix(self, ctx: commands.Context):
        if not ctx.voice_client:
            await ctx.send("❌ I'm not connected to any voice channel!")
            return

        if not ctx.voice_client.is_playing():
            await ctx.send("❌ Nothing is currently playing!")
            return

        if ctx.voice_client.is_paused():
            await ctx.send("❌ Audio is already paused!")
            return

        ctx.voice_client.pause()
        await ctx.send("⏸️ Audio paused!")

    @app_commands.command(name="pause", description="Pause the currently playing audio")
    async def pause_slash(self, interaction: discord.Interaction):
        if not interaction.guild.voice_client:
            await interaction.response.send_message(
                "❌ I'm not connected to any voice channel!"
            )
            return

        if not interaction.guild.voice_client.is_playing():
            await interaction.response.send_message("❌ Nothing is currently playing!")
            return

        if interaction.guild.voice_client.is_paused():
            await interaction.response.send_message("❌ Audio is already paused!")
            return

        interaction.guild.voice_client.pause()
        await interaction.response.send_message("⏸️ Audio paused!")

    @commands.command(name="resume")
    async def resume_prefix(self, ctx: commands.Context):
        if not ctx.voice_client:
            await ctx.send("❌ I'm not connected to any voice channel!")
            return

        if not ctx.voice_client.is_paused():
            await ctx.send("❌ Audio is not paused!")
            return

        ctx.voice_client.resume()
        await ctx.send("▶️ Audio resumed!")

    @app_commands.command(name="resume", description="Resume the paused audio")
    async def resume_slash(self, interaction: discord.Interaction):
        if not interaction.guild.voice_client:
            await interaction.response.send_message(
                "❌ I'm not connected to any voice channel!"
            )
            return

        if not interaction.guild.voice_client.is_paused():
            await interaction.response.send_message("❌ Audio is not paused!")
            return

        interaction.guild.voice_client.resume()
        await interaction.response.send_message("▶️ Audio resumed!")

    @commands.command(name="stop")
    async def stop_prefix(self, ctx: commands.Context):
        if not ctx.voice_client:
            await ctx.send("❌ I'm not connected to any voice channel!")
            return

        if not ctx.voice_client.is_playing() and not ctx.voice_client.is_paused():
            await ctx.send("❌ Nothing is currently playing!")
            return

        # Clear the queue and stop playback
        channel_id = ctx.voice_client.channel.id
        self.clear_queue(channel_id)
        ctx.voice_client.stop()
        await ctx.send("⏹️ Audio stopped and queue cleared!")
        # Start idle timer since we stopped everything
        await self.start_idle_timer(channel_id)

    @app_commands.command(name="stop", description="Stop the currently playing audio")
    async def stop_slash(self, interaction: discord.Interaction):
        if not interaction.guild.voice_client:
            await interaction.response.send_message(
                "❌ I'm not connected to any voice channel!"
            )
            return

        if (
            not interaction.guild.voice_client.is_playing()
            and not interaction.guild.voice_client.is_paused()
        ):
            await interaction.response.send_message("❌ Nothing is currently playing!")
            return

        # Clear the queue and stop playback
        channel_id = interaction.guild.voice_client.channel.id
        self.clear_queue(channel_id)
        interaction.guild.voice_client.stop()
        await interaction.response.send_message("⏹️ Audio stopped and queue cleared!")
        # Start idle timer since we stopped everything
        await self.start_idle_timer(channel_id)

    @commands.command(name="queue")
    async def queue_prefix(self, ctx: commands.Context):
        if not ctx.voice_client:
            await ctx.send("❌ I'm not connected to any voice channel!")
            return

        channel_id = ctx.voice_client.channel.id
        queue = self.get_queue(channel_id)
        current_song = self.now_playing.get(channel_id)

        if not current_song and not queue:
            await ctx.send("📝 The queue is empty!")
            return

        embed = discord.Embed(title="🎵 Music Queue", color=0x00FF00)

        # Show loop mode
        loop_mode = self.loop_modes.get(channel_id, LoopMode.OFF)
        loop_icons = {LoopMode.OFF: "➡️", LoopMode.ONE: "🔂", LoopMode.ALL: "🔁"}
        embed.add_field(
            name="Loop Mode",
            value=f"{loop_icons[loop_mode]} {loop_mode.value.title()}",
            inline=True,
        )

        # Show currently playing song
        if current_song:
            duration_str = (
                f" ({current_song.duration // 60}:{current_song.duration % 60:02d})"
                if current_song.duration
                else ""
            )
            embed.add_field(
                name="🎵 Now Playing",
                value=f"**{current_song.title}**{duration_str}\nRequested by: {current_song.requester.mention}",
                inline=False,
            )

        # Show queue
        if queue:
            queue_text = ""
            for i, song in enumerate(list(queue)[:10], 1):  # Show first 10 songs
                duration_str = (
                    f" ({song.duration // 60}:{song.duration % 60:02d})"
                    if song.duration
                    else ""
                )
                queue_text += f"{i}. **{song.title}**{duration_str}\n   Requested by: {song.requester.mention}\n"

            embed.add_field(
                name=f"📝 Up Next ({len(queue)} songs)",
                value=queue_text if queue_text else "Queue is empty",
                inline=False,
            )

            if len(queue) > 10:
                embed.add_field(
                    name="", value=f"... and {len(queue) - 10} more songs", inline=False
                )

        await ctx.send(embed=embed)

    @app_commands.command(name="queue", description="Show the current music queue")
    async def queue_slash(self, interaction: discord.Interaction):
        if not interaction.guild.voice_client:
            await interaction.response.send_message(
                "❌ I'm not connected to any voice channel!"
            )
            return

        channel_id = interaction.guild.voice_client.channel.id
        queue = self.get_queue(channel_id)
        current_song = self.now_playing.get(channel_id)

        if not current_song and not queue:
            await interaction.response.send_message("📝 The queue is empty!")
            return

        embed = discord.Embed(title="🎵 Music Queue", color=0x00FF00)

        # Show loop mode
        loop_mode = self.loop_modes.get(channel_id, LoopMode.OFF)
        loop_icons = {LoopMode.OFF: "➡️", LoopMode.ONE: "🔂", LoopMode.ALL: "🔁"}
        embed.add_field(
            name="Loop Mode",
            value=f"{loop_icons[loop_mode]} {loop_mode.value.title()}",
            inline=True,
        )

        # Show currently playing song
        if current_song:
            duration_str = (
                f" ({current_song.duration // 60}:{current_song.duration % 60:02d})"
                if current_song.duration
                else ""
            )
            embed.add_field(
                name="🎵 Now Playing",
                value=f"**{current_song.title}**{duration_str}\nRequested by: {current_song.requester.mention}",
                inline=False,
            )

        # Show queue
        if queue:
            queue_text = ""
            for i, song in enumerate(list(queue)[:10], 1):  # Show first 10 songs
                duration_str = (
                    f" ({song.duration // 60}:{song.duration % 60:02d})"
                    if song.duration
                    else ""
                )
                queue_text += f"{i}. **{song.title}**{duration_str}\n   Requested by: {song.requester.mention}\n"

            embed.add_field(
                name=f"📝 Up Next ({len(queue)} songs)",
                value=queue_text if queue_text else "Queue is empty",
                inline=False,
            )

            if len(queue) > 10:
                embed.add_field(
                    name="", value=f"... and {len(queue) - 10} more songs", inline=False
                )

        await interaction.response.send_message(embed=embed)

    @commands.command(name="skip")
    async def skip_prefix(self, ctx: commands.Context):
        if not ctx.voice_client:
            await ctx.send("❌ I'm not connected to any voice channel!")
            return

        if not ctx.voice_client.is_playing() and not ctx.voice_client.is_paused():
            await ctx.send("❌ Nothing is currently playing!")
            return

        channel_id = ctx.voice_client.channel.id
        queue = self.get_queue(channel_id)
        current_song = self.now_playing.get(channel_id)

        if current_song:
            # Stop current song, which will trigger the after callback to play next
            ctx.voice_client.stop()

            if queue:
                await ctx.send(
                    f"⏭️ Skipped **{current_song.title}** - Playing next song..."
                )
            else:
                await ctx.send(f"⏭️ Skipped **{current_song.title}** - Queue is empty!")
        else:
            await ctx.send("❌ Nothing is currently playing!")

    @app_commands.command(name="skip", description="Skip the currently playing song")
    async def skip_slash(self, interaction: discord.Interaction):
        if not interaction.guild.voice_client:
            await interaction.response.send_message(
                "❌ I'm not connected to any voice channel!"
            )
            return

        if (
            not interaction.guild.voice_client.is_playing()
            and not interaction.guild.voice_client.is_paused()
        ):
            await interaction.response.send_message("❌ Nothing is currently playing!")
            return

        channel_id = interaction.guild.voice_client.channel.id
        queue = self.get_queue(channel_id)
        current_song = self.now_playing.get(channel_id)

        if current_song:
            # Stop current song, which will trigger the after callback to play next
            interaction.guild.voice_client.stop()

            if queue:
                await interaction.response.send_message(
                    f"⏭️ Skipped **{current_song.title}** - Playing next song..."
                )
            else:
                await interaction.response.send_message(
                    f"⏭️ Skipped **{current_song.title}** - Queue is empty!"
                )
        else:
            await interaction.response.send_message("❌ Nothing is currently playing!")

    @commands.command(name="nowplaying", aliases=["np"])
    async def nowplaying_prefix(self, ctx: commands.Context):
        if not ctx.voice_client:
            await ctx.send("❌ I'm not connected to any voice channel!")
            return

        channel_id = ctx.voice_client.channel.id
        current_song = self.now_playing.get(channel_id)

        if not current_song:
            await ctx.send("❌ Nothing is currently playing!")
            return

        embed = discord.Embed(
            title="🎵 Now Playing",
            color=0x1DB954,
        )

        # Song title
        embed.add_field(name="Title", value=f"**{current_song.title}**", inline=False)

        # Duration if available
        if current_song.duration:
            minutes = current_song.duration // 60
            seconds = current_song.duration % 60
            duration_str = f"{minutes}:{seconds:02d}"
            embed.add_field(name="Duration", value=duration_str, inline=True)

        # Requester
        embed.add_field(
            name="Requested by", value=current_song.requester.mention, inline=True
        )

        # Player status
        status = "⏸️ Paused" if ctx.voice_client.is_paused() else "▶️ Playing"
        embed.add_field(name="Status", value=status, inline=True)

        # Queue info
        queue = self.get_queue(channel_id)
        if queue:
            embed.add_field(
                name="Up Next",
                value=f"{len(queue)} song{'s' if len(queue) != 1 else ''} in queue",
                inline=True,
            )

        # Loop mode
        loop_mode = self.loop_modes.get(channel_id, LoopMode.OFF)
        loop_icons = {LoopMode.OFF: "➡️", LoopMode.ONE: "🔂", LoopMode.ALL: "🔁"}
        embed.add_field(
            name="Loop Mode",
            value=f"{loop_icons[loop_mode]} {loop_mode.value.title()}",
            inline=True,
        )

        embed.set_footer(text="Use !queue to see the full queue")

        await ctx.send(embed=embed)

    @app_commands.command(
        name="nowplaying",
        description="Show information about the currently playing song",
    )
    async def nowplaying_slash(self, interaction: discord.Interaction):
        if not interaction.guild.voice_client:
            await interaction.response.send_message(
                "❌ I'm not connected to any voice channel!"
            )
            return

        channel_id = interaction.guild.voice_client.channel.id
        current_song = self.now_playing.get(channel_id)

        if not current_song:
            await interaction.response.send_message("❌ Nothing is currently playing!")
            return

        embed = discord.Embed(
            title="🎵 Now Playing",
            color=0x1DB954,
        )

        # Song title
        embed.add_field(name="Title", value=f"**{current_song.title}**", inline=False)

        # Duration if available
        if current_song.duration:
            minutes = current_song.duration // 60
            seconds = current_song.duration % 60
            duration_str = f"{minutes}:{seconds:02d}"
            embed.add_field(name="Duration", value=duration_str, inline=True)

        # Requester
        embed.add_field(
            name="Requested by", value=current_song.requester.mention, inline=True
        )

        # Player status
        status = (
            "⏸️ Paused" if interaction.guild.voice_client.is_paused() else "▶️ Playing"
        )
        embed.add_field(name="Status", value=status, inline=True)

        # Queue info
        queue = self.get_queue(channel_id)
        if queue:
            embed.add_field(
                name="Up Next",
                value=f"{len(queue)} song{'s' if len(queue) != 1 else ''} in queue",
                inline=True,
            )

        # Loop mode
        loop_mode = self.loop_modes.get(channel_id, LoopMode.OFF)
        loop_icons = {LoopMode.OFF: "➡️", LoopMode.ONE: "🔂", LoopMode.ALL: "🔁"}
        embed.add_field(
            name="Loop Mode",
            value=f"{loop_icons[loop_mode]} {loop_mode.value.title()}",
            inline=True,
        )

        embed.set_footer(text="Use /queue to see the full queue")

        await interaction.response.send_message(embed=embed)

    @commands.command(name="shuffle")
    async def shuffle_prefix(self, ctx: commands.Context):
        if not ctx.voice_client:
            await ctx.send("❌ I'm not connected to any voice channel!")
            return

        channel_id = ctx.voice_client.channel.id
        queue = self.get_queue(channel_id)

        if len(queue) < 2:
            await ctx.send("❌ Need at least 2 songs in the queue to shuffle!")
            return

        # Convert deque to list, shuffle, then convert back to deque
        queue_list = list(queue)
        random.shuffle(queue_list)

        # Clear and repopulate the queue
        queue.clear()
        queue.extend(queue_list)

        await ctx.send(f"🔀 Shuffled {len(queue_list)} songs in the queue!")

    @app_commands.command(name="shuffle", description="Shuffle the songs in the queue")
    async def shuffle_slash(self, interaction: discord.Interaction):
        if not interaction.guild.voice_client:
            await interaction.response.send_message(
                "❌ I'm not connected to any voice channel!"
            )
            return

        channel_id = interaction.guild.voice_client.channel.id
        queue = self.get_queue(channel_id)

        if len(queue) < 2:
            await interaction.response.send_message(
                "❌ Need at least 2 songs in the queue to shuffle!"
            )
            return

        # Convert deque to list, shuffle, then convert back to deque
        queue_list = list(queue)
        random.shuffle(queue_list)

        # Clear and repopulate the queue
        queue.clear()
        queue.extend(queue_list)

        await interaction.response.send_message(
            f"🔀 Shuffled {len(queue_list)} songs in the queue!"
        )

    @commands.command(name="remove", aliases=["rm"])
    async def remove_prefix(self, ctx: commands.Context, position: int):
        if not ctx.voice_client:
            await ctx.send("❌ I'm not connected to any voice channel!")
            return

        channel_id = ctx.voice_client.channel.id
        queue = self.get_queue(channel_id)

        if not queue:
            await ctx.send("❌ The queue is empty!")
            return

        if position < 1 or position > len(queue):
            await ctx.send(
                f"❌ Invalid position! Choose a number between 1 and {len(queue)}"
            )
            return

        # Convert to 0-based index
        index = position - 1
        queue_list = list(queue)
        removed_song = queue_list.pop(index)

        # Clear and repopulate the queue
        queue.clear()
        queue.extend(queue_list)

        await ctx.send(f"🗑️ Removed **{removed_song.title}** from position {position}")

    @app_commands.command(
        name="remove", description="Remove a song from the queue by position"
    )
    async def remove_slash(self, interaction: discord.Interaction, position: int):
        if not interaction.guild.voice_client:
            await interaction.response.send_message(
                "❌ I'm not connected to any voice channel!"
            )
            return

        channel_id = interaction.guild.voice_client.channel.id
        queue = self.get_queue(channel_id)

        if not queue:
            await interaction.response.send_message("❌ The queue is empty!")
            return

        if position < 1 or position > len(queue):
            await interaction.response.send_message(
                f"❌ Invalid position! Choose a number between 1 and {len(queue)}"
            )
            return

        # Convert to 0-based index
        index = position - 1
        queue_list = list(queue)
        removed_song = queue_list.pop(index)

        # Clear and repopulate the queue
        queue.clear()
        queue.extend(queue_list)

        await interaction.response.send_message(
            f"🗑️ Removed **{removed_song.title}** from position {position}"
        )

    @commands.command(name="clear")
    async def clear_prefix(self, ctx: commands.Context):
        if not ctx.voice_client:
            await ctx.send("❌ I'm not connected to any voice channel!")
            return

        channel_id = ctx.voice_client.channel.id
        queue = self.get_queue(channel_id)

        if not queue:
            await ctx.send("❌ The queue is already empty!")
            return

        queue_size = len(queue)
        queue.clear()
        await ctx.send(
            f"🧹 Cleared {queue_size} song{'s' if queue_size != 1 else ''} from the queue!"
        )

    @app_commands.command(name="clear", description="Clear all songs from the queue")
    async def clear_slash(self, interaction: discord.Interaction):
        if not interaction.guild.voice_client:
            await interaction.response.send_message(
                "❌ I'm not connected to any voice channel!"
            )
            return

        channel_id = interaction.guild.voice_client.channel.id
        queue = self.get_queue(channel_id)

        if not queue:
            await interaction.response.send_message("❌ The queue is already empty!")
            return

        queue_size = len(queue)
        queue.clear()
        await interaction.response.send_message(
            f"🧹 Cleared {queue_size} song{'s' if queue_size != 1 else ''} from the queue!"
        )

    @commands.command(name="loop")
    async def loop_prefix(self, ctx: commands.Context, mode: str = None):
        if not ctx.voice_client:
            await ctx.send("❌ I'm not connected to any voice channel!")
            return

        channel_id = ctx.voice_client.channel.id

        if mode is None:
            # Show current loop mode
            current_mode = self.loop_modes.get(channel_id, LoopMode.OFF)
            loop_icons = {LoopMode.OFF: "➡️", LoopMode.ONE: "🔂", LoopMode.ALL: "🔁"}
            await ctx.send(
                f"Current loop mode: {loop_icons[current_mode]} **{current_mode.value.title()}**"
            )
            return

        mode = mode.lower()
        if mode not in ["off", "one", "all"]:
            await ctx.send("❌ Invalid loop mode! Use: `off`, `one`, or `all`")
            return

        loop_mode = LoopMode(mode)
        self.loop_modes[channel_id] = loop_mode

        loop_messages = {
            LoopMode.OFF: "➡️ Loop disabled - Queue will play once",
            LoopMode.ONE: "🔂 Loop one - Current song will repeat",
            LoopMode.ALL: "🔁 Loop all - Queue will repeat when finished",
        }

        await ctx.send(loop_messages[loop_mode])

    @app_commands.command(
        name="loop",
        description="Set loop mode: off, one (repeat current song), or all (repeat queue)",
    )
    @app_commands.describe(
        mode="Loop mode: off (no loop), one (repeat current), all (repeat queue)"
    )
    @app_commands.choices(
        mode=[
            app_commands.Choice(name="Off - No looping", value="off"),
            app_commands.Choice(name="One - Repeat current song", value="one"),
            app_commands.Choice(name="All - Repeat entire queue", value="all"),
        ]
    )
    async def loop_slash(self, interaction: discord.Interaction, mode: str = None):
        if not interaction.guild.voice_client:
            await interaction.response.send_message(
                "❌ I'm not connected to any voice channel!"
            )
            return

        channel_id = interaction.guild.voice_client.channel.id

        if mode is None:
            # Show current loop mode
            current_mode = self.loop_modes.get(channel_id, LoopMode.OFF)
            loop_icons = {LoopMode.OFF: "➡️", LoopMode.ONE: "🔂", LoopMode.ALL: "🔁"}
            await interaction.response.send_message(
                f"Current loop mode: {loop_icons[current_mode]} **{current_mode.value.title()}**"
            )
            return

        mode = mode.lower()
        if mode not in ["off", "one", "all"]:
            await interaction.response.send_message(
                "❌ Invalid loop mode! Use: `off`, `one`, or `all`"
            )
            return

        loop_mode = LoopMode(mode)
        self.loop_modes[channel_id] = loop_mode

        loop_messages = {
            LoopMode.OFF: "➡️ Loop disabled - Queue will play once",
            LoopMode.ONE: "🔂 Loop one - Current song will repeat",
            LoopMode.ALL: "🔁 Loop all - Queue will repeat when finished",
        }

        await interaction.response.send_message(loop_messages[loop_mode])

    @commands.command(name="idle")
    async def idle_prefix(self, ctx: commands.Context):
        if not ctx.voice_client:
            await ctx.send("❌ I'm not connected to any voice channel!")
            return

        channel_id = ctx.voice_client.channel.id
        current_song = self.now_playing.get(channel_id)
        queue = self.get_queue(channel_id)
        idle_timer = self.idle_timers.get(channel_id)

        embed = discord.Embed(title="⏰ Auto-Disconnect Status", color=0xFF9900)

        if current_song or len(queue) > 0:
            embed.add_field(
                name="Status",
                value="🟢 Active - Music playing or queued",
                inline=False,
            )
            embed.add_field(
                name="Idle Timer",
                value="❌ No timer running",
                inline=False,
            )
        else:
            if idle_timer and not idle_timer.done():
                embed.add_field(
                    name="Status",
                    value="🟡 Idle - Timer running",
                    inline=False,
                )
                embed.add_field(
                    name="Idle Timer",
                    value="⏳ Will disconnect in ~5 minutes if no activity",
                    inline=False,
                )
            else:
                embed.add_field(
                    name="Status",
                    value="🔴 Idle - No timer (should start soon)",
                    inline=False,
                )

        embed.add_field(
            name="Auto-Disconnect Triggers",
            value="• Empty channel (immediate)\n• 5 minutes of inactivity",
            inline=False,
        )

        embed.set_footer(text="Timers reset when music plays or users join")
        await ctx.send(embed=embed)

    @app_commands.command(name="idle", description="Show auto-disconnect timer status")
    async def idle_slash(self, interaction: discord.Interaction):
        if not interaction.guild.voice_client:
            await interaction.response.send_message(
                "❌ I'm not connected to any voice channel!"
            )
            return

        channel_id = interaction.guild.voice_client.channel.id
        current_song = self.now_playing.get(channel_id)
        queue = self.get_queue(channel_id)
        idle_timer = self.idle_timers.get(channel_id)

        embed = discord.Embed(title="⏰ Auto-Disconnect Status", color=0xFF9900)

        if current_song or len(queue) > 0:
            embed.add_field(
                name="Status",
                value="🟢 Active - Music playing or queued",
                inline=False,
            )
            embed.add_field(
                name="Idle Timer",
                value="❌ No timer running",
                inline=False,
            )
        else:
            if idle_timer and not idle_timer.done():
                embed.add_field(
                    name="Status",
                    value="🟡 Idle - Timer running",
                    inline=False,
                )
                embed.add_field(
                    name="Idle Timer",
                    value="⏳ Will disconnect in ~5 minutes if no activity",
                    inline=False,
                )
            else:
                embed.add_field(
                    name="Status",
                    value="🔴 Idle - No timer (should start soon)",
                    inline=False,
                )

        embed.add_field(
            name="Auto-Disconnect Triggers",
            value="• Empty channel (immediate)\n• 5 minutes of inactivity",
            inline=False,
        )

        embed.set_footer(text="Timers reset when music plays or users join")
        await interaction.response.send_message(embed=embed)

    async def start_idle_timer(self, channel_id: int):
        """Start idle timer for a channel"""
        # Cancel existing timer if any
        self.cancel_idle_timer(channel_id)

        # Reset warning flag
        self.idle_warnings_sent[channel_id] = False

        async def idle_timeout():
            try:
                # Wait for timeout duration
                await asyncio.sleep(self.idle_timeout)

                # Double-check if still idle (no songs playing or queued)
                if (
                    self.now_playing.get(channel_id) is None
                    and len(self.get_queue(channel_id)) == 0
                ):
                    # Find voice client for this channel
                    voice_client = None
                    for vc in self.bot.voice_clients:
                        if vc.channel and vc.channel.id == channel_id:
                            voice_client = vc
                            break

                    if voice_client:
                        channel_name = voice_client.channel.name
                        guild = voice_client.guild

                        try:
                            # Disconnect from voice channel
                            await voice_client.disconnect()

                            # Find appropriate text channel to notify
                            notify_channel = await self.find_notification_channel(guild)

                            if notify_channel:
                                await notify_channel.send(
                                    f"🚪 Left **{channel_name}** due to 5 minutes of inactivity."
                                )
                        except Exception as e:
                            print(
                                f"Error during idle disconnect from {channel_name}: {e}"
                            )
                        finally:
                            # Clean up all state for this channel
                            self.clear_queue(channel_id)

            except asyncio.CancelledError:
                # Timer was cancelled, which is normal
                pass
            except Exception as e:
                print(f"Unexpected error in idle timer for channel {channel_id}: {e}")

        # Start new timer
        self.idle_timers[channel_id] = asyncio.create_task(idle_timeout())

    def cancel_idle_timer(self, channel_id: int):
        """Cancel idle timer for a channel"""
        if channel_id in self.idle_timers and self.idle_timers[channel_id]:
            if not self.idle_timers[channel_id].done():
                self.idle_timers[channel_id].cancel()
            self.idle_timers[channel_id] = None
        if channel_id in self.idle_warnings_sent:
            self.idle_warnings_sent[channel_id] = False

    async def find_notification_channel(self, guild):
        """Find an appropriate text channel to send notifications"""
        if not guild.text_channels:
            return None

        # Preferred channel names
        preferred_names = ["general", "music", "bot", "commands"]

        # First try to find a preferred channel
        for text_channel in guild.text_channels:
            if any(name in text_channel.name.lower() for name in preferred_names):
                if text_channel.permissions_for(guild.me).send_messages:
                    return text_channel

        # Fallback to first channel where bot can send messages
        for text_channel in guild.text_channels:
            if text_channel.permissions_for(guild.me).send_messages:
                return text_channel

        return None

    async def check_empty_channel(self, voice_client):
        """Check if bot is alone in voice channel and disconnect if so"""
        if not voice_client or not voice_client.channel:
            return

        # Count human members (exclude bots)
        human_members = [
            member for member in voice_client.channel.members if not member.bot
        ]

        if len(human_members) == 0:
            channel_id = voice_client.channel.id
            channel_name = voice_client.channel.name
            guild = voice_client.guild

            try:
                # Disconnect from voice channel
                await voice_client.disconnect()

                # Find appropriate text channel to notify
                notify_channel = await self.find_notification_channel(guild)

                if notify_channel:
                    await notify_channel.send(
                        f"🚪 Left **{channel_name}** because everyone left the voice channel."
                    )
            except Exception as e:
                print(f"Error during empty channel disconnect from {channel_name}: {e}")
            finally:
                # Clean up all state for this channel
                self.clear_queue(channel_id)

    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        """Handle voice state updates for auto-disconnect logic"""
        # Skip if it's the bot itself
        if member == self.bot.user:
            return

        # Check if someone left a voice channel the bot is in
        if before.channel and before.channel != after.channel:
            # Find if bot is in the channel they left
            for voice_client in self.bot.voice_clients:
                if voice_client.channel == before.channel:
                    await self.check_empty_channel(voice_client)
                    break


async def setup(bot: commands.Bot):
    await bot.add_cog(Music(bot))
