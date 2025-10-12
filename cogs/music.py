import re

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


class Music(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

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
                if not URL:
                    await ctx.send("❌ Could not find a playable URL.")
                    return

                if ctx.voice_client:
                    ctx.voice_client.play(discord.FFmpegPCMAudio(URL, **FFMPEG_OPTIONS))
                    await ctx.send(f"🎵 Now playing: {info.get('title')}")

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
                if not URL:
                    await interaction.followup.send("❌ Could not find a playable URL.")
                    return

                if interaction.guild.voice_client:
                    interaction.guild.voice_client.play(
                        discord.FFmpegPCMAudio(URL, **FFMPEG_OPTIONS)
                    )
                    await interaction.followup.send(
                        f"🎵 Now playing: {info.get('title')}"
                    )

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

        ctx.voice_client.stop()
        await ctx.send("⏹️ Audio stopped!")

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

        interaction.guild.voice_client.stop()
        await interaction.response.send_message("⏹️ Audio stopped!")


async def setup(bot: commands.Bot):
    await bot.add_cog(Music(bot))
