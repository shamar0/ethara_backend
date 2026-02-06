## Project Overview

The backend for HRMS Lite is a RESTful API that powers a lightweight Human Resource Management System. It handles all employee management and daily attendance tracking operations. The API is designed for a single admin user and focuses on clean data validation, proper error handling, and consistent JSON responses.

### Key Capabilities

- **Employee Management:** Create, list, search, filter by department, and delete employee records.
- **Attendance Tracking:** Mark daily attendance (Present / Absent) per employee, retrieve records filtered by date or month/year, and delete individual records. Marking attendance for the same employee + date combination automatically updates the existing record (upsert behavior).
- **Validation:** Every incoming request is validated at two levels — Pydantic schema validators catch type and format errors, while route-level logic handles business rules like duplicate employee IDs and emails.
- **Error Handling:** All error responses use appropriate HTTP status codes (400, 404, 409) with human-readable detail messages.

---

## Tech Stack

| Technology  | Purpose                                           |
| ----------- | ------------------------------------------------- |
| Python 3.9+ | Runtime                                           |
| FastAPI     | Async web framework for building the REST API     |
| Uvicorn     | ASGI server to run the FastAPI application         |
| Motor       | Async MongoDB driver (built on top of PyMongo)     |
| MongoDB     | NoSQL document database for persisting all data    |
| Pydantic v2 | Request/response validation and serialization      |

---

## Project Structure

```
backend/
├── main.py              # FastAPI app entry point, CORS config, router registration
├── database.py          # Motor async client, MongoDB connection lifecycle, index creation
├── schemas.py           # Pydantic models for request validation & response serialization
├── requirements.txt     # Python dependencies
└── routes/
    ├── __init__.py
    ├── employees.py     # Employee CRUD endpoints (/api/employees)
    └── attendance.py    # Attendance endpoints (/api/attendance)
```

---

## API Endpoints

### Employees

| Method | Endpoint                          | Description                              |
| ------ | --------------------------------- | ---------------------------------------- |
| POST   | `/api/employees/`                 | Add a new employee                       |
| GET    | `/api/employees/`                 | List all employees (supports `?search=` and `?department=`) |
| GET    | `/api/employees/{employee_id}`    | Get a single employee by ID              |
| DELETE | `/api/employees/{employee_id}`    | Delete an employee and their attendance  |
| GET    | `/api/employees/departments/list` | Get a unique list of all departments     |

### Attendance

| Method | Endpoint                                 | Description                                    |
| ------ | ---------------------------------------- | ---------------------------------------------- |
| POST   | `/api/attendance/`                       | Mark or update attendance for an employee      |
| GET    | `/api/attendance/employee/{employee_id}` | Get attendance records (supports `?month=` and `?year=`) |
| GET    | `/api/attendance/date/{YYYY-MM-DD}`      | Get all attendance records for a specific date |
| DELETE | `/api/attendance/{record_id}`            | Delete a single attendance record              |


---

## Steps to Run Locally

### Prerequisites

- **Python 3.9 or higher** installed
- **MongoDB** installed 


### Installation & Startup

### Environment Variables

| Variable   | Value                                                                        
| ---------- | --------------------------------------------------------------------------------------------------
| `MONGO_URL`| `mongodb+srv://afzalshamar_db_user:YLVWJSwEhtuyUUqj@cluster0.hezyv4g.mongodb.net/?appName=Cluster0` 
| `MONGO_DB` | `hrms_lite`  


# 1. Install dependencies
pip install pip install -r requirements.txt


# 2. Start the server
uvicorn main:app --reload                                                                                   


```

---

## Assumptions & Limitations

1. **Single admin user** — No authentication or authorization is implemented. The API assumes all requests come from a trusted admin.
2. **No pagination** — The employee list and attendance records endpoints return all matching results. For very large datasets (thousands of employees), pagination would need to be added.
3. **Date stored as ISO string** — Attendance dates are stored as `"YYYY-MM-DD"` strings in MongoDB rather than native BSON Date objects. This simplifies frontend/backend serialization and works well for the filtering requirements, but means MongoDB date-specific aggregation operators won't apply directly.
4. **Upsert on attendance** — Marking attendance for an employee on a date where a record already exists will update the existing record's status instead of returning a conflict error. This is an intentional design choice to make the UI simpler.
5. **Cascade delete** — Deleting an employee removes all their attendance records. This is done at the application level (not via MongoDB's built-in features)..