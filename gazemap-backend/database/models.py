from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, JSON, ForeignKey, Text, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, backref
from sqlalchemy.sql import func
from datetime import datetime
import secrets

Base = declarative_base()

class User(Base):
    """User account model."""
    __tablename__ = "users"
    
    id = Column(String(36), primary_key=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    api_key = Column(String(64), unique=True, nullable=False, index=True)
    plan = Column(String(20), default="free")  # free, pro, enterprise
    daily_limit = Column(Integer, default=10)
    monthly_limit = Column(Integer, default=300)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    jobs = relationship("Job", back_populates="user", cascade="all, delete-orphan")
    projects = relationship("Project", back_populates="owner", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, plan={self.plan})>"
    
    @staticmethod
    def generate_api_key():
        """Generate secure API key."""
        return secrets.token_urlsafe(48)

class Job(Base):
    """Heatmap generation job model."""
    __tablename__ = "jobs"
    
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    status = Column(String(20), default="pending", index=True)  # pending, processing, completed, failed
    progress = Column(Integer, default=0)  # 0-100
    input_data = Column(JSON, nullable=False)
    error_message = Column(Text, nullable=True)
    processing_time_seconds = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="jobs")
    result = relationship("HeatmapResult", back_populates="job", uselist=False, cascade="all, delete-orphan")
    
    # Indexes
    __table_args__ = (
        Index('idx_user_created', 'user_id', 'created_at'),
        Index('idx_status_created', 'status', 'created_at'),
    )
    
    def __repr__(self):
        return f"<Job(id={self.id}, status={self.status}, user_id={self.user_id})>"

class HeatmapResult(Base):
    """Heatmap generation result model."""
    __tablename__ = "heatmap_results"

    id = Column(String(36), primary_key=True)
    job_id = Column(String(36), ForeignKey("jobs.id"), nullable=False, unique=True, index=True)
    version_id = Column(String(36), ForeignKey("design_versions.id"), nullable=True, index=True)
    heatmap_url = Column(String(512), nullable=False)  # S3 URL
    thumbnail_url = Column(String(512), nullable=True)
    element_scores = Column(JSON, nullable=False)  # List of detected elements with scores
    focal_points = Column(JSON, nullable=False)  # Top focal points
    scan_path = Column(JSON, nullable=False)  # Predicted scan path
    metrics = Column(JSON, nullable=False)  # Aggregate metrics
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    job = relationship("Job", back_populates="result")
    version = relationship("DesignVersion", foreign_keys=[version_id])

    def __repr__(self):
        return f"<HeatmapResult(id={self.id}, job_id={self.job_id})>"

class Project(Base):
    """Project model for organizing design analyses."""
    __tablename__ = "projects"

    id = Column(String(36), primary_key=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    owner_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    is_public = Column(Boolean, default=False)
    settings = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    owner = relationship("User", back_populates="projects")
    versions = relationship("DesignVersion", back_populates="project", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Project(id={self.id}, name={self.name}, owner_id={self.owner_id})>"

class DesignVersion(Base):
    """Design version model for version control within projects."""
    __tablename__ = "design_versions"

    id = Column(String(36), primary_key=True)
    project_id = Column(String(36), ForeignKey("projects.id"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    image_url = Column(String(512), nullable=False)
    thumbnail_url = Column(String(512), nullable=True)
    analysis_id = Column(String(36), ForeignKey("heatmap_results.id"), nullable=True, index=True)
    created_by = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    parent_version_id = Column(String(36), nullable=True)
    branch_name = Column(String(50), default="main")
    tags = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    project = relationship("Project", back_populates="versions")
    creator = relationship("User", foreign_keys=[created_by])
    analysis_result = relationship("HeatmapResult", foreign_keys=[analysis_id], primaryjoin="DesignVersion.analysis_id == HeatmapResult.id", uselist=False)

    def __repr__(self):
        return f"<DesignVersion(id={self.id}, name={self.name}, project_id={self.project_id})>"

class APILog(Base):
    """API request logging for analytics and debugging."""
    __tablename__ = "api_logs"

    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=True, index=True)
    endpoint = Column(String(255), nullable=False, index=True)
    method = Column(String(10), nullable=False)
    status_code = Column(Integer, nullable=False)
    response_time_ms = Column(Float, nullable=False)
    ip_address = Column(String(45), nullable=True)

class CollaborationSession(Base):
    """Active collaboration session for real-time project collaboration."""
    __tablename__ = "collaboration_sessions"

    id = Column(String(36), primary_key=True)
    project_id = Column(String(36), ForeignKey("projects.id"), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    socket_id = Column(String(36), nullable=False, index=True)
    joined_at = Column(DateTime(timezone=True), server_default=func.now())
    last_activity = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    project = relationship("Project")
    user = relationship("User")

    def __repr__(self):
        return f"<CollaborationSession(id={self.id}, project_id={self.project_id}, user_id={self.user_id})>"

class Comment(Base):
    """Threaded comments on design versions."""
    __tablename__ = "comments"

    id = Column(String(36), primary_key=True)
    project_id = Column(String(36), ForeignKey("projects.id"), nullable=False, index=True)
    version_id = Column(String(36), ForeignKey("design_versions.id"), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    parent_comment_id = Column(String(36), ForeignKey("comments.id"), nullable=True, index=True)
    text = Column(Text, nullable=False)
    x_position = Column(Float, nullable=False)  # X coordinate on the design
    y_position = Column(Float, nullable=False)  # Y coordinate on the design
    is_resolved = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    project = relationship("Project")
    version = relationship("DesignVersion")
    user = relationship("User")
    replies = relationship("Comment", backref=backref('parent', remote_side=id), cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Comment(id={self.id}, version_id={self.version_id}, user_id={self.user_id})>"

class UserPresence(Base):
    """User presence tracking for real-time collaboration."""
    __tablename__ = "user_presence"

    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    project_id = Column(String(36), ForeignKey("projects.id"), nullable=False, index=True)
    socket_id = Column(String(36), nullable=False, index=True)
    cursor_x = Column(Float, nullable=True)
    cursor_y = Column(Float, nullable=True)
    is_online = Column(Boolean, default=True)
    last_seen = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User")
    project = relationship("Project")

    def __repr__(self):
        return f"<UserPresence(id={self.id}, user_id={self.user_id}, project_id={self.project_id})>"
