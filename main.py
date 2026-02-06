from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Database
from routes.employees import router as employees_router
from routes.attendance import router as attendance_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage MongoDB connection lifecycle."""
    await Database.connect()
    yield
    await Database.disconnect()


app = FastAPI(
    title="HRMS",
    description="A Human Resource Management System",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(employees_router, prefix="/api/employees", tags=["Employees"])
app.include_router(attendance_router, prefix="/api/attendance", tags=["Attendance"])


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "message": "HRMS Lite API is running"}