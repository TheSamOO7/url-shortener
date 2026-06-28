from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime, timezone
from app.database import get_db
from app.models.url import URL
from app.models.click import Click
from app.models.user import User
from app.schemas.url import URLCreate, URLOut, URLStats
from app.utils.dependencies import get_current_user
from app.utils.shortener import generate_short_code
from app.utils.rate_limiter import check_rate_limit

router = APIRouter(tags=["URLs"])

@router.post("/shorten", response_model=URLOut, status_code=status.HTTP_201_CREATED)
async def shorten_url(
    url_in: URLCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Rate limiting check
    allowed, info = await check_rate_limit(str(current_user.id))
    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded. Try again in {info['retry_after']} seconds.",
            headers={"Retry-After": str(info['retry_after'])}
        )

    # Handle custom alias
    if url_in.custom_alias:
        result = await db.execute(select(URL).where(URL.custom_alias == url_in.custom_alias))
        if result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Custom alias already taken")
        code = url_in.custom_alias
    else:
        while True:
            code = generate_short_code()
            result = await db.execute(select(URL).where(URL.short_code == code))
            if not result.scalar_one_or_none():
                break

    new_url = URL(
        original_url=str(url_in.original_url),
        short_code=code,
        custom_alias=url_in.custom_alias,
        expires_at=url_in.expires_at,
        owner_id=current_user.id
    )
    db.add(new_url)
    await db.commit()
    await db.refresh(new_url)
    return new_url