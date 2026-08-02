"""
MongoDB async database client using Motor.

Provides connection lifecycle management and database access.
Usage:
    from app.db.database import get_database, get_collection
"""

import logging
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.core.config import get_settings

logger = logging.getLogger(__name__)

# Module-level client reference — managed by connect/disconnect
_client: AsyncIOMotorClient | None = None
_database: AsyncIOMotorDatabase | None = None


async def connect_db() -> None:
    """
    Initialize the MongoDB connection.

    Called during application startup via lifespan.
    """
    global _client, _database
    settings = get_settings()

    logger.info("Connecting to MongoDB at %s ...", settings.MONGODB_URI)
    try:
        # Use 5s serverSelectionTimeoutMS so connection failure fails fast with a clear message
        _client = AsyncIOMotorClient(settings.MONGODB_URI, serverSelectionTimeoutMS=5000)
        _database = _client[settings.MONGODB_DATABASE]

        # Verify connectivity
        await _client.admin.command("ping")
        logger.info("MongoDB connected successfully — database: %s", settings.MONGODB_DATABASE)
    except Exception as e:
        logger.error("MongoDB connection failed: %s", e)
        logger.warning(
            "Please check:\n"
            "1. Is MongoDB running locally? (e.g. net start MongoDB or mongod)\n"
            "2. If using MongoDB Atlas cloud, check your MONGODB_URI in Backend/.env\n"
            "3. Check network/IP access whitelist if using MongoDB Atlas cloud."
        )
        # Keep _database reference so get_collection doesn't raise unhandled RuntimeError
        if _client is not None and _database is None:
            _database = _client[settings.MONGODB_DATABASE]


async def disconnect_db() -> None:
    """
    Close the MongoDB connection.

    Called during application shutdown via lifespan.
    """
    global _client, _database
    if _client:
        _client.close()
        _client = None
        _database = None
        logger.info("MongoDB disconnected")


def get_database() -> AsyncIOMotorDatabase:
    """
    Get the active MongoDB database instance.
    """
    if _database is None:
        # Fallback initialization if lifespan wasn't invoked
        settings = get_settings()
        globals()["_client"] = AsyncIOMotorClient(settings.MONGODB_URI, serverSelectionTimeoutMS=5000)
        globals()["_database"] = globals()["_client"][settings.MONGODB_DATABASE]
    return _database


def get_collection(name: str):
    """
    Shortcut to get a MongoDB collection by name.

    Args:
        name: Collection name (e.g., "users", "sessions").

    Returns:
        AsyncIOMotorCollection instance.
    """
    return get_database()[name]
