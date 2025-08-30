from typing import Dict, List

import discord
from discord import app_commands
from discord.ext import commands
from openai import AsyncOpenAI


class AIChatCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.openai = AsyncOpenAI(
            api_key="390831", base_url="https://capi.voids.top/v2"
        )
        self.features: Dict[int, str] = {}
        self.messages: Dict[int, List[Dict[str, str]]] = {}

    @app_commands.command(name="chara", description="キャラクターの特徴を設定します。")
    @app_commands.rename(feature="特徴")
    async def charaCommand(self, interaction: discord.Interaction, feature: str):
        self.features[interaction.user.id] = feature

        embed = discord.Embed(
            title="特徴を設定しました。",
            description=f"```{feature}```",
            color=discord.Color.green(),
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="reset", description="会話履歴をリセットします。")
    async def clearCommand(self, interaction: discord.Interaction):
        del self.messages[interaction.user.id]

        embed = discord.Embed(
            title="会話履歴をリセットしました。",
            color=discord.Color.green(),
        )
        await interaction.response.send_message(embed=embed)

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        inMentions = False
        for mention in message.mentions:
            if mention.id == self.bot.user.id:
                inMentions = True
                break

        if not inMentions and message.channel.type != discord.ChannelType.private:
            return

        if message.author.id == self.bot.user.id:
            return

        if message.author.id not in self.messages:
            self.messages[message.author.id] = []
            if message.author.id in self.features:
                self.messages[message.author.id].append(
                    {
                        "role": "system",
                        "content": "これはロールプレイです。あなたは↓に書いてある役になりきってください。\n\n"
                        + self.features[message.author.id],
                    }
                )
                del self.features[message.author.id]

        self.messages[message.author.id].append(
            {
                "role": "user",
                "content": message.clean_content.removeprefix(
                    f"@{self.bot.user.display_name}"
                ),
            }
        )

        async with message.channel.typing():
            completion = await self.openai.chat.completions.create(
                model="gemini-2.5-flash",
                messages=self.messages[message.author.id],
            )

            await message.reply(
                discord.utils.escape_mentions(completion.choices[0].message.content),
                allowed_mentions=discord.AllowedMentions.none(),
            )

        self.messages[message.author.id].append(
            {
                "role": "assistant",
                "content": completion.choices[0].message.content,
            }
        )


async def setup(bot: commands.Bot):
    await bot.add_cog(AIChatCog(bot))
