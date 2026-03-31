import urllib.parse

class IntentUtils:
    """
    Utility class to generate URL-encoded intents for manual posting on X and Reddit.
    """
    @staticmethod
    def get_x_intent(text: str) -> str:
        """
        Generates a direct URL to post a tweet on X.
        """
        base_url = "https://twitter.com/intent/tweet"
        params = {"text": text}
        return f"{base_url}?{urllib.parse.urlencode(params)}"

    @staticmethod
    def get_reddit_intent(subreddit: str, title: str, body: str) -> str:
        """
        Generates a direct URL to submit a post on a specific Reddit subreddit.
        """
        # Form: https://www.reddit.com/r/SaaS/submit?title=Hello&text=World
        base_url = f"https://www.reddit.com/r/{subreddit}/submit"
        params = {
            "title": title,
            "text": body
        }
        return f"{base_url}?{urllib.parse.urlencode(params)}"

if __name__ == "__main__":
    # Quick Test
    iu = IntentUtils()
    print("X Intent URL:", iu.get_x_intent("Testing NexusLead!"))
    print("Reddit Intent URL:", iu.get_reddit_intent("SaaS", "Title Here", "Body here with spaces!"))
