import os
import discord
import logging
from discord.ext import commands
from dotenv import load_dotenv
from application.agent import Agent

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s %(message)s')
logger = logging.getLogger('bot')

load_dotenv()
CHANNEL_ID = os.getenv('DISCORD_CHANNEL_ID')

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)
agent = Agent()

@bot.event
async def on_ready():
    logger.info(f'AI Agent logged in as {bot.user.name}')
    # Initialize agent (vector database synchronization)
    await agent.initialize()

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    is_dm = isinstance(message.channel, discord.DMChannel)
    
    # Keyword/Channel check
    content = message.content
    should_respond = False
    
    if is_dm:
        should_respond = True
    elif CHANNEL_ID and message.channel.id == int(CHANNEL_ID):
        bot_name = agent.get_name()
        if content.lower().startswith(bot_name.lower()):
            content = content[len(bot_name):].strip()
            should_respond = True
    
    if should_respond:
        async with message.channel.typing():
            response = await agent.process_agent_loop(message.channel.id, message.author.display_name, content)
            await message.channel.send(response)
    
    await bot.process_commands(message)

@bot.command()
async def model(ctx, name: str = None):
    return await ctx.send(await agent.set_model(name))

@bot.command()
async def clear(ctx):
    return await agent.memory_clear(ctx.channel.id)
