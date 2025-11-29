import logging
import sys
from config import Config
from bot import Bot

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

def main():
    try:
        Config.validate()
    except ValueError as e:
        logging.error(str(e))
        sys.exit(1)

    bot = Bot()
    
    if len(sys.argv) > 1 and sys.argv[1] == "--once":
        bot.run_once()
    else:
        bot.run_forever()

if __name__ == "__main__":
    main()
