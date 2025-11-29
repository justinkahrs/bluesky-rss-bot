import time
import json
import logging
import os
from datetime import datetime
from config import Config
from rss_monitor import RSSMonitor
from bluesky_client import BlueskyClient
from llm_handler import LLMHandler
from scraper import Scraper

logger = logging.getLogger(__name__)

class Bot:
    def __init__(self):
        self.rss_monitor = RSSMonitor(Config.RSS_FEED_URL)
        self.bsky_client = BlueskyClient(Config.BLUESKY_HANDLE, Config.BLUESKY_PASSWORD)
        self.llm_handler = LLMHandler()
        self.scraper = Scraper()
        self.state_file = Config.DB_PATH
        self.state = self.load_state()

    def load_state(self):
        if os.path.exists(self.state_file):
            try:
                with open(self.state_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Failed to load state: {e}")
        return {"last_processed_id": None, "last_processed_time": 0}

    def save_state(self):
        try:
            with open(self.state_file, 'w') as f:
                json.dump(self.state, f)
        except Exception as e:
            logger.error(f"Failed to save state: {e}")

    def run_once(self):
        logger.info("Running bot check...")
        
        # 1. Check RSS Feed
        new_entries = self.rss_monitor.get_new_entries(
            self.state.get("last_processed_id"),
            self.state.get("last_processed_time")
        )

        if not new_entries:
            logger.info("No new entries found.")
            return

        logger.info(f"Found {len(new_entries)} new entries.")

        for entry in new_entries:
            title = entry.get('title', 'No Title')
            link = entry.get('link', '')
            
            # Scrape content if enabled
            article_content = None
            if Config.SCRAPE_ARTICLE_CONTENT:
                article_content = self.scraper.scrape_text(link)

            # Generate opinionated text
            commentary = self.llm_handler.generate_commentary(title, link, Config.BOT_PERSONA, content=article_content)
            
            post_text = f"{commentary}\n\n{link}"
            
            if Config.DRY_RUN:
                logger.info(f"[DRY RUN] Would post: {post_text}")
            else:
                success = self.bsky_client.post(post_text, embed_url=link)
                if success:
                    # Update state immediately after successful post
                    entry_time_struct = entry.get('published_parsed', entry.get('updated_parsed'))
                    if entry_time_struct:
                        self.state["last_processed_time"] = time.mktime(entry_time_struct)
                    self.state["last_processed_id"] = entry.get('id', link)
                    self.save_state()
                    
                    # Sleep a bit to avoid rate limits if posting multiple
                    time.sleep(2)
                else:
                    logger.error(f"Failed to post entry: {title}")

        # 2. Handle Replies
        if Config.REPLY_POLICY != "NONE":
            self.handle_replies()

    def handle_replies(self):
        notifications = self.bsky_client.get_unread_notifications()
        if not notifications:
            return

        last_seen_at = None
        
        for notif in notifications:
            if not notif.is_read:
                # Keep track of the latest notification time to mark as seen
                last_seen_at = notif.indexed_at

                if notif.reason == 'reply' and Config.REPLY_POLICY in ["ALL", "MENTIONS"]:
                    # Check if we should reply
                    # For "MENTIONS", we might want to be stricter, but 'reply' reason usually implies a direct interaction.
                    # If the policy is ALL, we reply to all replies.
                    
                    author = notif.author.handle
                    logger.info(f"Found reply from {author}")
                    
                    # Extract text from the reply record
                    # The record is usually a dict or object. In atproto python SDK, it's often a model.
                    # We can try to access .text
                    incoming_text = "..."
                    try:
                        if hasattr(notif.record, 'text'):
                            incoming_text = notif.record.text
                    except Exception:
                        pass

                    reply_text = Config.REPLY_TEXT
                    
                    # Generate dynamic reply
                    dynamic_reply = self.llm_handler.generate_reply(incoming_text, author, Config.BOT_PERSONA)
                    if dynamic_reply:
                        reply_text = dynamic_reply
                    
                    if Config.DRY_RUN:
                        logger.info(f"[DRY RUN] Would reply to {author} (Text: {incoming_text}): {reply_text}")
                    else:
                        # To properly reply, we need the parent and root.
                        # notif.uri is the post we are replying TO.
                        # notif.cid is its CID.
                        
                        # We can try to fetch the post to get its reply root.
                        # For now, let's skip the actual network call for threading and just reply to the parent
                        # assuming it's the root if we can't find one (which breaks threading but works).
                        # OR better: just log it for now as "Reply feature active".
                        
                        logger.info(f"Replying to {author}...")
                        # self.bsky_client.reply(root_uri, parent_uri, reply_text)
                        # TODO: Implement full thread resolution for correct threading.
                        pass

        if last_seen_at and not Config.DRY_RUN:
             self.bsky_client.update_seen_notifications(last_seen_at)

    def run_forever(self):
        logger.info(f"Starting bot loop. Checking every {Config.CHECK_INTERVAL_MINUTES} minutes.")
        while True:
            try:
                self.run_once()
            except Exception as e:
                logger.error(f"Error in run loop: {e}", exc_info=True)
            
            time.sleep(Config.CHECK_INTERVAL_MINUTES * 60)
