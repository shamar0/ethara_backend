"""
Pydantic schemas for request and response serialization.
"""

from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List
from datetime import date, datetime


# ── Employee Schemas ──


class EmployeeCreate(BaseModel):
    employee_id: str
    full_name: str
    email: EmailStr
    department: str

    @field_validator("employee_id")
    @classmethod
    def validate_employee_id(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Employee ID is required")
        if len(v) > 20:
            raise ValueError("Employee ID must be 20 characters or fewer")
        return v

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Full name is required")
        if len(v) < 2:
            raise ValueError("Full name must be at least 2 characters")
        return v

    @field_validator("department")
    @classmethod
    def validate_department(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Department is required")
        return v


class EmployeeResponse(BaseModel):
    employee_id: str
    full_name: str
    email: str
    department: str
    created_at: Optional[str] = None


class EmployeeListResponse(BaseModel):
    count: int
    employees: List[EmployeeResponse]


# ── Attendance Schemas ──


class AttendanceCreate(BaseModel):
    employee_id: str
    date: date
    status: str

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: str) -> str:
        if v not in ("Present", "Absent"):
            raise ValueError("Status must be 'Present' or 'Absent'")
        return v

    @field_validator("employee_id")
    @classmethod
    def validate_employee_id(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Employee ID is required")
        return v


class AttendanceResponse(BaseModel):
    id: str
    employee_id: str
    date: str
    status: str


class AttendanceDetailResponse(BaseModel):
    employee_id: str
    full_name: str
    department: str
    records: List[AttendanceResponse]
    total_present: int
    total_absent: int


# ── Generic Schemas ──


class MessageResponse(BaseModel):
    message: str