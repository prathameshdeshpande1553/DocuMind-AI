import os
import redis
import hashlib
import json

# Redis Connection
REDIS_URL = os.getenv(
    "REDIS_URL",
    "redis://localhost:6379/0"
)

redis_client = redis.Redis.from_url(
    REDIS_URL,
    decode_responses=True
)


# Generate Cache Key
def generate_cache_key(question):

    question = question.strip().lower()

    question_hash = hashlib.md5(
        question.encode()
    ).hexdigest()

    return f"documind:answer:{question_hash}"


# Get Cached Answer
def get_cached_answer(question):

    key = generate_cache_key(question)

    cached_data = redis_client.get(key)

    if cached_data:
        return json.loads(cached_data)

    return None


# Save Answer in Redis
def save_cached_answer(question, answer):

    key = generate_cache_key(question)

    redis_client.setex(
        key,
        3600,
        json.dumps(answer)
    )

    return True