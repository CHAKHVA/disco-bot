from main import MusicBot

from .music_player.music import Music


async def setup(bot: MusicBot):
    await bot.add_cog(Music(bot))
