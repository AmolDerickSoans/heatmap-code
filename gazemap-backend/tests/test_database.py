import pytest
from sqlalchemy.exc import IntegrityError
from database.models import User, Project, DesignVersion, Job, HeatmapResult


class TestDatabaseModels:
    """Test database models and relationships."""

    def test_user_creation(self, db_session):
        """Test user model creation."""
        user = User(
            id="test_user_1",
            email="test@example.com",
            api_key="test_key_123456789012345678901234567890",
            plan="free",
            daily_limit=10,
            monthly_limit=300,
            is_active=True
        )
        db_session.add(user)
        db_session.commit()

        # Verify user was created
        assert user.id == "test_user_1"
        assert user.email == "test@example.com"
        assert user.plan == "free"
        assert user.is_active is True

    def test_user_api_key_uniqueness(self, db_session, test_user):
        """Test API key uniqueness constraint."""
        duplicate_user = User(
            id="test_user_2",
            email="test2@example.com",
            api_key="test_api_key_123456789012345678901234567890",  # Same as test_user
            plan="free",
            daily_limit=10,
            monthly_limit=300,
            is_active=True
        )
        db_session.add(duplicate_user)

        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_user_email_uniqueness(self, db_session, test_user):
        """Test email uniqueness constraint."""
        duplicate_user = User(
            id="test_user_2",
            email="test@example.com",  # Same as test_user
            api_key="different_key_123456789012345678901234567890",
            plan="free",
            daily_limit=10,
            monthly_limit=300,
            is_active=True
        )
        db_session.add(duplicate_user)

        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_project_creation(self, db_session, test_user):
        """Test project model creation."""
        project = Project(
            id="test_project_1",
            name="Test Project",
            description="A test project",
            owner_id=test_user.id,
            is_public=False,
            settings={"theme": "dark"}
        )
        db_session.add(project)
        db_session.commit()

        assert project.id == "test_project_1"
        assert project.name == "Test Project"
        assert project.owner_id == test_user.id
        assert project.is_public is False

    def test_project_user_relationship(self, db_session, test_user, test_project):
        """Test project-user relationship."""
        # Test forward relationship (project.owner)
        assert test_project.owner.id == test_user.id
        assert test_project.owner.email == test_user.email

        # Test reverse relationship (user.projects)
        assert len(test_user.projects) == 1
        assert test_user.projects[0].id == test_project.id

    def test_design_version_creation(self, db_session, test_project, test_user):
        """Test design version model creation."""
        version = DesignVersion(
            id="test_version_1",
            project_id=test_project.id,
            name="Version 1",
            description="First version",
            image_url="https://example.com/image.png",
            created_by=test_user.id,
            branch_name="main",
            tags=["ui", "mobile"]
        )
        db_session.add(version)
        db_session.commit()

        assert version.id == "test_version_1"
        assert version.project_id == test_project.id
        assert version.created_by == test_user.id
        assert version.branch_name == "main"
        assert version.tags == ["ui", "mobile"]

    def test_design_version_relationships(self, db_session, test_project, test_user, test_version):
        """Test design version relationships."""
        # Test project.versions relationship
        assert len(test_project.versions) == 1
        assert test_project.versions[0].id == test_version.id

        # Test version.project relationship
        assert test_version.project.id == test_project.id
        assert test_version.project.name == test_project.name

        # Test version.creator relationship
        assert test_version.creator.id == test_user.id
        assert test_version.creator.email == test_user.email

    def test_job_creation(self, db_session, test_user):
        """Test job model creation."""
        job = Job(
            id="test_job_1",
            user_id=test_user.id,
            status="pending",
            progress=0,
            input_data={"image_url": "https://example.com/test.png"},
            error_message=None,
            processing_time_seconds=None
        )
        db_session.add(job)
        db_session.commit()

        assert job.id == "test_job_1"
        assert job.user_id == test_user.id
        assert job.status == "pending"
        assert job.progress == 0

    def test_job_user_relationship(self, db_session, test_user, test_job):
        """Test job-user relationship."""
        # Test forward relationship (job.user)
        assert test_job.user.id == test_user.id

        # Test reverse relationship (user.jobs)
        assert len(test_user.jobs) == 1
        assert test_user.jobs[0].id == test_job.id

    def test_heatmap_result_creation(self, db_session, test_job):
        """Test heatmap result model creation."""
        result = HeatmapResult(
            id="test_result_1",
            job_id=test_job.id,
            heatmap_url="https://s3.amazonaws.com/heatmap.png",
            thumbnail_url="https://s3.amazonaws.com/thumbnail.png",
            element_scores=[{"element": "button", "score": 0.8}],
            focal_points=[[100, 200], [150, 250]],
            scan_path=[[0, 0], [100, 100], [200, 200]],
            metrics={"avg_attention": 0.7, "total_elements": 5}
        )
        db_session.add(result)
        db_session.commit()

        assert result.id == "test_result_1"
        assert result.job_id == test_job.id
        assert result.heatmap_url == "https://s3.amazonaws.com/heatmap.png"
        assert len(result.element_scores) == 1
        assert len(result.focal_points) == 2

    def test_heatmap_result_relationship(self, db_session, test_job):
        """Test heatmap result-job relationship."""
        result = HeatmapResult(
            id="test_result_2",
            job_id=test_job.id,
            heatmap_url="https://s3.amazonaws.com/heatmap.png",
            element_scores=[],
            focal_points=[],
            scan_path=[],
            metrics={}
        )
        db_session.add(result)
        db_session.commit()

        # Test forward relationship (result.job)
        assert result.job.id == test_job.id

        # Test reverse relationship (job.result)
        assert test_job.result.id == result.id

    def test_version_with_analysis_result(self, db_session, test_version):
        """Test design version with analysis result relationship."""
        # Create a job and result linked to the version
        job = Job(
            id="version_job_1",
            user_id=test_version.creator.id,
            status="completed",
            progress=100,
            input_data={"version_id": test_version.id}
        )
        db_session.add(job)

        result = HeatmapResult(
            id="version_result_1",
            job_id=job.id,
            version_id=test_version.id,
            heatmap_url="https://s3.amazonaws.com/version_heatmap.png",
            element_scores=[],
            focal_points=[],
            scan_path=[],
            metrics={}
        )
        db_session.add(result)
        db_session.commit()

        # Link the result to the version via analysis_id
        test_version.analysis_id = result.id
        db_session.commit()
        db_session.refresh(test_version)

        # Test relationships
        assert result.version.id == test_version.id
        assert test_version.analysis_result.id == result.id

    def test_cascade_delete_user_projects(self, db_session, test_user, test_project):
        """Test cascade delete when user is deleted."""
        # Verify project exists
        assert db_session.query(Project).filter(Project.id == test_project.id).first() is not None

        # Delete user
        db_session.delete(test_user)
        db_session.commit()

        # Verify project was cascade deleted
        assert db_session.query(Project).filter(Project.id == test_project.id).first() is None

    def test_cascade_delete_project_versions(self, db_session, test_project, test_version):
        """Test cascade delete when project is deleted."""
        # Verify version exists
        assert db_session.query(DesignVersion).filter(DesignVersion.id == test_version.id).first() is not None

        # Delete project
        db_session.delete(test_project)
        db_session.commit()

        # Verify version was cascade deleted
        assert db_session.query(DesignVersion).filter(DesignVersion.id == test_version.id).first() is None