import os
import uuid
import pytest
import httpx
from httpx import ASGITransport

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

from api.main import app


from db.session import get_db_session as app_get_db_session
from api.deps import get_db_session as deps_get_db_session  


DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL not set for tests.")

if DATABASE_URL.startswith("postgresql://"):
    TEST_ASYNC_URL = DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://", 1)
else:
    TEST_ASYNC_URL = DATABASE_URL  


@pytest.fixture(scope="session")
def test_engine():
    engine = create_async_engine(
        TEST_ASYNC_URL,
        echo=False,
        poolclass=NullPool,  
        future=True,
    )
    yield engine
    
    try:
        import asyncio
        asyncio.get_event_loop().run_until_complete(engine.dispose())
    except Exception:
        pass


@pytest.fixture
def TestSessionLocal(test_engine):
    return sessionmaker(
        bind=test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
        autocommit=False,
    )


@pytest.fixture(autouse=True)
def override_db_dependency(TestSessionLocal):
    async def _override_get_db_session():
        async with TestSessionLocal() as session:
            yield session

    app.dependency_overrides[app_get_db_session] = _override_get_db_session
    app.dependency_overrides[deps_get_db_session] = _override_get_db_session
    yield
    app.dependency_overrides.clear()


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture
def unique_email():
    def _f(prefix: str = "u") -> str:
        return f"{prefix}_{uuid.uuid4().hex[:8]}@example.com"
    return _f


@pytest.fixture
def seed_user(TestSessionLocal):
    from api.models import User  

    async def _create(email: str, password: str):
        async with TestSessionLocal() as session:
            u = User(email=email, password=password) 
            session.add(u)
            await session.commit()
            await session.refresh(u)
            return u

    return _create