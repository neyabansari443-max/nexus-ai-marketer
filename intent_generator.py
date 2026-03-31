import urllib.parse

class IntentGenerator:
    """
    Utility class to generate URL-encoded intents for manual posting on X and Reddit.
    """
    @staticmethod
    def generate_twitter_intent(text: str) -> str:
        """
        Generates a direct URL to post a tweet on X.
        """
        base_url = "https://twitter.com/intent/tweet"
        params = {"text": text}
        return f"{base_url}?{urllib.parse.urlencode(params)}"

    @staticmethod
    def generate_reddit_intent(title: str, body: str) -> str:
        """
        Generates a direct URL to submit a post on Reddit.
        """
        base_url = "https://www.reddit.com/submit"
        params = {
            "title": title,
            "text": body
        }
        return f"{base_url}?{urllib.parse.urlencode(params)}"

if __name__ == "__main__":
    # Test
    ig = IntentGenerator()
    print("X Intent:", ig.generate_twitter_intent("Hello NexusLead!"))
    print("Reddit Intent:", ig.generate_reddit_intent("NexusLead rocks", "Check it out!"))
