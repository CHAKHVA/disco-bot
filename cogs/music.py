import discord
from discord.ext import commands
from discord import app_commands
import yt_dlp

YDL_OPTIONS = {
    "format": "bestaudio/best",
    "noplaylist": True,
    "quiet": True,
    "default_search": "auto",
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
    async def play_prefix(self, ctx: commands.Context, *, url: str):
        if not ctx.author.voice:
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
                info = ydl.extract_info(url, download=False)

            URL = info["url"]

            ctx.voice_client.play(discord.FFmpegPCMAudio(URL, **FFMPEG_OPTIONS))
            await ctx.send(f"🎵 Now playing: {info['title']}")

        except Exception as e:
            await ctx.send(f"❌ Error playing song: {str(e)}")

    @app_commands.command(name="play", description="Play a song from YouTube")
    async def play_slash(self, interaction: discord.Interaction, url: str):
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
            with yt_dlp.YoutubeDL(YDL_OPTIONS) as ydl:
                info = ydl.extract_info(url, download=False)

            URL = info["url"]

            interaction.guild.voice_client.play(
                discord.FFmpegPCMAudio(URL, **FFMPEG_OPTIONS)
            )
            await interaction.response.send_message(f"🎵 Now playing: {info['title']}")

        except Exception as e:
            await interaction.response.send_message(f"❌ Error playing song: {str(e)}")


async def setup(bot: commands.Bot):
    await bot.add_cog(Music(bot))
