"""
Slopmaxxer - LinkedIn Profile Analyzer
Main FastAPI application
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from pathlib import Path
import json
import os
from dotenv import load_dotenv

from .scraper import LinkedInScraper, LinkedInScraperError, SessionNotFoundError
from .analyzer import ProfileAnalyzer

load_dotenv()

# Leaderboard storage
LEADERBOARD_FILE = Path(__file__).parent.parent / "data" / "leaderboard.json"
LEADERBOARD_FILE.parent.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="Slopmaxxer API",
    description="Analyze LinkedIn profiles for AI content, pretentiousness, and slopmaxxing",
    version="2.0.0"
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    username: str


class LoginRequest(BaseModel):
    email: str
    password: str


class AnalysisScore(BaseModel):
    score: float  # 0-100
    confidence: float  # 0-1
    reasoning: str


class PostStats(BaseModel):
    total: int
    original: int
    reposts: int


class SlopmaxxingScore(AnalysisScore):
    emoji_count: Optional[int] = None
    hashtag_count: Optional[int] = None
    original_posts: Optional[int] = None
    reposts: Optional[int] = None
    content_effort_multiplier: Optional[float] = None


class AnalysisResult(BaseModel):
    username: str
    profile_name: Optional[str]
    about_section: Optional[str]
    posts: list[str]
    post_stats: Optional[PostStats] = None
    ai_detection: AnalysisScore
    pretentiousness: AnalysisScore
    truthfulness: AnalysisScore
    slopmaxxing_level: SlopmaxxingScore
    congratulation_index: AnalysisScore
    overall_score: float
    roast: str
    raw_analysis: dict


class LeaderboardEntry(BaseModel):
    username: str
    profile_name: Optional[str]
    overall_score: float
    ai_detection: float
    pretentiousness: float
    slopmaxxing_level: float
    analyzed_at: str


class SessionStatus(BaseModel):
    has_session: bool
    message: str


def load_leaderboard() -> list[dict]:
    """Load leaderboard from file"""
    if LEADERBOARD_FILE.exists():
        with open(LEADERBOARD_FILE, 'r') as f:
            return json.load(f)
    return []


def save_leaderboard(entries: list[dict]):
    """Save leaderboard to file"""
    with open(LEADERBOARD_FILE, 'w') as f:
        json.dump(entries, f, indent=2)


def add_to_leaderboard(entry: dict):
    """Add or update an entry in the leaderboard"""
    entries = load_leaderboard()
    
    # Check if user already exists
    existing_idx = None
    for i, e in enumerate(entries):
        if e["username"].lower() == entry["username"].lower():
            existing_idx = i
            break
    
    if existing_idx is not None:
        # Update if new score is higher
        if entry["overall_score"] >= entries[existing_idx]["overall_score"]:
            entries[existing_idx] = entry
    else:
        entries.append(entry)
    
    # Sort by overall score descending
    entries.sort(key=lambda x: x["overall_score"], reverse=True)
    
    # Keep top 100
    entries = entries[:100]
    
    save_leaderboard(entries)


def calculate_overall_score(analysis: dict) -> float:
    """Calculate weighted overall slopmaxxing score"""
    weights = {
        "ai_detection": 0.20,
        "pretentiousness": 0.25,
        "slopmaxxing_level": 0.30,
        "congratulation_index": 0.15,
        "truthfulness": 0.10  # Inverted - low truthfulness = high slop
    }
    
    score = 0
    score += analysis["ai_detection"]["score"] * weights["ai_detection"]
    score += analysis["pretentiousness"]["score"] * weights["pretentiousness"]
    score += analysis["slopmaxxing_level"]["score"] * weights["slopmaxxing_level"]
    score += analysis["congratulation_index"]["score"] * weights["congratulation_index"]
    # Truthfulness is inverted (100 - score) because low truthfulness = more slop
    score += (100 - analysis["truthfulness"]["score"]) * weights["truthfulness"]
    
    return round(score, 1)


# Global scraper instance
scraper = LinkedInScraper()


@app.get("/")
async def root():
    return {
        "message": "Welcome to Slopmaxxer API",
        "status": "operational",
        "version": "2.0.0",
        "session_active": scraper.has_session()
    }


@app.get("/health")
async def health():
    return {"status": "healthy", "session_active": scraper.has_session()}


@app.get("/session/status", response_model=SessionStatus)
async def session_status():
    """Check if a LinkedIn session exists"""
    has_session = scraper.has_session()
    return SessionStatus(
        has_session=has_session,
        message="Session active" if has_session else "No session. Please create one at /session/create"
    )


@app.post("/session/create")
async def create_session_manual(background_tasks: BackgroundTasks):
    """
    Create a LinkedIn session via manual browser login.
    This will open a browser window where you can log in to LinkedIn.
    The session will be saved for future use.
    """
    # Run in background since it requires user interaction
    try:
        success = await scraper.create_session_manual()
        if success:
            return {"success": True, "message": "Session created successfully!"}
        else:
            raise HTTPException(status_code=500, detail="Failed to create session")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/session/login")
async def create_session_login(request: LoginRequest):
    """
    Create a LinkedIn session using email/password.
    Note: This may trigger LinkedIn security checks.
    """
    try:
        success = await scraper.create_session_credentials(request.email, request.password)
        if success:
            return {"success": True, "message": "Session created successfully!"}
        else:
            raise HTTPException(status_code=401, detail="Login failed. Check credentials or try manual login.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/session")
async def delete_session():
    """Delete the current LinkedIn session"""
    if scraper.session_file.exists():
        scraper.session_file.unlink()
        return {"success": True, "message": "Session deleted"}
    return {"success": False, "message": "No session to delete"}


@app.get("/leaderboard", response_model=list[LeaderboardEntry])
async def get_leaderboard():
    """Get the slopmaxxer leaderboard - top LinkedIn cringe profiles"""
    entries = load_leaderboard()
    return [LeaderboardEntry(**e) for e in entries]


@app.post("/analyze", response_model=AnalysisResult)
async def analyze_profile(request: AnalyzeRequest):
    """
    Analyze a LinkedIn profile for various slopmaxxing indicators.
    Requires an active LinkedIn session.
    """
    username = request.username.strip().lstrip("@")
    
    # Handle full URLs
    if "linkedin.com/in/" in username:
        username = username.split("/in/")[-1].split("/")[0].split("?")[0]
    
    if not username:
        raise HTTPException(status_code=400, detail="Username is required")
    
    # Check for session
    if not scraper.has_session():
        raise HTTPException(
            status_code=401,
            detail="No LinkedIn session found. Please create a session first by visiting /session/create"
        )
    
    # Initialize analyzer
    analyzer = ProfileAnalyzer()
    
    try:
        # Scrape profile data
        profile_data = await scraper.scrape_profile(username)
        
        if not profile_data.get("posts") and not profile_data.get("about"):
            raise HTTPException(
                status_code=404, 
                detail="Could not find profile data. The profile may be private or doesn't exist."
            )
        
        # Analyze the content
        analysis = await analyzer.analyze(profile_data)
        
        # Calculate overall score
        overall_score = calculate_overall_score(analysis)
        
        # Add to leaderboard
        add_to_leaderboard({
            "username": username,
            "profile_name": profile_data.get("name"),
            "overall_score": overall_score,
            "ai_detection": analysis["ai_detection"]["score"],
            "pretentiousness": analysis["pretentiousness"]["score"],
            "slopmaxxing_level": analysis["slopmaxxing_level"]["score"],
            "analyzed_at": datetime.now().isoformat()
        })
        
        # Extract post content strings (posts are now dicts with content and is_repost)
        raw_posts = profile_data.get("posts", [])
        post_contents = []
        for post in raw_posts:
            if isinstance(post, dict):
                post_contents.append(post.get("content", ""))
            else:
                post_contents.append(post)
        
        # Get post stats
        post_stats = profile_data.get("post_stats")
        
        return AnalysisResult(
            username=username,
            profile_name=profile_data.get("name"),
            about_section=profile_data.get("about"),
            posts=post_contents,
            post_stats=PostStats(**post_stats) if post_stats else None,
            ai_detection=AnalysisScore(**analysis["ai_detection"]),
            pretentiousness=AnalysisScore(**analysis["pretentiousness"]),
            truthfulness=AnalysisScore(**analysis["truthfulness"]),
            slopmaxxing_level=SlopmaxxingScore(**analysis["slopmaxxing_level"]),
            congratulation_index=AnalysisScore(**analysis["congratulation_index"]),
            overall_score=overall_score,
            roast=analysis["roast"],
            raw_analysis=analysis
        )
    
    except SessionNotFoundError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except LinkedInScraperError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
