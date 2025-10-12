import discord
from discord.ext import commands


class MusicHelp:
    @staticmethod
    async def _send_response(
        ctx_or_interaction: commands.Context | discord.Interaction,
        is_slash: bool,
        embed: discord.Embed,
    ):
        if is_slash:
            if isinstance(ctx_or_interaction, discord.Interaction):
                await ctx_or_interaction.response.send_message(embed=embed)
        else:
            if isinstance(ctx_or_interaction, commands.Context):
                await ctx_or_interaction.send(embed=embed)

    @staticmethod
    async def show_main_help(
        ctx_or_interaction: commands.Context | discord.Interaction, is_slash: bool
    ):
        embed = discord.Embed(
            title="🎵 Music Bot Help",
            description="A comprehensive music bot with queue management, loop modes, and auto-disconnect features.",
            color=0x1DB954,
        )

        prefix = "/" if is_slash else "!"

        basic_commands = [
            f"`{prefix}play <song>` - Play a song or add to queue",
            f"`{prefix}pause` - Pause the current song",
            f"`{prefix}resume` - Resume paused song",
            f"`{prefix}skip` - Skip to the next song",
            f"`{prefix}stop` - Stop playing and clear queue",
        ]
        embed.add_field(
            name="🎮 Basic Controls", value="\n".join(basic_commands), inline=False
        )

        queue_commands = [
            f"`{prefix}queue` - Show the current queue",
            f"`{prefix}nowplaying` or `{prefix}np` - Show current song info",
            f"`{prefix}shuffle` - Randomize queue order",
            f"`{prefix}remove <pos>` - Remove song at position",
            f"`{prefix}clear` - Clear the entire queue",
        ]
        embed.add_field(
            name="📝 Queue Management",
            value="\n".join(queue_commands),
            inline=False,
        )

        voice_commands = [
            f"`{prefix}join` - Join your voice channel",
            f"`{prefix}leave` - Leave the voice channel",
        ]
        embed.add_field(
            name="🔊 Voice Controls", value="\n".join(voice_commands), inline=False
        )

        advanced_commands = [
            f"`{prefix}loop [mode]` - Set loop mode (off/one/all)",
            f"`{prefix}idle` - Check auto-disconnect status",
        ]
        embed.add_field(
            name="🔁 Advanced Features",
            value="\n".join(advanced_commands),
            inline=False,
        )

        examples = [
            f"`{prefix}play never gonna give you up` - Search and play",
            f"`{prefix}play https://youtube.com/watch?v=...` - Play from URL",
            f"`{prefix}loop all` - Loop entire queue",
            f"`{prefix}remove 2` - Remove 2nd song in queue",
        ]
        embed.add_field(
            name="💡 Usage Examples", value="\n".join(examples), inline=False
        )

        embed.add_field(
            name="ℹ️ Need More Help?",
            value=f"Use `{prefix}help <command>` for detailed information about a specific command.",
            inline=False,
        )

        embed.set_footer(
            text="Bot supports both prefix commands (!) and slash commands (/)"
        )

        await MusicHelp._send_response(ctx_or_interaction, is_slash, embed)

    @staticmethod
    async def show_command_help(
        ctx_or_interaction: commands.Context | discord.Interaction,
        command: str,
        is_slash: bool,
    ):
        command = command.lower()
        prefix = "/" if is_slash else "!"

        command_help = {
            "play": {
                "title": "🎵 Play Command",
                "description": "Play a song from YouTube or add it to the queue",
                "usage": f"`{prefix}play <search term or URL>`",
                "examples": [
                    f"`{prefix}play never gonna give you up`",
                    f"`{prefix}play https://youtube.com/watch?v=dQw4w9WgXcQ`",
                    f"`{prefix}play imagine dragons thunder`",
                ],
                "notes": [
                    "• Supports YouTube URLs and search terms",
                    "• If nothing is playing, starts immediately",
                    "• Otherwise, adds to queue",
                    "• Joins your voice channel automatically if not connected",
                ],
            },
            "pause": {
                "title": "⏸️ Pause Command",
                "description": "Pause the currently playing song",
                "usage": f"`{prefix}pause`",
                "examples": [f"`{prefix}pause`"],
                "notes": [
                    "• Only works when a song is playing",
                    "• Use resume to continue",
                ],
            },
            "resume": {
                "title": "▶️ Resume Command",
                "description": "Resume a paused song",
                "usage": f"`{prefix}resume`",
                "examples": [f"`{prefix}resume`"],
                "notes": ["• Only works when music is paused"],
            },
            "skip": {
                "title": "⏭️ Skip Command",
                "description": "Skip the current song and play the next in queue",
                "usage": f"`{prefix}skip`",
                "examples": [f"`{prefix}skip`"],
                "notes": [
                    "• Plays next song in queue",
                    "• Respects loop modes",
                    "• Shows what was skipped and what's playing next",
                ],
            },
            "stop": {
                "title": "⏹️ Stop Command",
                "description": "Stop playing music and clear the queue",
                "usage": f"`{prefix}stop`",
                "examples": [f"`{prefix}stop`"],
                "notes": [
                    "• Stops current song immediately",
                    "• Clears entire queue",
                    "• Resets loop mode to off",
                ],
            },
            "queue": {
                "title": "📝 Queue Command",
                "description": "Show the current music queue",
                "usage": f"`{prefix}queue`",
                "examples": [f"`{prefix}queue`"],
                "notes": [
                    "• Shows up to 10 upcoming songs",
                    "• Displays song titles, requesters, and durations",
                    "• Shows current loop mode",
                ],
            },
            "nowplaying": {
                "title": "🎵 Now Playing Command",
                "description": "Show information about the currently playing song",
                "usage": f"`{prefix}nowplaying` or `{prefix}np`",
                "examples": [f"`{prefix}nowplaying`", f"`{prefix}np`"],
                "notes": [
                    "• Shows song title and requester",
                    "• Displays duration if available",
                    "• Shows current loop mode",
                ],
            },
            "shuffle": {
                "title": "🔀 Shuffle Command",
                "description": "Randomize the order of songs in the queue",
                "usage": f"`{prefix}shuffle`",
                "examples": [f"`{prefix}shuffle`"],
                "notes": [
                    "• Doesn't affect currently playing song",
                    "• Needs at least 2 songs in queue",
                    "• Shows confirmation with queue size",
                ],
            },
            "remove": {
                "title": "🗑️ Remove Command",
                "description": "Remove a specific song from the queue",
                "usage": f"`{prefix}remove <position>`",
                "examples": [f"`{prefix}remove 1`", f"`{prefix}remove 5`"],
                "notes": [
                    "• Position starts from 1 (not 0)",
                    "• Shows which song was removed",
                    "• Use `queue` command to see positions",
                ],
            },
            "clear": {
                "title": "🧹 Clear Command",
                "description": "Clear all songs from the queue",
                "usage": f"`{prefix}clear`",
                "examples": [f"`{prefix}clear`"],
                "notes": [
                    "• Doesn't stop currently playing song",
                    "• Removes all queued songs",
                    "• Shows confirmation with number removed",
                ],
            },
            "loop": {
                "title": "🔁 Loop Command",
                "description": "Control loop mode for the music queue",
                "usage": f"`{prefix}loop [off/one/all]`",
                "examples": [
                    f"`{prefix}loop` - Show current mode",
                    f"`{prefix}loop off` - Turn off looping",
                    f"`{prefix}loop one` - Loop current song",
                    f"`{prefix}loop all` - Loop entire queue",
                ],
                "notes": [
                    "• `off`: Normal playback (default)",
                    "• `one`: Repeat current song indefinitely",
                    "• `all`: Replay queue when it ends",
                ],
            },
            "join": {
                "title": "📞 Join Command",
                "description": "Make the bot join your voice channel",
                "usage": f"`{prefix}join`",
                "examples": [f"`{prefix}join`"],
                "notes": [
                    "• You must be in a voice channel",
                    "• Bot will join your current voice channel",
                    "• Happens automatically when using play command",
                ],
            },
            "leave": {
                "title": "📞 Leave Command",
                "description": "Make the bot leave the voice channel",
                "usage": f"`{prefix}leave`",
                "examples": [f"`{prefix}leave`"],
                "notes": [
                    "• Stops any playing music",
                    "• Clears the queue",
                    "• Bot must be in a voice channel",
                ],
            },
            "idle": {
                "title": "💤 Idle Command",
                "description": "Check the auto-disconnect timer status",
                "usage": f"`{prefix}idle`",
                "examples": [f"`{prefix}idle`"],
                "notes": [
                    "• Shows if auto-disconnect is active",
                    "• Bot auto-disconnects after 5 minutes of inactivity",
                    "• Activity = playing music or having users in voice channel",
                ],
            },
        }

        if command not in command_help:
            embed = discord.Embed(
                title="❌ Command Not Found",
                description=f"No help available for command `{command}`",
                color=0xFF6B6B,
            )

            available = ", ".join([f"`{cmd}`" for cmd in sorted(command_help.keys())])
            embed.add_field(name="Available Commands", value=available, inline=False)

            embed.add_field(
                name="💡 Tip",
                value=f"Use `{prefix}help` to see the main help menu",
                inline=False,
            )
        else:
            help_data = command_help[command]
            embed = discord.Embed(
                title=help_data["title"],
                description=help_data["description"],
                color=0x1DB954,
            )

            embed.add_field(name="📝 Usage", value=help_data["usage"], inline=False)

            if help_data["examples"]:
                embed.add_field(
                    name="💡 Examples",
                    value="\n".join(help_data["examples"]),
                    inline=False,
                )

            if help_data["notes"]:
                embed.add_field(
                    name="📋 Notes",
                    value="\n".join(help_data["notes"]),
                    inline=False,
                )

        embed.set_footer(text=f"Use `{prefix}help` for the main help menu")

        await MusicHelp._send_response(ctx_or_interaction, is_slash, embed)
