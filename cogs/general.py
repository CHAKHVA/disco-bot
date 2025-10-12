import discord
from discord import app_commands
from discord.ext import commands

from main import MusicBot


class General(commands.Cog):
    def __init__(self, bot: MusicBot):
        self.bot = bot

    @commands.command(name="ping")
    async def ping_prefix(self, ctx: commands.Context):
        latency = round(self.bot.latency * 1000)
        await ctx.send(f"🏓 Pong! Latency: {latency}ms")

    @app_commands.command(name="ping", description="Show bot latency")
    async def ping_slash(self, interaction: discord.Interaction):
        latency = round(self.bot.latency * 1000)
        await interaction.response.send_message(f"🏓 Pong! Latency: {latency}ms")

    @commands.command(name="about")
    async def about_prefix(self, ctx: commands.Context):
        embed = discord.Embed(
            title=f"About {self.bot.BOT_NAME}",
            description="A Python-based Discord music bot for playing YouTube music!",
            color=discord.Color.blue(),
        )
        embed.add_field(name="Version", value=self.bot.BOT_VERSION, inline=True)
        embed.add_field(name="Developer", value=self.bot.BOT_DEVELOPER, inline=True)
        embed.add_field(name="Language", value="Python", inline=True)
        embed.add_field(name="Library", value="discord.py", inline=True)
        embed.add_field(name="Prefix", value=self.bot.BOT_PREFIX, inline=True)
        embed.add_field(name="Servers", value=len(self.bot.guilds), inline=True)
        await ctx.send(embed=embed)

    @app_commands.command(name="about", description="Show bot information")
    async def about_slash(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title=f"About {self.bot.BOT_NAME}",
            description="A Python-based Discord music bot for playing YouTube music!",
            color=discord.Color.blue(),
        )
        embed.add_field(name="Version", value=self.bot.BOT_VERSION, inline=True)
        embed.add_field(name="Developer", value=self.bot.BOT_DEVELOPER, inline=True)
        embed.add_field(name="Language", value="Python", inline=True)
        embed.add_field(name="Library", value="discord.py", inline=True)
        embed.add_field(name="Prefix", value=self.bot.BOT_PREFIX, inline=True)
        embed.add_field(name="Servers", value=len(self.bot.guilds), inline=True)
        await interaction.response.send_message(embed=embed)


async def setup(bot: MusicBot):
    await bot.add_cog(General(bot))
