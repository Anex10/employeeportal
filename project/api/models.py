from sqlalchemy import Column,Integer,String,Numeric,func
from sqlalchemy.orm import declarative_base,Mapped,mapped_column

Base = declarative_base()

class User(Base):
    __tablename__="users"
    id:Mapped[int]=mapped_column(primary_key=True,autoincrement=True)
    email:Mapped[str]=mapped_column(String(255),unique=True,nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    
class Employees(Base):
    __tablename__="employees"
    id:Mapped[int]=mapped_column(primary_key=True,autoincrement=True)
    name:Mapped[str]=mapped_column(String(255),nullable=False)
    email:Mapped[str]=mapped_column(String(255),nullable=False)
    department:Mapped[str]=mapped_column(String(255),nullable=False)
    salary:Mapped[float]=mapped_column(Numeric(12,2))
    