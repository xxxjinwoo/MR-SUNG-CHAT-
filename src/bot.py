"""Main bot initialization and configuration"""

import logging
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    filters
)
from src.database import BugDatabase
from src.handlers import BugBotHandlers, AWAITING_BUG_TITLE, AWAITING_BUG_DESCRIPTION

# Setup logging
logger = logging.getLogger(__name__)


class BugBot:
    """Main bot class"""
    
    def __init__(self, token: str, db_path: str = "data/bugs.db"):
        self.token = token
        self.db = BugDatabase(db_path)
        self.handlers = BugBotHandlers(self.db)
        self.app = None
    
    def setup(self) -> Application:
        """Setup the bot application"""
        self.app = Application.builder().token(self.token).build()
        
        # Create conversation handler for new bug creation
        new_bug_conversation = ConversationHandler(
            entry_points=[CommandHandler('new_bug', self.handlers.new_bug_start)],
            states={
                AWAITING_BUG_TITLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.handlers.new_bug_title)],
                AWAITING_BUG_DESCRIPTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.handlers.new_bug_description)],
            },
            fallbacks=[CommandHandler('cancel', self.handlers.cancel)],
        )
        
        # Add handlers
        self.app.add_handler(CommandHandler('start', self.handlers.start))
        self.app.add_handler(CommandHandler('help', self.handlers.help_command))
        self.app.add_handler(new_bug_conversation)
        self.app.add_handler(CommandHandler('list_bugs', self.handlers.list_bugs))
        self.app.add_handler(CommandHandler('open_bugs', self.handlers.open_bugs))
        self.app.add_handler(CommandHandler('bug_details', self.handlers.bug_details))
        self.app.add_handler(CommandHandler('update_status', self.handlers.update_status))
        self.app.add_handler(CommandHandler('close_bug', self.handlers.close_bug))
        
        logger.info("Bot setup completed")
        return self.app
    
    async def run(self):
        """Start the bot"""
        if not self.app:
            self.setup()
        
        logger.info("Bot is starting...")
        await self.app.initialize()
        await self.app.start()
        await self.app.updater.start_polling()
        logger.info("Bot is running. Press Ctrl+C to stop.")
    
    async def stop(self):
        """Stop the bot"""
        if self.app:
            await self.app.updater.stop()
            await self.app.stop()
            await self.app.shutdown()
            logger.info("Bot stopped")