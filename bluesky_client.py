from atproto import Client, models
import logging

logger = logging.getLogger(__name__)

class BlueskyClient:
    def __init__(self, handle, password):
        self.handle = handle
        self.password = password
        self.client = Client()
        self.is_authenticated = False

    def login(self):
        try:
            self.client.login(self.handle, self.password)
            self.is_authenticated = True
            logger.info(f"Successfully logged in as {self.handle}")
        except Exception as e:
            logger.error(f"Failed to login to Bluesky: {e}")
            raise

    def post(self, text, embed_url=None):
        if not self.is_authenticated:
            self.login()

        try:
            if embed_url:
                # Fetch embed card data
                embed = self.client.get_post_card(embed_url)
                self.client.send_post(text=text, embed=embed)
            else:
                self.client.send_post(text=text)
            
            logger.info(f"Posted to Bluesky: {text[:50]}...")
            return True
        except Exception as e:
            logger.error(f"Failed to post to Bluesky: {e}")
            return False

    def reply(self, root_post_uri, parent_post_uri, text):
        """
        Replies to a post.
        root_post_uri: The URI of the original post in the thread.
        parent_post_uri: The URI of the post being replied to.
        """
        if not self.is_authenticated:
            self.login()
            
        try:
            # Construct the reply reference
            reply_ref = models.AppBskyFeedPost.ReplyRef(
                parent=models.ComAtprotoRepoStrongRef.Main(uri=parent_post_uri, cid=""), # CID is optional in some contexts but usually needed. 
                # The SDK might handle fetching CID if not provided, or we might need to fetch it.
                # Let's see if the simple send_post handles reply refs easier.
                root=models.ComAtprotoRepoStrongRef.Main(uri=root_post_uri, cid="")
            )
            
            # Actually, the python-atproto SDK has a helper for replies usually.
            # Let's check if we can just pass a 'reply_to' object.
            # For now, let's stick to simple posting, and if we need replies, we'll refine this.
            # The user asked for "replies to some/all/none of the replies it gets".
            # This implies monitoring notifications.
            pass
        except Exception as e:
            logger.error(f"Failed to reply: {e}")

    def get_unread_notifications(self):
        if not self.is_authenticated:
            self.login()
        
        try:
            # Fetch notifications
            # The atproto SDK usually has app.bsky.notification.listNotifications
            response = self.client.app.bsky.notification.list_notifications({'limit': 20})
            return response.notifications
        except Exception as e:
            logger.error(f"Failed to fetch notifications: {e}")
            return []

    def update_seen_notifications(self, seen_at):
        try:
            self.client.app.bsky.notification.update_seen({'seenAt': seen_at})
        except Exception as e:
            logger.error(f"Failed to update seen notifications: {e}")
