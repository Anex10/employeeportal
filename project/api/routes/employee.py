# api/routes/employee.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from typing import List

from api.models import Employees
from api.schemas.employees import EmployeeCreate, EmployeeUpdate, EmployeeOut
from db.session import get_db_session

router = APIRouter(prefix="/employees", tags=["employees"])


@router.get("/", response_model=List[EmployeeOut])
async def get_all_employees(session: AsyncSession = Depends(get_db_session)):
    """
    Retrieve all employees from the database.
    """
    result = await session.execute(select(Employees))
    employees = result.scalars().all()
    return employees


@router.post("/", response_model=EmployeeOut, status_code=status.HTTP_201_CREATED)
async def create_employee(
    employee_data: EmployeeCreate,
    session: AsyncSession = Depends(get_db_session)
):
    """
    Create a new employee.
    """
    new_employee = Employees(**employee_data.model_dump())

    try:
        session.add(new_employee)
        await session.commit()
        await session.refresh(new_employee)
        return new_employee

    except IntegrityError as exc:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Employee with this email or name already exists"
        ) from exc


@router.get("/{employee_id}", response_model=EmployeeOut)
async def get_employee_by_id(
    employee_id: int,
    session: AsyncSession = Depends(get_db_session)
):
    """
    Get a single employee by their ID.
    """
    result = await session.execute(
        select(Employees).where(Employees.id == employee_id)
    )
    employee = result.scalars().first()

    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee with ID {employee_id} not found"
        )

    return employee


@router.put("/{employee_id}", response_model=EmployeeOut)
async def update_employee_by_id(
    employee_id: int,
    employee_update: EmployeeUpdate,
    session: AsyncSession = Depends(get_db_session)
):
    """
    Update an existing employee (partial update supported).
    """
    if not employee_update.model_dump(exclude_unset=True):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided to update"
        )

    stmt = (
        update(Employees)
        .where(Employees.id == employee_id)
        .values(**employee_update.model_dump(exclude_unset=True))
        .returning(Employees)
    )

    try:
        result = await session.execute(stmt)
        updated_employee = result.scalars().first()

        if not updated_employee:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Employee with ID {employee_id} not found"
            )

        await session.commit()
        await session.refresh(updated_employee)
        return updated_employee

    except IntegrityError as exc:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email or name already in use by another employee"
        ) from exc


@router.delete("/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_employee_by_id(
    employee_id: int,
    session: AsyncSession = Depends(get_db_session)
):
    """
    Delete an employee by ID.
    Returns 204 No Content on success.
    """
    stmt = (
        delete(Employees)
        .where(Employees.id == employee_id)
        .returning(Employees.id)
    )

    result = await session.execute(stmt)
    deleted_id = result.scalar_one_or_none()

    if not deleted_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee with ID {employee_id} not found"
        )

    await session.commit()
    return None