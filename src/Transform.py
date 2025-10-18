from datetime import datetime, timezone

def transform_post(raw):
    """
    Transform a raw Reddit post dictionary into a clean MongoDB-ready format.
    """
    try:
        return {
            "_id": raw["post_id"],
            "subreddit": raw["subreddit"],
            "category": raw["category"],
            "title": raw["title"],
            "body": raw["selftext"],
            "score": raw["score"],
            "num_comments": raw["num_comments"],
            "created_utc": datetime.fromtimestamp(raw["created_utc"], timezone.utc),
            "url": raw["url"],
            "upvote_ratio": raw["upvote_ratio"],
            "author": raw["author"],
            "fetched_at": datetime.now(timezone.utc)
        }
    except Exception as e:
        print(f"⚠️ Error transforming post {raw.get('post_id')}: {e}")
        return None
