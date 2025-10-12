import os
import discord
from discord.ext import commands
from dotenv import load_dotenv
import platform

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")

if not DISCORD_TOKEN:
    raise ValueError("DISCORD_TOKEN environment variable not set")

BOT_PREFIX = "!"
BOT_NAME = "Disco Bot"
BOT_VERSION = "1.0.0"
BOT_DEVELOPER = "Aleksandre Chakhvashvili"

if not discord.opus.is_loaded():
    try:
        system = platform.system()
        if system == "Darwin":
            discord.opus.load_opus("/opt/homebrew/lib/libopus.0.dylib")
        elif system == "Linux":
            try:
                discord.opus.load_opus("libopus.so.0")
            except discord.opus.OpusNotLoaded:
                discord.opus.load_opus("/usr/lib/x86_64-linux-gnu/libopus.so.0")
    except discord.opus.OpusNotLoaded:
        print(
            "Opus library could not be loaded. Voice functionality will not be available."
        )
        print(
            "Please make sure the opus library is installed and in your system's PATH."
        )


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
        self.BOT_NAME = BOT_NAME
        self.BOT_VERSION = BOT_VERSION
        self.BOT_DEVELOPER = BOT_DEVELOPER
        self.BOT_PREFIX = BOT_PREFIX

    async def setup_hook(self):
        for filename in os.listdir("./cogs"):
            if filename.endswith(".py"):
                await self.load_extension(f"cogs.{filename[:-3]}")
        try:
            synced = await self.tree.sync()
            print(f"Synced {len(synced)} slash command(s)")
        except Exception as e:
            print(f"Failed to sync slash commands: {e}")


bot = MusicBot()


@bot.event
async def on_ready():
    if bot.user:
        print(f"\n🎵 {BOT_NAME} v{BOT_VERSION} is now online!")
        print(f"Bot: {bot.user.name} (ID: {bot.user.id})")
        print(f"Connected to {len(bot.guilds)} server(s)")
        print(f"Prefix: {BOT_PREFIX}")
        print("-" * 40)


@bot.event
async def on_command_error(ctx: commands.Context, error: commands.CommandError):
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
        print(f"❌ An error occurred: {e}")
