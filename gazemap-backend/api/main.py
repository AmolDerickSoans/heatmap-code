from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks, UploadFile, File, Header
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import uuid
import time
import io
import os
import logging
import asyncio
from datetime import datetime
import socketio
from sqlalchemy.orm import Session

# Load environment variables only if not in Docker/dev environment
if os.environ.get("ENVIRONMENT") != "docker" and os.environ.get("ENVIRONMENT") != "dev":
    from dotenv import load_dotenv
    load_dotenv()

# Import our services
from services.image_processor import ImageProcessor
from services.vlm_detector import GeminiUIDetector
from services.heatmap_generator import HeatmapGenerator
from services.auth import get_current_user
from database.models import User, Job, HeatmapResult, APILog
from database.connection import get_db

# Import API routers
from api.projects import router as projects_router

from fastapi.staticfiles import StaticFiles

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="GazeMap API",
    version="1.0.0",
    description="AI-powered predictive attention heatmap API"
)

# Mount static files directory for local development
if os.environ.get("ENVIRONMENT") == "dev":
    os.makedirs("local_uploads", exist_ok=True)
    app.mount("/static", StaticFiles(directory="local_uploads"), name="static")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Socket.IO server setup
# sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins='*')
# socket_app = socketio.ASGIApp(sio, app)

# Create database tables
from database.connection import create_tables
create_tables()

# Include API routers
app.include_router(projects_router, prefix="/api/v1/projects", tags=["projects"])

# Pydantic Models
class AnalysisRequest(BaseModel):
    """Request model for heatmap analysis."""
    image_url: Optional[str] = None
    device_type: str = "desktop"  # desktop, mobile, tablet
    ui_type: str = "webpage"  # webpage, mobile_app, dashboard, email
    include_scan_path: bool = True
    include_element_scores: bool = True
    version_id: Optional[str] = None  # Link analysis to a specific design version

class AnalysisResponse(BaseModel):
    """Response model for initiated analysis."""
    analysis_id: str
    status: str  # pending, processing, completed, failed
    estimated_completion_seconds: int

class ElementScore(BaseModel):
    """Element attention score model."""
    id: str
    type: str
    bounding_box: List[int]
    importance_score: int
    is_interactive: bool
    visual_prominence: int
    estimated_attention_weight: float
    description: str
    attention_score: int

class AnalysisResult(BaseModel):
    """Full analysis result."""
    analysis_id: str
    status: str
    heatmap_url: str
    element_scores: List[ElementScore]
    focal_points: List[List[int]]
    scan_path: List[List[int]]
    metrics: Dict[str, float]
    processing_time_ms: int
    created_at: datetime

class ComparisonRequest(BaseModel):
    """Request model for A/B comparison."""
    image_url_a: str
    image_url_b: str
    device_type: str = "desktop"

class ComparisonResult(BaseModel):
    """A/B comparison result."""
    comparison_id: str
    status: str
    analysis_a: Optional[AnalysisResult] = None
    analysis_b: Optional[AnalysisResult] = None
    differences: Dict[str, Any]
    recommendations: List[str]

class UsageStats(BaseModel):
    """API usage statistics."""
    analyses_used: int
    analyses_limit: int
    reset_date: datetime
    current_tier: str

# Mock database functions (replace with real database implementation)
class MockDatabase:
    _instance = None

    def __new__(cls):
        # Check if we already have an instance in the class
        if not hasattr(cls, '_instance') or cls._instance is None:
            cls._instance = super(MockDatabase, cls).__new__(cls)
            # Initialize the instance data
            cls._instance.jobs = {}
            cls._instance.results = {}
            cls._instance.users = {}
            cls._instance.projects = {}
            cls._instance.versions = {}
            cls._instance.comments = {}
            logger.info("MockDatabase instance created and initialized")
        return cls._instance

    def get_user_by_api_key(self, api_key: str) -> Optional[Dict]:
        # Mock user lookup - accept dev key for development
        if api_key in ['dev_api_key_123', 'test_key']:
            return {
                "id": "user_123",
                "email": "user@example.com",
                "plan": "pro",
                "daily_limit": 50,
                "monthly_limit": 1000,
                "is_active": True
            }
        return None

    def get_usage_stats(self, api_key: str) -> Dict:
        return {
            "analyses_used": 15,
            "analyses_limit": 1000,
            "reset_date": datetime.now(),
            "current_tier": "pro"
        }

    def create_job(self, job_data: Dict) -> str:
        job_id = job_data.get('id', str(uuid.uuid4()))
        self.jobs[job_id] = {
            "id": job_id,
            **job_data,
            "status": "pending",
            "created_at": datetime.now()
        }
        logger.info(f"Created job in mock database: {job_id}")
        logger.info(f"Current jobs in mock database: {list(self.jobs.keys())}")
        return job_id

    def update_job_status(self, job_id: str, status: str, error_message: Optional[str] = None):
        if job_id in self.jobs:
            self.jobs[job_id]["status"] = status
            self.jobs[job_id]["updated_at"] = datetime.now()
            if error_message:
                self.jobs[job_id]["error_message"] = error_message

    def get_job(self, job_id: str) -> Optional[Dict]:
        logger.info(f"Getting job from mock database: {job_id}")
        logger.info(f"Current jobs in mock database: {list(self.jobs.keys())}")
        result = self.jobs.get(job_id)
        logger.info(f"Job lookup result: {result}")
        return result

    def save_result(self, job_id: str, result_data: Dict):
        result_id = str(uuid.uuid4())
        self.results[job_id] = {
            "id": result_id,
            "job_id": job_id,
            **result_data,
            "created_at": datetime.now()
        }

    def get_result(self, job_id: str) -> Optional[Dict]:
        return self.results.get(job_id)

    def increment_usage(self, api_key: str):
        # Mock usage increment
        pass

    # Project methods
    def create_project(self, project_data: Dict) -> str:
        project_id = str(uuid.uuid4())
        self.projects[project_id] = {
            "id": project_id,
            **project_data,
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
            "versions": []
        }
        return project_id

    def get_projects(self, user_id: str) -> List[Dict]:
        return [p for p in self.projects.values() if p.get("owner_id") == user_id]

    def get_project(self, project_id: str) -> Optional[Dict]:
        return self.projects.get(project_id)

    def update_project(self, project_id: str, updates: Dict) -> bool:
        if project_id in self.projects:
            self.projects[project_id].update(updates)
            self.projects[project_id]["updated_at"] = datetime.now()
            return True
        return False

    def delete_project(self, project_id: str) -> bool:
        if project_id in self.projects:
            del self.projects[project_id]
            return True
        return False

    # Version methods
    def create_version(self, version_data: Dict) -> str:
        version_id = str(uuid.uuid4())
        project_id = version_data["project_id"]
        self.versions[version_id] = {
            "id": version_id,
            **version_data,
            "created_at": datetime.now()
        }

        # Add to project's versions
        if project_id in self.projects:
            if "versions" not in self.projects[project_id]:
                self.projects[project_id]["versions"] = []
            self.projects[project_id]["versions"].append(version_id)

        return version_id

    def get_versions(self, project_id: str) -> List[Dict]:
        return [v for v in self.versions.values() if v.get("project_id") == project_id]

    def get_version(self, version_id: str) -> Optional[Dict]:
        return self.versions.get(version_id)

# Initialize mock database
logger.info("Initializing MockDatabase instance")
db = MockDatabase()

# Add some sample projects for development
db.create_project({
    "name": "E-commerce Homepage Redesign",
    "description": "A/B testing different layouts for our main product page",
    "owner_id": "user_123",
    "is_public": False,
    "settings": {}
})

db.create_project({
    "name": "Mobile App Onboarding",
    "description": "Testing user onboarding flow improvements",
    "owner_id": "user_123",
    "is_public": True,
    "settings": {}
})

# Add sample versions
project1_id = list(db.projects.keys())[0]
project2_id = list(db.projects.keys())[1]

db.create_version({
    "project_id": project1_id,
    "name": "Original Design",
    "description": "Current live version",
    "image_url": "https://via.placeholder.com/800x600?text=Original+Design",
    "created_by": "user_123",
    "branch_name": "main",
    "tags": ["original", "baseline"]
})

db.create_version({
    "project_id": project1_id,
    "name": "Variant A - Hero Focus",
    "description": "Larger hero section, reduced navigation",
    "image_url": "https://via.placeholder.com/800x600?text=Variant+A",
    "created_by": "user_123",
    "branch_name": "experiment-a",
    "tags": ["experiment", "hero-focus"]
})

db.create_version({
    "project_id": project2_id,
    "name": "Current Onboarding",
    "description": "3-step onboarding flow",
    "image_url": "https://via.placeholder.com/400x800?text=Current+Onboarding",
    "created_by": "user_123",
    "branch_name": "main",
    "tags": ["mobile", "onboarding"]
})

# Initialize services
image_processor = ImageProcessor()
vlm_detector = GeminiUIDetector()
heatmap_generator = HeatmapGenerator()

# Rate limiting storage (use Redis in production)
rate_limits = {}

def verify_api_key(
    user: User = Depends(get_current_user)
) -> str:
    """Verify API key from Authorization header and return user."""
    return user.api_key

def check_rate_limit(user: User, request: AnalysisRequest):
    """Check if user has exceeded rate limit."""
    # TODO: Implement proper usage tracking and rate limiting
    # For now, allow all requests
    pass

# Socket.IO event handlers for real-time collaboration
# @sio.event
# async def connect(sid, environ):
#     """Handle client connection."""
#     logger.info(f"Client connected: {sid}")
#     await sio.emit('connected', {'sid': sid}, to=sid)

# @sio.event
# async def disconnect(sid):
#     """Handle client disconnection."""
#     logger.info(f"Client disconnected: {sid}")
#     # TODO: Remove user from active sessions

# @sio.event
# async def join_project(sid, data):
#     """Join a project collaboration session."""
#     project_id = data.get('project_id')
#     user_id = data.get('user_id', 'anonymous')

#     logger.info(f"User {user_id} joining project {project_id}")

#     # Join the project room
#     await sio.enter_room(sid, f"project_{project_id}")

#     # Notify others in the project
#     await sio.emit('user_joined', {
#         'user_id': user_id,
#         'sid': sid
#     }, room=f"project_{project_id}", skip_sid=sid)

# @sio.event
# async def leave_project(sid, data):
#     """Leave a project collaboration session."""
#     project_id = data.get('project_id')
#     user_id = data.get('user_id', 'anonymous')

#     logger.info(f"User {user_id} leaving project {project_id}")

#     # Leave the project room
#     await sio.leave_room(sid, f"project_{project_id}")

#     # Notify others in the project
#     await sio.emit('user_left', {
#         'user_id': user_id,
#         'sid': sid
#     }, room=f"project_{project_id}")

# @sio.event
# async def cursor_move(sid, data):
#     """Handle cursor movement updates."""
#     project_id = data.get('project_id')
#     user_id = data.get('user_id', 'anonymous')
#     x = data.get('x', 0)
#     y = data.get('y', 0)

#     # Broadcast cursor position to other users in the project
#     await sio.emit('cursor_update', {
#         'user_id': user_id,
#         'x': x,
#         'y': y
#     }, room=f"project_{project_id}", skip_sid=sid)

# @sio.event
# async def add_comment(sid, data):
#     """Handle new comment addition."""
#     project_id = data.get('project_id')
#     version_id = data.get('version_id')
#     user_id = data.get('user_id', 'anonymous')
#     comment_text = data.get('text', '')
#     x = data.get('x', 0)
#     y = data.get('y', 0)

#     # TODO: Save comment to database when database integration is complete
#     comment_id = str(uuid.uuid4())

#     comment_data = {
#         'id': comment_id,
#         'user_id': user_id,
#         'text': comment_text,
#         'x': x,
#         'y': y,
#         'created_at': datetime.now().isoformat(),
#         'version_id': version_id,
#         'project_id': project_id,
#         'is_resolved': False
#     }

#     # Broadcast new comment to all users in the project
#     await sio.emit('comment_added', comment_data, room=f"project_{project_id}")

# @sio.event
# async def update_comment(sid, data):
#     """Handle comment updates."""
#     project_id = data.get('project_id')
#     comment_id = data.get('comment_id')
#     user_id = data.get('user_id', 'anonymous')
#     comment_text = data.get('text', '')

#     # TODO: Update comment in database

#     update_data = {
#         'id': comment_id,
#         'user_id': user_id,
#         'text': comment_text,
#         'updated_at': datetime.now().isoformat()
#     }

#     # Broadcast comment update to all users in the project
#     await sio.emit('comment_updated', update_data, room=f"project_{project_id}")

# @sio.event
# async def delete_comment(sid, data):
#     """Handle comment deletion."""
#     project_id = data.get('project_id')
#     comment_id = data.get('comment_id')
#     user_id = data.get('user_id', 'anonymous')

#     # TODO: Delete comment from database

#     delete_data = {
#         'id': comment_id,
#         'user_id': user_id
#     }

#     # Broadcast comment deletion to all users in the project
#     await sio.emit('comment_deleted', delete_data, room=f"project_{project_id}")

# API Endpoints

@app.post("/api/v1/analyze", response_model=AnalysisResponse)
async def create_analysis(
    request: AnalysisRequest,
    background_tasks: BackgroundTasks,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create new heatmap analysis.

    Rate Limits:
    - Free: 3/month
    - Starter: 50/month
    - Pro: 200/month

    Authentication: Bearer token in Authorization header
    """
    # Verify rate limits
    check_rate_limit(user, request)

    # Validate request
    if not request.image_url:
        raise HTTPException(400, "image_url required")

    # If version_id is provided, validate that user owns the project/version
    if request.version_id:
        # TODO: Add version ownership validation when database is connected
        pass

    # Create analysis job
    analysis_id = str(uuid.uuid4())
    logger.info(f"Creating analysis job: {analysis_id}")

    # Use mock database for development
    import os
    if os.environ.get("ENVIRONMENT") == "dev":
        from api.main import db as mock_db
        job_data = {
            "id": analysis_id,
            "user_id": user.id,
            "status": "pending",
            "input_data": request.dict(),
            "created_at": datetime.now()
        }
        logger.info(f"Job data to be created: {job_data}")
        mock_db.create_job(job_data)
        logger.info(f"Job created successfully in mock database: {analysis_id}")
        logger.info(f"Current jobs in mock database: {list(mock_db.jobs.keys())}")

        # Queue background processing with mock db
        logger.info(f"Queueing background task for job: {analysis_id}")
        background_tasks.add_task(
            process_analysis_mock,
            analysis_id=analysis_id,
            request=request,
            user=user
        )
        logger.info(f"Background task queued for job: {analysis_id}")
    else:
        job = Job(
            id=analysis_id,
            user_id=user.id,
            status="pending",
            input_data=request.dict()
        )

        db.add(job)
        db.commit()

        # Queue background processing
        background_tasks.add_task(
            process_analysis,
            analysis_id=analysis_id,
            request=request,
            user=user,
            db=db
        )

    return AnalysisResponse(
        analysis_id=analysis_id,
        status="pending",
        estimated_completion_seconds=5
    )

@app.get("/api/v1/analyze/{analysis_id}", response_model=AnalysisResult)
async def get_analysis(
    analysis_id: str,
    api_key: str = Depends(verify_api_key)
):
    """
    Retrieve analysis results.

    Returns 404 if analysis not found.
    Returns 202 if still processing.
    Returns 200 with results if completed.
    """
    # Use mock database for development
    import os
    if os.environ.get("ENVIRONMENT") == "dev":
        from api.main import db as mock_db
        logger.info(f"Retrieving analysis job: {analysis_id}")
        logger.info(f"Current jobs in mock database: {list(mock_db.jobs.keys())}")
        job = mock_db.get_job(analysis_id)
        logger.info(f"Job lookup result: {job}")

        if not job:
            logger.info(f"Analysis job not found: {analysis_id}")
            raise HTTPException(404, "Analysis not found")

        logger.info(f"Analysis job found: {analysis_id}, status: {job['status']}")

        if job["status"] == "processing":
            raise HTTPException(202, "Analysis still processing")

        if job["status"] == "failed":
            raise HTTPException(500, f"Analysis failed: {job.get('error_message', 'Unknown error')}")

        # Get result
        result = mock_db.get_result(analysis_id)
        if not result:
            logger.info(f"Analysis result not found for job: {analysis_id}")
            raise HTTPException(404, "Analysis result not found")

        logger.info(f"Analysis result found for job: {analysis_id}")
        return AnalysisResult(**result)
    else:
        # Query database for results
        job = db.get_job(analysis_id)

        if not job:
            logger.info(f"Analysis job not found: {analysis_id}")
            raise HTTPException(404, "Analysis not found")

        # Verify ownership
        if job.get("api_key") != api_key:
            raise HTTPException(403, "Access denied")

        if job["status"] == "processing":
            raise HTTPException(202, "Analysis still processing")

        if job["status"] == "failed":
            raise HTTPException(500, f"Analysis failed: {job.get('error_message', 'Unknown error')}")

        # Get result
        result = db.get_result(analysis_id)
        if not result:
            logger.info(f"Analysis result not found for job: {analysis_id}")
            raise HTTPException(404, "Analysis result not found")

        logger.info(f"Analysis result found for job: {analysis_id}")
        return AnalysisResult(**result)

@app.get("/api/v1/analyze/{analysis_id}/heatmap")
async def get_heatmap_image(
    analysis_id: str,
    format: str = "png",  # png, svg, jpg
    api_key: str = Depends(verify_api_key)
):
    """
    Get heatmap visualization as image.

    Supports formats: png, svg, jpg
    Returns image with proper Content-Type header.
    """
    job = db.get_job(analysis_id)

    if not job or job.get("api_key") != api_key:
        raise HTTPException(404, "Analysis not found")

    if job["status"] != "completed":
        raise HTTPException(400, "Analysis not completed")

    result = db.get_result(analysis_id)
    if not result:
        raise HTTPException(404, "Analysis result not found")

    # Generate heatmap image in requested format
    image_bytes = generate_heatmap_image(result, format)

    content_types = {
        "png": "image/png",
        "jpg": "image/jpeg",
        "svg": "image/svg+xml"
    }

    return StreamingResponse(
        io.BytesIO(image_bytes),
        media_type=content_types[format]
    )

@app.post("/api/v1/compare", response_model=ComparisonResult)
async def compare_designs(
    request: ComparisonRequest,
    background_tasks: BackgroundTasks,
    api_key: str = Depends(verify_api_key)
):
    """
    Compare two UI designs side-by-side.

    Returns comparison metrics:
    - Attention differences
    - Element visibility changes
    - Recommended improvements
    """
    # Create two analysis jobs
    comparison_id = str(uuid.uuid4())

    # Process both analyses
    background_tasks.add_task(
        process_comparison,
        comparison_id=comparison_id,
        image_a=request.image_url_a,
        image_b=request.image_url_b,
        api_key=api_key
    )

    return ComparisonResult(
        comparison_id=comparison_id,
        status="pending",
        analysis_a=None,  # Will be filled when complete
        analysis_b=None,
        differences={},
        recommendations=[]
    )

@app.get("/api/v1/usage")
async def get_usage_stats(api_key: str = Depends(verify_api_key)):
    """
    Get API usage statistics for current billing period.

    Returns:
    - analyses_used: int
    - analyses_limit: int
    - reset_date: datetime
    - current_tier: str
    """
    usage = db.get_usage_stats(api_key)
    return usage

@app.post("/api/v1/upload")
async def upload_image(
    file: UploadFile = File(...),
    api_key: str = Depends(verify_api_key)
):
    """
    Upload an image file and get a URL for analysis.
    """
    try:
        # Read file content
        content = await file.read()

        # Process upload
        filename = file.filename or "uploaded_file"
        result = image_processor.process_upload(content, filename)
        return {"url": result["original_url"], "image_id": result["image_id"]}
    except Exception as e:
        logger.error(f"Upload failed: {e}", exc_info=True)
        raise HTTPException(500, f"Upload failed: {str(e)}")

# Background Tasks

async def process_analysis_mock(analysis_id: str, request: AnalysisRequest, user: User):
    """Mock background task to process analysis for development."""
    logger.info(f"Starting process_analysis_mock for job: {analysis_id}")
    from api.main import db as mock_db
    logger.info(f"Current jobs in mock database at task start: {list(mock_db.jobs.keys())}")

    try:
        logger.info(f"Starting mock analysis processing for job: {analysis_id}")
        # Update status
        mock_db.update_job_status(analysis_id, "processing")
        logger.info(f"Updated job status to processing for job: {analysis_id}")

        # Mock processing delay
        logger.info(f"Starting mock processing delay for job: {analysis_id}")
        await asyncio.sleep(2)
        logger.info(f"Completed mock processing delay for job: {analysis_id}")

        # Mock image data
        image_data = {
            "image_id": str(uuid.uuid4()),
            "original_url": request.image_url,
            "processed_url": request.image_url,
            "width": 1920,
            "height": 1080,
            "format": "PNG"
        }

        # Mock VLM detection result
        mock_focal_regions = [
            {"bounding_box": [400, 800, 500, 1000], "attention_weight": 0.95},
            {"bounding_box": [200, 400, 300, 1200], "attention_weight": 0.8}
        ]

        # Generate mock heatmap
        heatmap_url = f"/mock-heatmap-{analysis_id}.png"

        # Convert focal regions to focal points
        focal_points = []
        for region in mock_focal_regions:
            box = region['bounding_box']
            y_center = (box[0] + box[2]) / 2
            x_center = (box[1] + box[3]) / 2
            focal_points.append([int(y_center), int(x_center)])

        # Mock element scores
        element_scores = []
        for i, region in enumerate(mock_focal_regions):
            element_scores.append({
                "id": f"region_{i+1}",
                "type": "focal_region",
                "bounding_box": region['bounding_box'],
                "importance_score": int(region['attention_weight'] * 100),
                "is_interactive": True,
                "visual_prominence": 8,
                "estimated_attention_weight": region['attention_weight'],
                "description": f"Focal region {i+1}",
                "attention_score": int(region['attention_weight'] * 100)
            })

        # Mock scan path, metrics
        scan_path = focal_points
        metrics = {"average_attention": 0.6, "attention_dispersion": 0.3, "above_fold_attention": 0.7}

        # Save results
        result_data = {
            "analysis_id": analysis_id,
            "status": "completed",
            "heatmap_url": heatmap_url,
            "element_scores": element_scores,
            "focal_points": focal_points,
            "scan_path": scan_path,
            "metrics": metrics,
            "processing_time_ms": 2000,
            "created_at": datetime.now()
        }

        mock_db.save_result(analysis_id, result_data)
        logger.info(f"Saved result for job: {analysis_id}")
        mock_db.update_job_status(analysis_id, "completed")
        logger.info(f"Updated job status to completed for job: {analysis_id}")
        logger.info(f"Completed mock analysis processing for job: {analysis_id}")
        logger.info(f"Current jobs in mock database after completion: {list(mock_db.jobs.keys())}")

    except Exception as e:
        logger.error(f"Mock analysis processing failed for job {analysis_id}: {str(e)}", exc_info=True)
        mock_db.update_job_status(analysis_id, "failed", str(e))

async def process_analysis(analysis_id: str, request: AnalysisRequest, user: User, db: Session):
    logger.info(">>>> Entering process_analysis background task.")
    """
    Background task to process analysis.

    Steps:
    1. Download and validate image
    2. Run VLM detection
    3. Run saliency prediction
    4. Fuse results
    5. Save to database
    6. Update status
    """
    try:
        start_time = time.time()

        # Update status
        db.update_job_status(analysis_id, "processing")

        logger.info(f"Starting analysis {analysis_id}")

        # For now, we'll mock the processing since we don't have real image URLs
        # In production, you'd download the image from request.image_url

        # Mock image data (replace with real image processing)
        image_data = {
            "image_id": str(uuid.uuid4()),
            "original_url": request.image_url,
            "processed_url": request.image_url,  # Same for now
            "width": 1920,
            "height": 1080,
            "format": "PNG"
        }

        # Mock VLM detection result with focal_regions structure
        mock_focal_regions = [
            {
                "bounding_box": [400, 800, 500, 1000],
                "attention_weight": 0.95
            },
            {
                "bounding_box": [200, 400, 300, 1200],
                "attention_weight": 0.8
            }
        ]

        mock_vlm_result = {
            "focal_regions": mock_focal_regions,
            "processing_time_ms": 1500
        }

        # Generate the heatmap image directly from the focal regions
        heatmap_image_array = heatmap_generator.generate_from_boxes(
            focal_regions=mock_focal_regions,
            width=image_data['width'],
            height=image_data['height']
        )

        # Encode the image array to a byte buffer (e.g., PNG)
        import cv2
        _, buffer = cv2.imencode('.png', heatmap_image_array)
        image_bytes = buffer.tobytes()

        # Upload the final heatmap image to S3 and get the URL
        heatmap_url = image_processor.upload_to_s3(image_bytes, f"heatmaps/{analysis_id}.png")

        processing_time_ms = int((time.time() - start_time) * 1000)

        # Convert focal regions to focal points (center coordinates)
        focal_points = []
        for region in mock_focal_regions:
            box = region['bounding_box']
            # Calculate center point
            y_center = (box[0] + box[2]) / 2
            x_center = (box[1] + box[3]) / 2
            focal_points.append([int(y_center), int(x_center)])

        # Mock element scores based on focal regions
        element_scores = []
        for i, region in enumerate(mock_focal_regions):
            element_scores.append({
                "id": f"region_{i+1}",
                "type": "focal_region",
                "bounding_box": region['bounding_box'],
                "importance_score": int(region['attention_weight'] * 100),
                "is_interactive": True,
                "visual_prominence": 8,
                "estimated_attention_weight": region['attention_weight'],
                "description": f"Focal region {i+1}",
                "attention_score": int(region['attention_weight'] * 100)
            })

        # Mock scan path (simplified)
        scan_path = focal_points

        # Mock metrics
        metrics = {
            "average_attention": 0.6,
            "attention_dispersion": 0.3,
            "above_fold_attention": 0.7
        }

        # Save results
        result = HeatmapResult(
            id=str(uuid.uuid4()),
            job_id=analysis_id,
            version_id=request.version_id,
            heatmap_url=heatmap_url,
            element_scores=element_scores,
            focal_points=focal_points,
            scan_path=scan_path,
            metrics=metrics
        )

        db.add(result)

        # Update job status
        job = db.query(Job).filter(Job.id == analysis_id).first()
        if job:
            job.status = "completed"
            job.completed_at = datetime.now()

        db.commit()

        logger.info(f"Completed analysis {analysis_id} in {processing_time_ms}ms")

    except Exception as e:
        logger.error(f"Analysis {analysis_id} failed: {str(e)}")
        db.update_job_status(analysis_id, "failed", error_message=str(e))

async def process_comparison(comparison_id: str, image_a: str, image_b: str, api_key: str):
    """
    Background task to process A/B comparison.
    """
    try:
        # Process both analyses (simplified for now)
        # In production, this would run two separate analyses

        logger.info(f"Starting comparison {comparison_id}")

        # Mock comparison result
        comparison_data = {
            "status": "completed",
            "differences": {
                "attention_difference": 0.15,
                "focal_points_difference": 2,
                "above_fold_attention_diff": 0.08
            },
            "recommendations": [
                "Design B has better attention distribution",
                "Consider moving CTA higher in Design A"
            ]
        }

        # Save comparison result
        db.save_result(f"comparison_{comparison_id}", comparison_data)

    except Exception as e:
        logger.error(f"Comparison {comparison_id} failed: {str(e)}")

def generate_heatmap_image(result_data: Dict, format: str = "png") -> bytes:
    """
    Generate heatmap image from result data.
    This is a mock implementation - in production you'd generate actual images.
    """
    # Mock image generation - return a simple colored square
    from PIL import Image, ImageDraw

    img = Image.new('RGB', (800, 600), color='red')
    draw = ImageDraw.Draw(img)
    draw.text((400, 300), f"Heatmap for {result_data.get('analysis_id', 'unknown')}", fill='white')

    output = io.BytesIO()
    img.save(output, format=format.upper())
    output.seek(0)
    return output.getvalue()

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": datetime.now()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)