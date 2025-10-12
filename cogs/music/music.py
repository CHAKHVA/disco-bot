import discord
from discord import app_commands
from discord.ext import commands

from .commands import MusicCommands
from .player import MusicPlayer


class Music(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.player = MusicPlayer(bot)
        self.commands = MusicCommands(self.player)

    @commands.command(name="join", help="Join your voice channel")
    async def join_prefix(self, ctx: commands.Context):
        await self.commands.join_command(ctx, is_slash=False)

    @app_commands.command(name="join", description="Join your voice channel")
    async def join_slash(self, interaction: discord.Interaction):
        await self.commands.join_command(interaction, is_slash=True)

    @commands.command(name="leave", help="Leave the voice channel")
    async def leave_prefix(self, ctx: commands.Context):
        await self.commands.leave_command(ctx, is_slash=False)

    @app_commands.command(name="leave", description="Leave the voice channel")
    async def leave_slash(self, interaction: discord.Interaction):
        await self.commands.leave_command(interaction, is_slash=True)

    @commands.command(name="play", help="Play a song from YouTube")
    async def play_prefix(self, ctx: commands.Context, *, search_or_url: str):
        await self.commands.play_command(ctx, search_or_url, is_slash=False)

    @app_commands.command(name="play", description="Play a song from YouTube")
    @app_commands.describe(search_or_url="Song name to search for or YouTube URL")
    async def play_slash(self, interaction: discord.Interaction, search_or_url: str):
        await self.commands.play_command(interaction, search_or_url, is_slash=True)

    @commands.command(name="pause", help="Pause the current song")
    async def pause_prefix(self, ctx: commands.Context):
        await self.commands.pause_command(ctx, is_slash=False)

    @app_commands.command(name="pause", description="Pause the current song")
    async def pause_slash(self, interaction: discord.Interaction):
        await self.commands.pause_command(interaction, is_slash=True)

    @commands.command(name="resume", help="Resume the paused song")
    async def resume_prefix(self, ctx: commands.Context):
        await self.commands.resume_command(ctx, is_slash=False)

    @app_commands.command(name="resume", description="Resume the paused song")
    async def resume_slash(self, interaction: discord.Interaction):
        await self.commands.resume_command(interaction, is_slash=True)

    @commands.command(name="stop", help="Stop playing and clear queue")
    async def stop_prefix(self, ctx: commands.Context):
        await self.commands.stop_command(ctx, is_slash=False)

    @app_commands.command(name="stop", description="Stop playing and clear queue")
    async def stop_slash(self, interaction: discord.Interaction):
        await self.commands.stop_command(interaction, is_slash=True)

    @commands.command(name="queue", help="Show the current music queue")
    async def queue_prefix(self, ctx: commands.Context):
        await self.commands.queue_command(ctx, is_slash=False)

    @app_commands.command(name="queue", description="Show the current music queue")
    async def queue_slash(self, interaction: discord.Interaction):
        await self.commands.queue_command(interaction, is_slash=True)

    @commands.command(name="skip", help="Skip the current song")
    async def skip_prefix(self, ctx: commands.Context):
        await self.commands.skip_command(ctx, is_slash=False)

    @app_commands.command(name="skip", description="Skip the current song")
    async def skip_slash(self, interaction: discord.Interaction):
        await self.commands.skip_command(interaction, is_slash=True)

    @commands.command(
        name="nowplaying", aliases=["np"], help="Show the currently playing song"
    )
    async def nowplaying_prefix(self, ctx: commands.Context):
        await self.commands.nowplaying_command(ctx, is_slash=False)

    @app_commands.command(
        name="nowplaying", description="Show the currently playing song"
    )
    async def nowplaying_slash(self, interaction: discord.Interaction):
        await self.commands.nowplaying_command(interaction, is_slash=True)

    @commands.command(name="shuffle", help="Shuffle the queue")
    async def shuffle_prefix(self, ctx: commands.Context):
        await self.commands.shuffle_command(ctx, is_slash=False)

    @app_commands.command(name="shuffle", description="Shuffle the queue")
    async def shuffle_slash(self, interaction: discord.Interaction):
        await self.commands.shuffle_command(interaction, is_slash=True)

    @commands.command(name="remove", help="Remove a song from the queue")
    async def remove_prefix(self, ctx: commands.Context, position: int):
        await self.commands.remove_command(ctx, position, is_slash=False)

    @app_commands.command(name="remove", description="Remove a song from the queue")
    @app_commands.describe(position="Position of the song to remove (starting from 1)")
    async def remove_slash(self, interaction: discord.Interaction, position: int):
        await self.commands.remove_command(interaction, position, is_slash=True)

    @commands.command(name="clear", help="Clear the entire queue")
    async def clear_prefix(self, ctx: commands.Context):
        await self.commands.clear_command(ctx, is_slash=False)

    @app_commands.command(name="clear", description="Clear the entire queue")
    async def clear_slash(self, interaction: discord.Interaction):
        await self.commands.clear_command(interaction, is_slash=True)

    @commands.command(name="loop", help="Set loop mode (off/one/all)")
    async def loop_prefix(self, ctx: commands.Context, mode: str | None = None):
        await self.commands.loop_command(ctx, mode, is_slash=False)

    @app_commands.command(name="loop", description="Set loop mode")
    @app_commands.describe(mode="Loop mode: off, one, or all")
    @app_commands.choices(
        mode=[
            app_commands.Choice(name="Off", value="off"),
            app_commands.Choice(name="One Song", value="one"),
            app_commands.Choice(name="All Songs", value="all"),
        ]
    )
    async def loop_slash(
        self,
        interaction: discord.Interaction,
        mode: app_commands.Choice[str] | None = None,
    ):
        mode_value = mode.value if mode else None
        await self.commands.loop_command(interaction, mode_value, is_slash=True)

    @commands.command(name="idle", help="Check auto-disconnect status")
    async def idle_prefix(self, ctx: commands.Context):
        await self.commands.idle_command(ctx, is_slash=False)

    @app_commands.command(name="idle", description="Check auto-disconnect status")
    async def idle_slash(self, interaction: discord.Interaction):
        await self.commands.idle_command(interaction, is_slash=True)

    @commands.command(name="help", help="Show music bot help")
    async def help_prefix(self, ctx: commands.Context, command: str | None = None):
        await self.commands.help_command(ctx, command, is_slash=False)

    @app_commands.command(name="help", description="Show music bot help")
    @app_commands.describe(command="Specific command to get help for")
    async def help_slash(
        self, interaction: discord.Interaction, command: str | None = None
    ):
        await self.commands.help_command(interaction, command, is_slash=True)

    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        if member == self.bot.user:
            return

        if before.channel and self.bot.voice_clients:
            for voice_client in self.bot.voice_clients:
                if voice_client.channel == before.channel and isinstance(
                    voice_client, discord.VoiceClient
                ):
                    await self.player.check_empty_channel(voice_client)
                    break


async def setup(bot):
    await bot.add_cog(Music(bot))
