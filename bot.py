import os
import discord
from anthropic import AsyncAnthropic

intents = discord.Intents.default()
intents.message_content = True  # لازم تفعّله بعد من موقع المطورين
client = discord.Client(intents=intents)
ai = AsyncAnthropic()  # يقرأ ANTHROPIC_API_KEY

history = {}  # آخر الرسائل لكل روم


@client.event
async def on_ready():
    print(f"شغال: {client.user}")


@client.event
async def on_message(message):
    # يرد بس إذا أحد سوى له منشن
    if message.author.bot or client.user not in message.mentions:
        return

    text = message.clean_content.replace(f"@{message.guild.me.display_name}" if message.guild else f"@{client.user.name}", "").strip()
    if not text:
        return

    msgs = history.get(message.channel.id, []) + [{"role": "user", "content": text}]
    try:
        async with message.channel.typing():
            res = await ai.messages.create(
                model="claude-haiku-5-5",
                max_tokens=1000,
                system="أنت مساعد ودود داخل سيرفر ديسكورد. ردودك قصيرة.",
                messages=msgs,
            )
        reply = "".join(b.text for b in res.content if b.type == "text")
        if not reply:
            raise ValueError("رد فاضي")
    except Exception as e:
        print(e)
        await message.reply("صار خطأ، جرب مرة ثانية.")
        return

    history[message.channel.id] = (msgs + [{"role": "assistant", "content": reply}])[-10:]
    # حد ديسكورد 2000 حرف للرسالة
    for i in range(0, len(reply), 2000):
        await message.channel.send(reply[i:i + 2000], allowed_mentions=discord.AllowedMentions.none())


client.run(os.environ["DISCORD_TOKEN"])
