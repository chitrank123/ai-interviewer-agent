from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from beanie import PydanticObjectId
from app.models.orm import Interview, Candidate, InterviewMessage
from app.models.domain import InterviewStartRequest, TranscriptUpdateRequest
from app.services.bot_manager import launch_docker_bot
from app.services.rag_service import get_resume_context
from app.services.llm_service import generate_scorecard_task
from app.core.auth import get_clerk_user 

router = APIRouter()

# 1. DEBUG ROUTE: List all interviews
@router.get("/")
async def list_all_interviews():
    interviews = await Interview.find_all().to_list()
    return [
        {
            "interview_id": str(i.id), 
            "candidate_id": i.candidate_id, 
            "job_role": i.job_role,
            "status": i.status,
            "has_scorecard": i.scorecard is not None
        } 
        for i in interviews
    ]

# 2. GET REPORT ROUTE
@router.get("/{interview_id}")
async def get_interview_report(interview_id: str):
    try:
        obj_id = PydanticObjectId(interview_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid Interview ID")

    interview = await Interview.get(obj_id)
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")

    return interview

# 3. START ROUTE: Trigger the Docker bot
@router.post("/start")
async def start_interview(request: InterviewStartRequest, background_tasks: BackgroundTasks):
    # 1. Look for the candidate by their clerk_id
    candidate = await Candidate.find_one(Candidate.clerk_id == request.candidate_id)
    
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate profile not found. Please sync your account.")

    print(f"🔍 [Orchestrator] Fetching RAG context for {candidate.name}...")
    resume_text = candidate.resume_text or "No resume provided."

    # 2. Create the Interview record
    interview = Interview(
        clerk_id=candidate.clerk_id,
        candidate_id=str(candidate.id), 
        job_role=request.job_role,
        status="in_progress"
    )
    await interview.insert()

    # 3. Launch the Bot
    # CRITICAL FIX: Passing 'personality' to the bot manager
    background_tasks.add_task(
        launch_docker_bot, 
        str(interview.id), 
        candidate.name, 
        interview.job_role,
        resume_text,
        request.difficulty,
        request.focus_area,
        request.tech_stack,
        request.personality  # <--- NEW: Passing the persona!
    )

    return {
        "interview_id": str(interview.id),
        "status": "started"
    }

# 4. SAVE TRANSCRIPT ROUTE
@router.patch("/{interview_id}/transcript")
async def save_transcript(
    interview_id: str, 
    request: TranscriptUpdateRequest, 
    background_tasks: BackgroundTasks
):
    try:
        obj_id = PydanticObjectId(interview_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid Interview ID")

    interview = await Interview.get(obj_id)
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")

    messages = [InterviewMessage(role=msg.role, content=msg.content) for msg in request.transcript]
    interview.transcript = messages
    interview.status = "completed"
    await interview.save()

    print(f"💾 [Orchestrator] Successfully saved transcript for Interview: {interview_id}")
    
    print("⚡ [Orchestrator] Triggering Post-Interview AI Evaluator...")
    background_tasks.add_task(generate_scorecard_task, str(interview.id))

    return {"message": "Transcript saved and evaluator triggered successfully"}

@router.get("/user/{clerk_id}")
async def list_user_interviews(clerk_id: str):
    interviews = await Interview.find(Interview.clerk_id == clerk_id).to_list()
    
    return [
        {
            "interview_id": str(i.id), 
            "job_role": i.job_role,
            "status": i.status,
            "has_scorecard": i.scorecard is not None,
            "created_at": i.created_at.isoformat()
        } 
        for i in interviews
    ]