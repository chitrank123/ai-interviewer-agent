from fastapi import APIRouter, Depends, HTTPException
from app.models.orm import Candidate
from app.core.auth import get_clerk_user
from pydantic import BaseModel

router = APIRouter()

class UserSyncRequest(BaseModel):
    name: str
    email: str

@router.post("/sync")
async def sync_user(data: UserSyncRequest, clerk_id: str = Depends(get_clerk_user)):
    # Check if this user already exists in our MongoDB
    existing_user = await Candidate.find_one(Candidate.clerk_id == clerk_id)
    
    if not existing_user:
        print(f"🆕 [Auth] Creating new record for Clerk User: {clerk_id}")
        new_user = Candidate(
            clerk_id=clerk_id,
            name=data.name,
            email=data.email
        )
        await new_user.insert()
        return {"status": "created", "user_id": clerk_id}
    
    print(f"✅ [Auth] User {clerk_id} already exists. Sync complete.")
    return {"status": "exists", "user_id": clerk_id}