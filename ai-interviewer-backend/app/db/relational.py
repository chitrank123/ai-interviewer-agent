import motor.motor_asyncio
from beanie import init_beanie
from app.core.config import settings
from app.models.orm import Candidate, Interview

async def init_db():
    print(f"🔌 Connecting to MongoDB at {settings.MONGODB_URI}...")
    
    # Create Motor async client
    client = motor.motor_asyncio.AsyncIOMotorClient(settings.MONGODB_URI)
    
    # Initialize Beanie with ONLY the top-level Document models
    await init_beanie(
        database=client[settings.MONGODB_DB_NAME],
        document_models=[
            Candidate,
            Interview
            # InterviewMessage and Scorecard are now nested, so they don't go here!
        ]
    )
    print("✅ Database connection established and models registered!")