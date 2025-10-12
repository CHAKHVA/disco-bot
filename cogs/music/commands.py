import discord

from .help import MusicHelp
from .models import LoopMode
from .utils import format_duration, truncate_string


class MusicCommands:
    def __init__(self, player):
        self.player = player

    async def join_command(self, ctx_or_interaction, is_slash: bool):
        if is_slash:
            user = ctx_or_interaction.user
            guild = ctx_or_interaction.guild
        else:
            user = ctx_or_interaction.author
            guild = ctx_or_interaction.guild

        if not user.voice or not user.voice.channel:
            message = "❌ You need to be in a voice channel for me to join!"
            if is_slash:
                await ctx_or_interaction.response.send_message(message)
            else:
                await ctx_or_interaction.send(message)
            return

        voice_channel = user.voice.channel

        if guild.voice_client:
            if guild.voice_client.channel == voice_channel:
                message = f"✅ I'm already in **{voice_channel.name}**!"
            else:
                await guild.voice_client.move_to(voice_channel)
                message = f"🎵 Moved to **{voice_channel.name}**!"
        else:
            try:
                await voice_channel.connect()
                message = f"🎵 Joined **{voice_channel.name}**!"
            except Exception as e:
                message = f"❌ Failed to join voice channel: {str(e)}"

        if is_slash:
            await ctx_or_interaction.response.send_message(message)
        else:
            await ctx_or_interaction.send(message)

    async def leave_command(self, ctx_or_interaction, is_slash: bool):
        guild = ctx_or_interaction.guild

        if not guild.voice_client:
            message = "❌ I'm not connected to any voice channel!"
            if is_slash:
                await ctx_or_interaction.response.send_message(message)
            else:
                await ctx_or_interaction.send(message)
            return

        channel_name = guild.voice_client.channel.name
        channel_id = guild.voice_client.channel.id

        self.player.clear_queue(channel_id)
        await guild.voice_client.disconnect()

        message = f"👋 Left **{channel_name}** and cleared the queue!"

        if is_slash:
            await ctx_or_interaction.response.send_message(message)
        else:
            await ctx_or_interaction.send(message)

    async def play_command(
        self, ctx_or_interaction, search_or_url: str, is_slash: bool
    ):
        if is_slash:
            user = ctx_or_interaction.user
            guild = ctx_or_interaction.guild
        else:
            user = ctx_or_interaction.author
            guild = ctx_or_interaction.guild

        if not user.voice or not user.voice.channel:
            message = "❌ You need to be in a voice channel to use this command!"
            if is_slash:
                await ctx_or_interaction.response.send_message(message)
            else:
                await ctx_or_interaction.send(message)
            return

        voice_channel = user.voice.channel

        if not guild.voice_client:
            try:
                await voice_channel.connect()
            except Exception as e:
                message = f"❌ Failed to connect to voice channel: {str(e)}"
                if is_slash:
                    await ctx_or_interaction.response.send_message(message)
                else:
                    await ctx_or_interaction.send(message)
                return

        if is_slash:
            await ctx_or_interaction.response.defer()

        song = await self.player.extract_song_info(search_or_url, user)

        if not song:
            message = "❌ Could not find any results for your search. Please try a different query."
            if is_slash:
                await ctx_or_interaction.followup.send(message)
            else:
                await ctx_or_interaction.send(message)
            return

        success = await self.player.add_to_queue(song, guild.voice_client)

        if not success:
            message = "❌ Failed to play the song. Please try again."
            if is_slash:
                await ctx_or_interaction.followup.send(message)
            else:
                await ctx_or_interaction.send(message)
            return

        embed = discord.Embed(color=0x00FF00)

        duration_str = format_duration(song.duration) if song.duration else "Unknown"

        if (
            guild.voice_client.is_playing()
            and self.player.now_playing.get(guild.voice_client.channel.id) != song
        ):
            queue = self.player.get_queue(guild.voice_client.channel.id)
            embed.title = "📝 Added to Queue"
            embed.description = f"**{song.title}**\nDuration: {duration_str}\nRequested by: {user.mention}"
            embed.add_field(
                name="Position in Queue", value=str(len(queue)), inline=True
            )
        else:
            embed.title = "🎵 Now Playing"
            embed.description = f"**{song.title}**\nDuration: {duration_str}\nRequested by: {user.mention}"

        if is_slash:
            await ctx_or_interaction.followup.send(embed=embed)
        else:
            await ctx_or_interaction.send(embed=embed)

    async def pause_command(self, ctx_or_interaction, is_slash: bool):
        guild = ctx_or_interaction.guild

        if not guild.voice_client or not guild.voice_client.is_playing():
            message = "❌ Nothing is currently playing!"
            if is_slash:
                await ctx_or_interaction.response.send_message(message)
            else:
                await ctx_or_interaction.send(message)
            return

        guild.voice_client.pause()

        current_song = self.player.now_playing.get(guild.voice_client.channel.id)
        song_title = current_song.title if current_song else "Unknown"

        embed = discord.Embed(
            title="⏸️ Paused", description=f"Paused **{song_title}**", color=0xFFFF00
        )

        if is_slash:
            await ctx_or_interaction.response.send_message(embed=embed)
        else:
            await ctx_or_interaction.send(embed=embed)

    async def resume_command(self, ctx_or_interaction, is_slash: bool):
        guild = ctx_or_interaction.guild

        if not guild.voice_client or not guild.voice_client.is_paused():
            message = "❌ Nothing is currently paused!"
            if is_slash:
                await ctx_or_interaction.response.send_message(message)
            else:
                await ctx_or_interaction.send(message)
            return

        guild.voice_client.resume()

        current_song = self.player.now_playing.get(guild.voice_client.channel.id)
        song_title = current_song.title if current_song else "Unknown"

        embed = discord.Embed(
            title="▶️ Resumed", description=f"Resumed **{song_title}**", color=0x00FF00
        )

        if is_slash:
            await ctx_or_interaction.response.send_message(embed=embed)
        else:
            await ctx_or_interaction.send(embed=embed)

    async def stop_command(self, ctx_or_interaction, is_slash: bool):
        guild = ctx_or_interaction.guild

        if not guild.voice_client:
            message = "❌ I'm not connected to any voice channel!"
            if is_slash:
                await ctx_or_interaction.response.send_message(message)
            else:
                await ctx_or_interaction.send(message)
            return

        channel_id = guild.voice_client.channel.id

        guild.voice_client.stop()
        self.player.clear_queue(channel_id)

        embed = discord.Embed(
            title="⏹️ Stopped",
            description="Stopped playing and cleared the queue!",
            color=0xFF6B6B,
        )

        if is_slash:
            await ctx_or_interaction.response.send_message(embed=embed)
        else:
            await ctx_or_interaction.send(embed=embed)

    async def queue_command(self, ctx_or_interaction, is_slash: bool):
        guild = ctx_or_interaction.guild

        if not guild.voice_client:
            message = "❌ I'm not connected to any voice channel!"
            if is_slash:
                await ctx_or_interaction.response.send_message(message)
            else:
                await ctx_or_interaction.send(message)
            return

        channel_id = guild.voice_client.channel.id
        queue = self.player.get_queue(channel_id)
        current_song = self.player.now_playing.get(channel_id)

        if not current_song and not queue:
            message = "📝 The queue is empty!"
            if is_slash:
                await ctx_or_interaction.response.send_message(message)
            else:
                await ctx_or_interaction.send(message)
            return

        embed = discord.Embed(title="🎵 Music Queue", color=0x00FF00)

        loop_mode = self.player.loop_modes.get(channel_id, LoopMode.OFF)
        loop_icons = {LoopMode.OFF: "➡️", LoopMode.ONE: "🔂", LoopMode.ALL: "🔁"}
        embed.add_field(
            name="Loop Mode",
            value=f"{loop_icons[loop_mode]} {loop_mode.value.title()}",
            inline=True,
        )

        if current_song:
            duration_str = format_duration(current_song.duration)
            embed.add_field(
                name="🎵 Now Playing",
                value=f"**{truncate_string(current_song.title, 40)}**\n⏱️ {duration_str}\n👤 {current_song.requester.mention}",
                inline=False,
            )

        if queue:
            queue_text = ""
            for i, song in enumerate(list(queue)[:10], 1):
                duration_str = format_duration(song.duration)
                queue_text += f"`{i}.` **{truncate_string(song.title, 35)}**\n⏱️ {duration_str} | 👤 {song.requester.mention}\n"

            embed.add_field(
                name=f"📝 Up Next ({len(queue)} songs)",
                value=queue_text if queue_text else "Queue is empty",
                inline=False,
            )

            if len(queue) > 10:
                embed.add_field(
                    name="", value=f"... and {len(queue) - 10} more songs", inline=False
                )

        if is_slash:
            await ctx_or_interaction.response.send_message(embed=embed)
        else:
            await ctx_or_interaction.send(embed=embed)

    async def skip_command(self, ctx_or_interaction, is_slash: bool):
        guild = ctx_or_interaction.guild

        if not guild.voice_client or not guild.voice_client.is_playing():
            message = "❌ Nothing is currently playing!"
            if is_slash:
                await ctx_or_interaction.response.send_message(message)
            else:
                await ctx_or_interaction.send(message)
            return

        current_song = self.player.now_playing.get(guild.voice_client.channel.id)
        current_title = current_song.title if current_song else "Unknown"

        guild.voice_client.stop()

        embed = discord.Embed(
            title="⏭️ Skipped",
            description=f"Skipped **{truncate_string(current_title, 40)}**",
            color=0x00FF00,
        )

        if is_slash:
            await ctx_or_interaction.response.send_message(embed=embed)
        else:
            await ctx_or_interaction.send(embed=embed)

    async def nowplaying_command(self, ctx_or_interaction, is_slash: bool):
        guild = ctx_or_interaction.guild

        if not guild.voice_client:
            message = "❌ I'm not connected to any voice channel!"
            if is_slash:
                await ctx_or_interaction.response.send_message(message)
            else:
                await ctx_or_interaction.send(message)
            return

        channel_id = guild.voice_client.channel.id
        current_song = self.player.now_playing.get(channel_id)

        if not current_song:
            message = "❌ Nothing is currently playing!"
            if is_slash:
                await ctx_or_interaction.response.send_message(message)
            else:
                await ctx_or_interaction.send(message)
            return

        # Determine status
        if guild.voice_client.is_paused():
            status = "⏸️ Paused"
            color = 0xFFFF00
        elif guild.voice_client.is_playing():
            status = "🎵 Now Playing"
            color = 0x00FF00
        else:
            status = "⏹️ Stopped"
            color = 0xFF6B6B

        embed = discord.Embed(title=status, color=color)

        duration_str = format_duration(current_song.duration)

        embed.add_field(name="Song", value=f"**{current_song.title}**", inline=False)

        embed.add_field(name="Duration", value=duration_str, inline=True)

        embed.add_field(
            name="Requested by", value=current_song.requester.mention, inline=True
        )

        # Show loop mode
        loop_mode = self.player.loop_modes.get(channel_id, LoopMode.OFF)
        loop_icons = {LoopMode.OFF: "➡️", LoopMode.ONE: "🔂", LoopMode.ALL: "🔁"}
        embed.add_field(
            name="Loop Mode",
            value=f"{loop_icons[loop_mode]} {loop_mode.value.title()}",
            inline=True,
        )

        if is_slash:
            await ctx_or_interaction.response.send_message(embed=embed)
        else:
            await ctx_or_interaction.send(embed=embed)

    async def shuffle_command(self, ctx_or_interaction, is_slash: bool):
        guild = ctx_or_interaction.guild

        if not guild.voice_client:
            message = "❌ I'm not connected to any voice channel!"
            if is_slash:
                await ctx_or_interaction.response.send_message(message)
            else:
                await ctx_or_interaction.send(message)
            return

        channel_id = guild.voice_client.channel.id
        queue = self.player.get_queue(channel_id)

        if len(queue) < 2:
            message = "❌ Need at least 2 songs in queue to shuffle!"
            if is_slash:
                await ctx_or_interaction.response.send_message(message)
            else:
                await ctx_or_interaction.send(message)
            return

        self.player.shuffle_queue(channel_id)

        embed = discord.Embed(
            title="🔀 Queue Shuffled",
            description=f"Randomized {len(queue)} songs in the queue!",
            color=0x00FF00,
        )

        if is_slash:
            await ctx_or_interaction.response.send_message(embed=embed)
        else:
            await ctx_or_interaction.send(embed=embed)

    async def remove_command(self, ctx_or_interaction, position: int, is_slash: bool):
        guild = ctx_or_interaction.guild

        if not guild.voice_client:
            message = "❌ I'm not connected to any voice channel!"
            if is_slash:
                await ctx_or_interaction.response.send_message(message)
            else:
                await ctx_or_interaction.send(message)
            return

        channel_id = guild.voice_client.channel.id
        removed_song = self.player.remove_from_queue(channel_id, position)

        if not removed_song:
            queue = self.player.get_queue(channel_id)
            message = f"❌ Invalid position! Queue has {len(queue)} songs."
            if is_slash:
                await ctx_or_interaction.response.send_message(message)
            else:
                await ctx_or_interaction.send(message)
            return

        embed = discord.Embed(
            title="🗑️ Song Removed",
            description=f"Removed **{truncate_string(removed_song.title, 40)}** from position {position}",
            color=0xFF6B6B,
        )

        if is_slash:
            await ctx_or_interaction.response.send_message(embed=embed)
        else:
            await ctx_or_interaction.send(embed=embed)

    async def clear_command(self, ctx_or_interaction, is_slash: bool):
        guild = ctx_or_interaction.guild

        if not guild.voice_client:
            message = "❌ I'm not connected to any voice channel!"
            if is_slash:
                await ctx_or_interaction.response.send_message(message)
            else:
                await ctx_or_interaction.send(message)
            return

        channel_id = guild.voice_client.channel.id
        queue = self.player.get_queue(channel_id)
        queue_size = len(queue)

        if queue_size == 0:
            message = "❌ The queue is already empty!"
            if is_slash:
                await ctx_or_interaction.response.send_message(message)
            else:
                await ctx_or_interaction.send(message)
            return

        queue.clear()

        embed = discord.Embed(
            title="🧹 Queue Cleared",
            description=f"Removed {queue_size} songs from the queue!",
            color=0xFF6B6B,
        )

        if is_slash:
            await ctx_or_interaction.response.send_message(embed=embed)
        else:
            await ctx_or_interaction.send(embed=embed)

    async def loop_command(
        self, ctx_or_interaction, mode: str | None = None, is_slash: bool = False
    ):
        guild = ctx_or_interaction.guild

        if not guild.voice_client:
            message = "❌ I'm not connected to any voice channel!"
            if is_slash:
                await ctx_or_interaction.response.send_message(message)
            else:
                await ctx_or_interaction.send(message)
            return

        channel_id = guild.voice_client.channel.id
        current_mode = self.player.loop_modes.get(channel_id, LoopMode.OFF)

        if mode is None:
            loop_icons = {LoopMode.OFF: "➡️", LoopMode.ONE: "🔂", LoopMode.ALL: "🔁"}
            embed = discord.Embed(
                title="🔁 Current Loop Mode",
                description=f"{loop_icons[current_mode]} **{current_mode.value.title()}**",
                color=0x00FF00,
            )

            embed.add_field(
                name="Available Modes",
                value="• `off` - Normal playback\n• `one` - Repeat current song\n• `all` - Repeat entire queue",
                inline=False,
            )
        else:
            mode = mode.lower()
            mode_mapping = {
                "off": LoopMode.OFF,
                "one": LoopMode.ONE,
                "all": LoopMode.ALL,
            }

            if mode not in mode_mapping:
                message = "❌ Invalid loop mode! Use: `off`, `one`, or `all`"
                if is_slash:
                    await ctx_or_interaction.response.send_message(message)
                else:
                    await ctx_or_interaction.send(message)
                return

            new_mode = mode_mapping[mode]
            self.player.loop_modes[channel_id] = new_mode

            loop_icons = {LoopMode.OFF: "➡️", LoopMode.ONE: "🔂", LoopMode.ALL: "🔁"}
            embed = discord.Embed(
                title="🔁 Loop Mode Changed",
                description=f"Set to {loop_icons[new_mode]} **{new_mode.value.title()}**",
                color=0x00FF00,
            )

        if is_slash:
            await ctx_or_interaction.response.send_message(embed=embed)
        else:
            await ctx_or_interaction.send(embed=embed)

    async def idle_command(self, ctx_or_interaction, is_slash: bool):
        guild = ctx_or_interaction.guild

        if not guild.voice_client:
            message = "❌ I'm not connected to any voice channel!"
            if is_slash:
                await ctx_or_interaction.response.send_message(message)
            else:
                await ctx_or_interaction.send(message)
            return

        channel_id = guild.voice_client.channel.id
        idle_timer = self.player.idle_timers.get(channel_id)

        embed = discord.Embed(title="💤 Auto-Disconnect Status", color=0x00FF00)

        if idle_timer and not idle_timer.done():
            embed.description = "⏲️ **Auto-disconnect timer is active**"
            embed.add_field(
                name="Timeout",
                value=f"{self.player.idle_timeout // 60} minutes of inactivity",
                inline=True,
            )
        else:
            if guild.voice_client.is_playing() or guild.voice_client.is_paused():
                embed.description = "🎵 **Timer inactive** - Currently playing music"
            else:
                human_members = [
                    member
                    for member in guild.voice_client.channel.members
                    if not member.bot
                ]
                if human_members:
                    embed.description = (
                        "👥 **Timer inactive** - Users present in voice channel"
                    )
                else:
                    embed.description = (
                        "⏲️ **Timer should be active** - No activity detected"
                    )

        embed.add_field(
            name="Info",
            value=f"Bot automatically disconnects after {self.player.idle_timeout // 60} minutes of inactivity",
            inline=False,
        )

        if is_slash:
            await ctx_or_interaction.response.send_message(embed=embed)
        else:
            await ctx_or_interaction.send(embed=embed)

    async def help_command(
        self, ctx_or_interaction, command: str | None = None, is_slash: bool = False
    ):
        if command:
            await MusicHelp.show_command_help(ctx_or_interaction, command, is_slash)
        else:
            await MusicHelp.show_main_help(ctx_or_interaction, is_slash)
