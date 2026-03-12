
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import NoResultFound

from api.models import User
from api.schemas.user import LoginRequest
from db.session import get_db_session
from api.logger import logger

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
async def login(
    user: LoginRequest,
    session: AsyncSession = Depends(get_db_session)
):
    try:
        result = await session.execute(
            select(User).where(User.email == user.email)
        )
        db_user = result.scalars().one()
        if db_user.password != user.password:
            raise NoResultFound()

        logger.info("User logged in successfully: %s", user.email)

        return {
            "message": "Login successful",
            "user": {
                "id": db_user.id,
                "email": db_user.email
            }
        }

    except NoResultFound:
        logger.warning("Invalid login attempt for email: %s", user.email)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    except Exception as e:
        logger.error("Login error: %s", str(e), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )