import os

import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")

if not DISCORD_TOKEN:
    raise ValueError("DISCORD_TOKEN environment variable not set")

BOT_PREFIX = "!"
BOT_NAME = "Disco Bot"
BOT_VERSION = "1.0.0"
BOT_DEVELOPER = "Aleksandre Chakhvashvili"

intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True


class MusicBot(commands.Bot):
    def __init__(self):
        super().__init__(
            command_prefix=BOT_PREFIX,
            intents=intents,
            help_command=None,
        )

    async def setup_hook(self):
        try:
            synced = await self.tree.sync()
            print(f"Synced {len(synced)} slash command(s)")
        except Exception as e:
            print(f"Failed to sync slash commands: {e}")


bot = MusicBot()


@bot.event
async def on_ready():
    print(f"\n🎵 {BOT_NAME} v{BOT_VERSION} is now online!")
    print(f"Bot: {bot.user.name} (ID: {bot.user.id})")
    print(f"Connected to {len(bot.guilds)} server(s)")
    print(f"Prefix: {BOT_PREFIX}")
    print("-" * 40)


@bot.command(name="ping")
async def ping_prefix(ctx):
    latency = round(bot.latency * 1000)
    await ctx.send(f"🏓 Pong! Latency: {latency}ms")


@bot.tree.command(name="ping", description="Show bot latency")
async def ping_slash(interaction: discord.Interaction):
    latency = round(bot.latency * 1000)
    await interaction.response.send_message(f"🏓 Pong! Latency: {latency}ms")


@bot.command(name="about")
async def about_prefix(ctx):
    embed = discord.Embed(
        title=f"About {BOT_NAME}",
        description="A Python-based Discord music bot for playing YouTube music!",
        color=discord.Color.blue(),
    )
    embed.add_field(name="Version", value=BOT_VERSION, inline=True)
    embed.add_field(name="Developer", value=BOT_DEVELOPER, inline=True)
    embed.add_field(name="Language", value="Python", inline=True)
    embed.add_field(name="Library", value="discord.py", inline=True)
    embed.add_field(name="Prefix", value=BOT_PREFIX, inline=True)
    embed.add_field(name="Servers", value=len(bot.guilds), inline=True)

    await ctx.send(embed=embed)


@bot.tree.command(name="about", description="Show bot information")
async def about_slash(interaction: discord.Interaction):
    embed = discord.Embed(
        title=f"About {BOT_NAME}",
        description="A Python-based Discord music bot for playing YouTube music!",
        color=discord.Color.blue(),
    )
    embed.add_field(name="Version", value=BOT_VERSION, inline=True)
    embed.add_field(name="Developer", value=BOT_DEVELOPER, inline=True)
    embed.add_field(name="Language", value="Python", inline=True)
    embed.add_field(name="Library", value="discord.py", inline=True)
    embed.add_field(name="Prefix", value=BOT_PREFIX, inline=True)
    embed.add_field(name="Servers", value=len(bot.guilds), inline=True)

    await interaction.response.send_message(embed=embed)


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        await ctx.send(
            f"❌ Command not found. Use `{BOT_PREFIX}help` for available commands."
        )
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(
            f"❌ Missing required argument. Use `{BOT_PREFIX}help <command>` for usage info."
        )
    else:
        print(f"Error in command {ctx.command}: {error}")
        await ctx.send("❌ An error occurred while processing the command.")


if __name__ == "__main__":
    try:
        bot.run(DISCORD_TOKEN)
    except discord.LoginFailure:
        print("❌ Invalid bot token. Please check your .env file.")
    except Exception as e:
        print(f"❌ An error occurred: {e}")
