"""
MongoDB connection configuration using Motor (async driver).
"""
from dotenv import load_dotenv
import os
load_dotenv()
print("DB_NAME:", os.getenv("MONGO_DB"))


from motor.motor_asyncio import AsyncIOMotorClient

MONGO_URL = os.getenv("MONGO_URL")
DB_NAME = os.getenv("MONGO_DB")


class Database:
    """Singleton MongoDB connection manager."""

    client: AsyncIOMotorClient = None
    db = None

    @classmethod
    async def connect(cls):
        """Open connection to MongoDB."""
        cls.client = AsyncIOMotorClient(MONGO_URL)
        cls.db = cls.client[DB_NAME]

        # Create indexes for performance and uniqueness
        await cls.db.employees.create_index("employee_id", unique=True)
        await cls.db.employees.create_index("email", unique=True)
        await cls.db.attendance.create_index(
            [("employee_id", 1), ("date", 1)], unique=True
        )
        print(f"Connected to MongoDB: {MONGO_URL}/{DB_NAME}")

    @classmethod
    async def disconnect(cls):
        """Close connection to MongoDB."""
        if cls.client:
            cls.client.close()
            print("Disconnected from MongoDB")

    @classmethod
    def get_db(cls):
        """Return the database instance."""
        return cls.db