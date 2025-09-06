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


@bot.command(name="join")
async def join_prefix(ctx):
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


@bot.tree.command(name="join", description="Join your voice channel")
async def join_slash(interaction: discord.Interaction):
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


@bot.command(name="leave")
async def leave_prefix(ctx):
    if not ctx.voice_client:
        await ctx.send("❌ I'm not connected to any voice channel!")
        return

    try:
        channel_name = ctx.voice_client.channel.name
        await ctx.voice_client.disconnect()
        await ctx.send(f"👋 Disconnected from {channel_name}!")
    except Exception as e:
        await ctx.send(f"❌ Failed to disconnect: {str(e)}")


@bot.tree.command(name="leave", description="Leave the current voice channel")
async def leave_slash(interaction: discord.Interaction):
    if not interaction.guild.voice_client:
        await interaction.response.send_message(
            "❌ I'm not connected to any voice channel!"
        )
        return

    try:
        channel_name = interaction.guild.voice_client.channel.name
        await interaction.guild.voice_client.disconnect()
        await interaction.response.send_message(f"👋 Disconnected from {channel_name}!")
    except Exception as e:
        await interaction.response.send_message(f"❌ Failed to disconnect: {str(e)}")


def get_user_voice_channel(user):
    if user.voice and user.voice.channel:
        return user.voice.channel
    return None


def is_bot_in_voice(guild):
    return guild.voice_client is not None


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
