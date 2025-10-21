from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy.orm import Session
from database.models import Project, DesignVersion, User
from database.connection import get_db
from services.auth import get_current_user
import uuid
from datetime import datetime

router = APIRouter()

# Pydantic Models
class CreateProjectRequest(BaseModel):
    name: str
    description: Optional[str] = None
    is_public: bool = False

class UpdateProjectRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_public: Optional[bool] = None

class ProjectResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    owner_id: str
    is_public: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    version_count: int = 0

    class Config:
        from_attributes = True

class CreateVersionRequest(BaseModel):
    name: str
    description: Optional[str] = None
    image_url: str
    parent_version_id: Optional[str] = None
    branch_name: str = "main"
    tags: List[str] = []

class VersionResponse(BaseModel):
    id: str
    project_id: str
    name: str
    description: Optional[str] = None
    image_url: str
    thumbnail_url: Optional[str] = None
    analysis_id: Optional[str] = None
    created_by: str
    parent_version_id: Optional[str] = None
    branch_name: str
    tags: List[str]
    created_at: datetime

@router.post("/", response_model=ProjectResponse)
async def create_project(
    request: CreateProjectRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new project."""
    # Use mock database for now
    from api.main import db as mock_db
    project_id = mock_db.create_project({
        "name": request.name,
        "description": request.description,
        "owner_id": user.id,
        "is_public": request.is_public,
        "settings": {}
    })

    project_data = mock_db.get_project(project_id)
    if project_data:
        return ProjectResponse(
            id=project_data["id"],
            name=project_data["name"],
            description=project_data["description"],
            owner_id=project_data["owner_id"],
            is_public=project_data["is_public"],
            created_at=project_data["created_at"],
            updated_at=project_data["updated_at"],
            version_count=0
        )
    else:
        raise HTTPException(500, "Failed to create project")

@router.get("/", response_model=List[ProjectResponse])
async def list_projects(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all projects for the current user."""
    # Use mock database for now
    from api.main import db as mock_db
    projects = mock_db.get_projects(user.id)
    return [
        ProjectResponse(
            id=p["id"],
            name=p["name"],
            description=p["description"],
            owner_id=p["owner_id"],
            is_public=p["is_public"],
            created_at=p["created_at"],
            updated_at=p["updated_at"],
            version_count=len(p.get("versions", []))
        )
        for p in projects
    ]

@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific project by ID."""
    # Use mock database for now
    from api.main import db as mock_db
    project = mock_db.get_project(project_id)
    if not project:
        raise HTTPException(404, "Project not found")

    if project["owner_id"] != user.id:
        raise HTTPException(403, "Access denied")

    return ProjectResponse(
        id=project["id"],
        name=project["name"],
        description=project["description"],
        owner_id=project["owner_id"],
        is_public=project["is_public"],
        created_at=project["created_at"],
        updated_at=project["updated_at"],
        version_count=len(project.get("versions", []))
    )

@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: str,
    request: UpdateProjectRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found")

    if project.owner_id != user.id:
        raise HTTPException(403, "Access denied")

    # Update project attributes
    for key, value in request.dict().items():
        if value is not None:
            setattr(project, key, value)

    db.commit()
    db.refresh(project)

    return ProjectResponse(
        id=project.id,
        name=project.name,
        description=project.description,
        owner_id=project.owner_id,
        is_public=project.is_public,
        created_at=project.created_at,
        updated_at=project.updated_at,
        version_count=len(project.versions)
    )

@router.delete("/{project_id}")
async def delete_project(
    project_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found")

    if project.owner_id != user.id:
        raise HTTPException(403, "Access denied")

    db.delete(project)
    db.commit()

    return {"message": "Project deleted successfully"}

@router.post("/{project_id}/versions", response_model=VersionResponse)
async def create_version(
    project_id: str,
    request: CreateVersionRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new version for a project."""
    # Use mock database for now
    from api.main import db as mock_db
    project = mock_db.get_project(project_id)
    if not project:
        raise HTTPException(404, "Project not found")

    if project["owner_id"] != user.id:
        raise HTTPException(403, "Access denied")

    version_id = mock_db.create_version({
        "project_id": project_id,
        "name": request.name,
        "description": request.description,
        "image_url": request.image_url,
        "thumbnail_url": None,  # Will be generated later
        "analysis_id": None,  # Will be set when analysis is run
        "created_by": user.id,
        "parent_version_id": request.parent_version_id,
        "branch_name": request.branch_name,
        "tags": request.tags
    })

    version_data = mock_db.get_version(version_id)
    if version_data:
        return VersionResponse(
            id=version_data["id"],
            project_id=version_data["project_id"],
            name=version_data["name"],
            description=version_data["description"],
            image_url=version_data["image_url"],
            thumbnail_url=version_data["thumbnail_url"],
            analysis_id=version_data["analysis_id"],
            created_by=version_data["created_by"],
            parent_version_id=version_data["parent_version_id"],
            branch_name=version_data["branch_name"],
            tags=version_data["tags"],
            created_at=version_data["created_at"]
        )
    else:
        raise HTTPException(500, "Failed to create version")

@router.get("/{project_id}/versions", response_model=List[VersionResponse])
async def list_versions(
    project_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all versions for a project."""
    # Use mock database for now
    from api.main import db as mock_db
    project = mock_db.get_project(project_id)
    if not project:
        raise HTTPException(404, "Project not found")

    if project["owner_id"] != user.id:
        raise HTTPException(403, "Access denied")

    versions = mock_db.get_versions(project_id)
    return [
        VersionResponse(
            id=v["id"],
            project_id=v["project_id"],
            name=v["name"],
            description=v["description"],
            image_url=v["image_url"],
            thumbnail_url=v["thumbnail_url"],
            analysis_id=v["analysis_id"],
            created_by=v["created_by"],
            parent_version_id=v["parent_version_id"],
            branch_name=v["branch_name"],
            tags=v["tags"],
            created_at=v["created_at"]
        )
        for v in versions
    ]

@router.get("/{project_id}/versions/{version_id}", response_model=VersionResponse)
async def get_version(
    project_id: str,
    version_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific version."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found")

    if project.owner_id != user.id:
        raise HTTPException(403, "Access denied")

    version = db.query(DesignVersion).filter(DesignVersion.id == version_id).first()
    if not version or version.project_id != project_id:
        raise HTTPException(404, "Version not found")

    return VersionResponse(
        id=version.id,
        project_id=version.project_id,
        name=version.name,
        description=version.description,
        image_url=version.image_url,
        thumbnail_url=version.thumbnail_url,
        analysis_id=version.analysis_id,
        created_by=version.created_by,
        parent_version_id=version.parent_version_id,
        branch_name=version.branch_name,
        tags=version.tags,
        created_at=version.created_at
    )

@router.post("/{project_id}/versions/{version_id}/analyze")
async def analyze_version(
    project_id: str,
    version_id: str,
    request: dict,  # Simplified for now - should use AnalysisRequest
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Run analysis on a specific version."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found")

    if project.owner_id != user.id:
        raise HTTPException(403, "Access denied")

    version = db.query(DesignVersion).filter(DesignVersion.id == version_id).first()
    if not version or version.project_id != project_id:
        raise HTTPException(404, "Version not found")

    # TODO: Implement actual analysis creation with version_id
    # For now, return a mock response
    return {
        "analysis_id": str(uuid.uuid4()),
        "status": "pending",
        "message": f"Analysis started for version {version_id}"
    }

@router.get("/{project_id}/versions/{version_id}/analysis")
async def get_version_analysis(
    project_id: str,
    version_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get analysis results for a specific version."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found")

    if project.owner_id != user.id:
        raise HTTPException(403, "Access denied")

    version = db.query(DesignVersion).filter(DesignVersion.id == version_id).first()
    if not version or version.project_id != project_id:
        raise HTTPException(404, "Version not found")

    # TODO: Fetch actual analysis results
    # For now, return mock data
    if version.analysis_id:
        return {
            "analysis_id": version.analysis_id,
            "status": "completed",
            "heatmap_url": "/mock-heatmap.png",
            "element_scores": [],
            "focal_points": [],
            "metrics": {}
        }
    else:
        return {"message": "No analysis available for this version"}

@router.post("/{project_id}/compare-versions")
async def compare_versions(
    project_id: str,
    request: dict,  # Should have version_a_id and version_b_id
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(404, "Project not found")

    if project.owner_id != user.id:
        raise HTTPException(403, "Access denied")

    version_a_id = request.get("version_a_id")
    version_b_id = request.get("version_b_id")

    if not version_a_id or not version_b_id:
        raise HTTPException(400, "version_a_id and version_b_id required")

    # Get analysis results for both versions
    version_a = db.query(DesignVersion).filter(DesignVersion.id == version_a_id).first()
    version_b = db.query(DesignVersion).filter(DesignVersion.id == version_b_id).first()

    if not version_a or not version_b:
        raise HTTPException(404, "One or both versions not found")

    analysis_a = version_a.analysis_result
    analysis_b = version_b.analysis_result

    if not analysis_a or not analysis_b:
        raise HTTPException(400, "Both versions must have completed analyses")

    # Calculate actual differences
    differences = {
        "average_attention_diff": analysis_b.metrics["average_attention"] - analysis_a.metrics["average_attention"],
        "attention_dispersion_diff": analysis_b.metrics["attention_dispersion"] - analysis_a.metrics["attention_dispersion"],
        "above_fold_attention_diff": analysis_b.metrics["above_fold_attention"] - analysis_a.metrics["above_fold_attention"],
        "focal_points_count_diff": len(analysis_b.focal_points) - len(analysis_a.focal_points),
        "element_scores_count_diff": len(analysis_b.element_scores) - len(analysis_a.element_scores)
    }

    # Generate recommendations based on differences
    recommendations = []
    if differences["average_attention_diff"] > 0.1:
        recommendations.append("Version B shows significantly higher overall attention")
    elif differences["average_attention_diff"] < -0.1:
        recommendations.append("Version A shows significantly higher overall attention")

    if differences["above_fold_attention_diff"] > 0.05:
        recommendations.append("Version B has better above-the-fold attention")
    elif differences["above_fold_attention_diff"] < -0.05:
        recommendations.append("Version A has better above-the-fold attention")

    if differences["focal_points_count_diff"] > 2:
        recommendations.append("Version B has more focal points, potentially indicating better visual hierarchy")
    elif differences["focal_points_count_diff"] < -2:
        recommendations.append("Version A has more focal points, potentially indicating better visual hierarchy")

    if not recommendations:
        recommendations.append("Both versions show similar attention patterns")

    return {
        "comparison_id": str(uuid.uuid4()),
        "version_a_id": version_a_id,
        "version_b_id": version_b_id,
        "differences": differences,
        "recommendations": recommendations
    }