import discord
from discord.ext import commands, tasks


class PresenceCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.initialized = False

    @commands.Cog.listener()
    async def on_ready(self):
        if not self.initialized:
            self.presenceLoop.start()
            self.initialized = True

    @tasks.loop(seconds=20)
    async def presenceLoop(self):
        await self.bot.change_presence(
            activity=discord.Activity(
                name=f"{len(self.bot.guilds)} サーバー",
                type=discord.ActivityType.competing,
            )
        )


async def setup(bot: commands.Bot):
    await bot.add_cog(PresenceCog(bot))
