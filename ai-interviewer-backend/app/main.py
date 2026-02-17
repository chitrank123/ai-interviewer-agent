from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import candidate, interview, auth # Ensure 'auth' is here
from app.db.relational import init_db
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Connect to DB
    await init_db()
    yield
    # Shutdown logic (if any) can go here

# 1. CREATE THE APP FIRST
app = FastAPI(title="AI Interviewer API", lifespan=lifespan)

# 2. CONFIGURE CORS (Crucial for your Next.js frontend to talk to this API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"], # Your Frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. INCLUDE ROUTERS AFTER APP IS CREATED
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(candidate.router, prefix="/api/candidates", tags=["candidates"])
app.include_router(interview.router, prefix="/api/interviews", tags=["interviews"])

@app.get("/")
async def root():
    return {"message": "AI Interviewer Backend is Live"}