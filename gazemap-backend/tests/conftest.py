import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from typing import Generator

from database.models import Base, User, Project, DesignVersion, Job, HeatmapResult
from database.connection import get_db
from api.main import app


# Test database URL - using SQLite for testing
TEST_DATABASE_URL = "sqlite:///./test.db"


@pytest.fixture(scope="session")
def engine():
    """Create test database engine."""
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="session")
def TestingSessionLocal(engine):
    """Create test session factory."""
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session(engine, TestingSessionLocal) -> Generator[Session, None, None]:
    """Create test database session."""
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="function")
def client(db_session) -> Generator[TestClient, None, None]:
    """Create test client with database session override."""

    def override_get_db():
        return db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def test_user(db_session) -> User:
    """Create a test user."""
    user = User(
        id="test_user_id",
        email="test@example.com",
        api_key="test_api_key_123456789012345678901234567890",
        plan="free",
        daily_limit=10,
        monthly_limit=300,
        is_active=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture(scope="function")
def test_project(db_session, test_user) -> Project:
    """Create a test project."""
    project = Project(
        id="test_project_id",
        name="Test Project",
        description="A test project",
        owner_id=test_user.id,
        is_public=False,
        settings={}
    )
    db_session.add(project)
    db_session.commit()
    db_session.refresh(project)
    return project


@pytest.fixture(scope="function")
def test_version(db_session, test_project, test_user) -> DesignVersion:
    """Create a test design version."""
    version = DesignVersion(
        id="test_version_id",
        project_id=test_project.id,
        name="Test Version",
        description="A test version",
        image_url="https://example.com/test.png",
        created_by=test_user.id,
        branch_name="main",
        tags=["test"]
    )
    db_session.add(version)
    db_session.commit()
    db_session.refresh(version)
    return version


@pytest.fixture(scope="function")
def test_job(db_session, test_user) -> Job:
    """Create a test job."""
    job = Job(
        id="test_job_id",
        user_id=test_user.id,
        status="pending",
        progress=0,
        input_data={"image_url": "https://example.com/test.png"},
        error_message=None,
        processing_time_seconds=None
    )
    db_session.add(job)
    db_session.commit()
    db_session.refresh(job)
    return job