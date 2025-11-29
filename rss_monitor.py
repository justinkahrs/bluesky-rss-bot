import feedparser
from datetime import datetime
import time
import logging

logger = logging.getLogger(__name__)

class RSSMonitor:
    def __init__(self, feed_url):
        self.feed_url = feed_url

    def fetch_feed(self):
        """Fetches and parses the RSS feed."""
        logger.info(f"Fetching feed from {self.feed_url}")
        feed = feedparser.parse(self.feed_url)
        
        if feed.bozo:
            logger.warning(f"Feed parsing encountered an error: {feed.bozo_exception}")
        
        return feed.entries

    def get_new_entries(self, last_processed_id=None, last_processed_time=None):
        """
        Retrieves entries newer than the last processed entry.
        
        Args:
            last_processed_id: The ID (guid) of the last processed entry.
            last_processed_time: Unix timestamp of the last processed entry.
            
        Returns:
            List of new entries, sorted by time (oldest to newest).
        """
        entries = self.fetch_feed()
        new_entries = []

        # Sort entries by published date if available, otherwise by updated date
        # feedparser standardizes these to struct_time in 'published_parsed' or 'updated_parsed'
        
        # We need to handle cases where feeds might not have standard dates
        # But generally, we want to iterate and find what's new.
        
        # If we have no history, we might want to return just the latest one or none (configurable)
        # For now, let's assume if no history, we return nothing to avoid spamming old posts,
        # OR we return the single latest one to prove it works. 
        # Let's go with: if no history, return the latest 1 entry.
        
        sorted_entries = sorted(entries, key=lambda x: x.get('published_parsed', x.get('updated_parsed', time.localtime(0))))

        if not last_processed_id and not last_processed_time:
            logger.info("No history found. Returning the latest entry.")
            return [sorted_entries[-1]] if sorted_entries else []

        for entry in sorted_entries:
            entry_id = entry.get('id', entry.get('link'))
            entry_time_struct = entry.get('published_parsed', entry.get('updated_parsed'))
            
            if not entry_time_struct:
                continue

            entry_timestamp = time.mktime(entry_time_struct)

            # Check if this entry is newer than our last state
            is_newer_time = True
            if last_processed_time:
                is_newer_time = entry_timestamp > last_processed_time
            
            # Also check ID to avoid duplicates if time is identical
            is_different_id = entry_id != last_processed_id

            if is_newer_time and (is_different_id or entry_timestamp > last_processed_time):
                 new_entries.append(entry)
        
        return new_entries
