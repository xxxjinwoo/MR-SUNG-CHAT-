#!/usr/bin/env python3
"""Main entry point for the Telegram Bug Bot"""

import asyncio
import logging
from src.bot import BugBot
from src.utils import setup_logging, load_config


async def main():
    """Main function"""
    # Load configuration
    config = load_config()
    
    # Setup logging
    setup_logging(config['LOG_LEVEL'])
    logger = logging.getLogger(__name__)
    
    try:
        logger.info("Starting Telegram Bug Bot...")
        
        # Initialize and run bot
        bot = BugBot(
            token=config['TELEGRAM_TOKEN'],
            db_path=config['DATABASE_PATH']
        )
        
        bot.setup()
        await bot.run()
        
    except Exception as e:
        logger.error(f"Bot error: {e}", exc_info=True)
        raise


if __name__ == '__main__':
    asyncio.run(main())