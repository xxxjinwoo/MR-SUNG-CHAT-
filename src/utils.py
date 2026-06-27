"""Utility functions"""

import logging
import os
from dotenv import load_dotenv


def setup_logging(log_level: str = "INFO"):
    """Setup logging configuration"""
    logging.basicConfig(
        level=getattr(logging, log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('logs/bot.log')
        ]
    )
    
    # Ensure logs directory exists
    os.makedirs('logs', exist_ok=True)


def load_config():
    """Load configuration from .env file"""
    load_dotenv()
    
    config = {
        'TELEGRAM_TOKEN': os.getenv('TELEGRAM_TOKEN'),
        'DATABASE_PATH': os.getenv('DATABASE_PATH', './data/bugs.db'),
        'LOG_LEVEL': os.getenv('LOG_LEVEL', 'INFO'),
        'ADMIN_USER_ID': os.getenv('ADMIN_USER_ID')
    }
    
    if not config['TELEGRAM_TOKEN']:
        raise ValueError("TELEGRAM_TOKEN is not set in .env file")
    
    return config