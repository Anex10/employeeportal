import os
import psycopg2
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager
from fastapi import Depends 
from db.session import get_db_session
from sqlalchemy.ext.asyncio import AsyncSession
 
@contextmanager
def get_db_connection():
    conn = psycopg2.connect(
        host=os.getenv("POSTGRES_HOST"),
        database=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
        port=os.getenv("POSTGRES_PORT"),
        cursor_factory=RealDictCursor
    )
    try:
        yield conn
    finally:
        conn.close()
        
def get_db(session:AsyncSession=Depends(get_db_session)):
    return session 
    


