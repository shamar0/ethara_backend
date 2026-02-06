import re
from datetime import datetime
from fastapi import APIRouter, HTTPException, status

from database import Database
from schemas import EmployeeCreate, EmployeeResponse, EmployeeListResponse, MessageResponse

router = APIRouter()


def _serialize_employee(doc: dict) -> dict:
    """Convert a MongoDB employee document to response-safe dict."""
    return {
        "employee_id": doc["employee_id"],
        "full_name": doc["full_name"],
        "email": doc["email"],
        "department": doc["department"],
        "created_at": doc.get("created_at", ""),
    }


@router.post(
    "/",
    response_model=EmployeeResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add a new employee",
)
async def create_employee(employee: EmployeeCreate):
    """Create a new employee record in MongoDB."""
    print("employee", employee)
    db = Database.get_db()

    # Check for duplicate employee ID
    existing_by_id = await db.employees.find_one({"employee_id": employee.employee_id})
    if existing_by_id:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Employee with ID '{employee.employee_id}' already exists",
        )

    # Check for duplicate email
    email_lower = employee.email.lower()
    existing_by_email = await db.employees.find_one({"email": email_lower})
    if existing_by_email:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Employee with email '{email_lower}' already exists",
        )

    doc = {
        "employee_id": employee.employee_id,
        "full_name": employee.full_name,
        "email": email_lower,
        "department": employee.department,
        "created_at": datetime.utcnow().isoformat(),
    }

    await db.employees.insert_one(doc)
    return _serialize_employee(doc)


@router.get(
    "/",
    response_model=EmployeeListResponse,
    summary="List all employees",
)
async def list_employees(department: str = None, search: str = None):
    """Retrieve all employees, optionally filtered by department or search query."""
    db = Database.get_db()
    query = {}

    if department:
        query["department"] = department

    if search:
        search_regex = re.compile(re.escape(search), re.IGNORECASE)
        query["$or"] = [
            {"full_name": {"$regex": search_regex}},
            {"employee_id": {"$regex": search_regex}},
            {"email": {"$regex": search_regex}},
        ]

    cursor = db.employees.find(query).sort("created_at", -1)
    employees = [_serialize_employee(doc) async for doc in cursor]
    return EmployeeListResponse(count=len(employees), employees=employees)


@router.get(
    "/departments/list",
    summary="List all departments",
)
async def list_departments():
    """Get a unique sorted list of all departments."""
    db = Database.get_db()
    departments = await db.employees.distinct("department")
    return {"departments": sorted(departments)}


@router.get(
    "/{employee_id}",
    response_model=EmployeeResponse,
    summary="Get employee by ID",
)
async def get_employee(employee_id: str):
    """Retrieve a single employee by their ID."""
    db = Database.get_db()
    doc = await db.employees.find_one({"employee_id": employee_id})
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee with ID '{employee_id}' not found",
        )
    return _serialize_employee(doc)


@router.delete(
    "/{employee_id}",
    response_model=MessageResponse,
    summary="Delete an employee",
)
async def delete_employee(employee_id: str):
    """Delete an employee and all their attendance records."""
    db = Database.get_db()
    doc = await db.employees.find_one({"employee_id": employee_id})
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee with ID '{employee_id}' not found",
        )

    # Delete attendance records first, then employee
    await db.attendance.delete_many({"employee_id": employee_id})
    await db.employees.delete_one({"employee_id": employee_id})

    return MessageResponse(message=f"Employee '{doc['full_name']}' deleted successfully")