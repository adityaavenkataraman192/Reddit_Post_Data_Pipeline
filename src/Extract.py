import praw
from datetime import datetime

def make_reddit_client(client_id, client_secret, user_agent):
    """
    Create and return a Reddit API client using PRAW.
    """
    reddit = praw.Reddit(
        client_id=client_id,
        client_secret=client_secret,
        user_agent=user_agent
    )
    print("✅ Reddit client connected successfully!")
    return reddit


def fetch_posts(reddit_client, subreddits, categories, limit=100):
    """
    Generator to fetch posts from multiple subreddits and categories.
    """
    for sub in subreddits:
        print(f"\n📡 Fetching from r/{sub}")
        sr = reddit_client.subreddit(sub)

        for cat in categories:
            print(f"   🔍 Category: {cat}")
            try:
                for post in getattr(sr, cat)(limit=limit):
                    yield {
                        "post_id": post.id,
                        "subreddit": sub,
                        "category": cat,
                        "title": post.title or "",
                        "selftext": post.selftext or "",
                        "score": int(post.score),
                        "num_comments": int(post.num_comments),
                        "created_utc": float(post.created_utc),
                        "url": post.url or "",
                        "upvote_ratio": float(getattr(post, "upvote_ratio", 0) or 0),
                        "author": str(post.author) if post.author else None
                    }
            except Exception as e:
                print(f"⚠️ Error fetching {cat} posts in {sub}: {e}")
                continue
