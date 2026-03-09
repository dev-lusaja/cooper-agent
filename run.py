import os
import logging
from interface.discord import bot
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s %(message)s')
logger = logging.getLogger('Agent Runner')

if __name__ == '__main__':
    if not TOKEN:
        logger.error("DISCORD_TOKEN not found.")
    else:
        bot.run(TOKEN)