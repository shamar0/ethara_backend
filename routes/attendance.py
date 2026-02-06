import uuid
from datetime import date as date_type
from fastapi import APIRouter, HTTPException, status

from database import Database
from schemas import (
    AttendanceCreate,
    AttendanceResponse,
    AttendanceDetailResponse,
    MessageResponse,
)

router = APIRouter()


def _serialize_record(doc: dict) -> dict:
    """Convert a MongoDB attendance document to response-safe dict."""
    return {
        "id": doc["id"],
        "employee_id": doc["employee_id"],
        "date": doc["date"],
        "status": doc["status"],
    }


@router.post(
    "/",
    response_model=AttendanceResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Mark attendance",
)
async def mark_attendance(record: AttendanceCreate):
    print("recoord", record)
    """Mark attendance for an employee on a specific date (upserts)."""
    db = Database.get_db()

    # Verify employee exists
    employee = await db.employees.find_one({"employee_id": record.employee_id})
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee with ID '{record.employee_id}' not found",
        )

    date_str = record.date.isoformat()

    # Check for existing record on the same date — upsert
    existing = await db.attendance.find_one(
        {"employee_id": record.employee_id, "date": date_str}
    )

    if existing:
        await db.attendance.update_one(
            {"id": existing["id"]},
            {"$set": {"status": record.status}},
        )
        existing["status"] = record.status
        return _serialize_record(existing)
    else:
        doc = {
            "id": str(uuid.uuid4()),
            "employee_id": record.employee_id,
            "date": date_str,
            "status": record.status,
        }
        await db.attendance.insert_one(doc)
        return _serialize_record(doc)


@router.get(
    "/employee/{employee_id}",
    response_model=AttendanceDetailResponse,
    summary="Get attendance for an employee",
)
async def get_employee_attendance(
    employee_id: str,
    month: int = None,
    year: int = None,
):
    """Retrieve all attendance records for a specific employee."""
    db = Database.get_db()

    employee = await db.employees.find_one({"employee_id": employee_id})
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee with ID '{employee_id}' not found",
        )

    query = {"employee_id": employee_id}

    # Filter by month/year using date string prefix matching
    if month and year:
        # Dates stored as "YYYY-MM-DD", match prefix "YYYY-MM"
        prefix = f"{year}-{month:02d}"
        query["date"] = {"$regex": f"^{prefix}"}
    elif year:
        query["date"] = {"$regex": f"^{year}"}

    cursor = db.attendance.find(query).sort("date", -1)
    records = [_serialize_record(doc) async for doc in cursor]

    total_present = sum(1 for r in records if r["status"] == "Present")
    total_absent = sum(1 for r in records if r["status"] == "Absent")

    return AttendanceDetailResponse(
        employee_id=employee["employee_id"],
        full_name=employee["full_name"],
        department=employee["department"],
        records=records,
        total_present=total_present,
        total_absent=total_absent,
    )


@router.delete(
    "/{record_id}",
    response_model=MessageResponse,
    summary="Delete an attendance record",
)
async def delete_attendance(record_id: str):
    """Delete a specific attendance record."""
    db = Database.get_db()
    result = await db.attendance.delete_one({"id": record_id})
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attendance record not found",
        )
    return MessageResponse(message="Attendance record deleted successfully")


@router.get(
    "/date/{date_str}",
    summary="Get attendance for a specific date",
)
async def get_attendance_by_date(date_str: str):
    """Retrieve all attendance records for a specific date with employee info."""
    db = Database.get_db()

    # Validate date format
    try:
        date_type.fromisoformat(date_str)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid date format. Use YYYY-MM-DD",
        )

    # Fetch attendance records for the date
    cursor = db.attendance.find({"date": date_str})
    records_raw = [doc async for doc in cursor]

    # Enrich with employee details
    results = []
    for rec in records_raw:
        emp = await db.employees.find_one({"employee_id": rec["employee_id"]})
        if emp:
            results.append({
                "id": rec["id"],
                "employee_id": rec["employee_id"],
                "full_name": emp["full_name"],
                "department": emp["department"],
                "date": rec["date"],
                "status": rec["status"],
            })

    return {"date": date_str, "count": len(results), "records": results}