import time
from app.utils.redis_client import redis_client

# Configuration
BUCKET_CAPACITY = 3       # max tokens
REFILL_RATE = 1           # tokens added per REFILL_INTERVAL
REFILL_INTERVAL = 60       # seconds (so ~10 tokens/min)

async def check_rate_limit(user_id: str) -> tuple[bool, dict]:
    """
    Returns (allowed: bool, info: dict)
    info contains: remaining tokens, retry_after seconds
    """
    key = f"rate_limit:{user_id}"
    now = time.time()

    data = await redis_client.hgetall(key)

    if not data:
        tokens = BUCKET_CAPACITY
        last_refill = now
    else:
        tokens = float(data["tokens"])
        last_refill = float(data["last_refill"])

    # Refill tokens based on elapsed time
    elapsed = now - last_refill
    refill_amount = (elapsed / REFILL_INTERVAL) * REFILL_RATE
    tokens = min(BUCKET_CAPACITY, tokens + refill_amount)
    last_refill = now

    if tokens < 1:
        # Not enough tokens
        retry_after = REFILL_INTERVAL * (1 - tokens) / REFILL_RATE
        await redis_client.hset(key, mapping={"tokens": tokens, "last_refill": last_refill})
        await redis_client.expire(key, 3600)
        return False, {"remaining": int(tokens), "retry_after": round(retry_after, 1)}

    # Consume one token
    tokens -= 1
    await redis_client.hset(key, mapping={"tokens": tokens, "last_refill": last_refill})
    await redis_client.expire(key, 3600)

    return True, {"remaining": int(tokens), "retry_after": 0}