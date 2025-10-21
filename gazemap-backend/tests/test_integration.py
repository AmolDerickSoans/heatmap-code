import pytest


class TestIntegrationWorkflows:
    """Test complete user workflows from end to end."""

    def test_complete_project_workflow(self, client, test_user):
        """Test complete project creation and management workflow."""
        # 1. Create a project
        project_data = {
            "name": "Integration Test Project",
            "description": "Testing complete workflow",
            "is_public": False
        }

        create_response = client.post(
            "/api/v1/projects/",
            json=project_data,
            headers={"Authorization": f"Bearer {test_user.api_key}"}
        )

        assert create_response.status_code == 200
        project = create_response.json()
        project_id = project["id"]

        # 2. List projects and verify our project is there
        list_response = client.get(
            "/api/v1/projects/",
            headers={"Authorization": f"Bearer {test_user.api_key}"}
        )

        assert list_response.status_code == 200
        projects = list_response.json()
        project_ids = [p["id"] for p in projects]
        assert project_id in project_ids

        # 3. Get the specific project
        get_response = client.get(
            f"/api/v1/projects/{project_id}",
            headers={"Authorization": f"Bearer {test_user.api_key}"}
        )

        assert get_response.status_code == 200
        retrieved_project = get_response.json()
        assert retrieved_project["id"] == project_id
        assert retrieved_project["name"] == "Integration Test Project"

        # 4. Update the project
        update_data = {
            "name": "Updated Integration Project",
            "description": "Updated description"
        }

        update_response = client.put(
            f"/api/v1/projects/{project_id}",
            json=update_data,
            headers={"Authorization": f"Bearer {test_user.api_key}"}
        )

        assert update_response.status_code == 200
        updated_project = update_response.json()
        assert updated_project["name"] == "Updated Integration Project"

        # 5. Create a version for the project
        version_data = {
            "name": "Version 1.0",
            "description": "First version",
            "image_url": "https://example.com/design.png",
            "branch_name": "main",
            "tags": ["design", "ui"]
        }

        version_response = client.post(
            f"/api/v1/projects/{project_id}/versions",
            json=version_data,
            headers={"Authorization": f"Bearer {test_user.api_key}"}
        )

        assert version_response.status_code == 200
        version = version_response.json()
        version_id = version["id"]

        # 6. List versions
        versions_response = client.get(
            f"/api/v1/projects/{project_id}/versions",
            headers={"Authorization": f"Bearer {test_user.api_key}"}
        )

        assert versions_response.status_code == 200
        versions = versions_response.json()
        assert len(versions) >= 1
        version_ids = [v["id"] for v in versions]
        assert version_id in version_ids

        # 7. Get specific version
        get_version_response = client.get(
            f"/api/v1/projects/{project_id}/versions/{version_id}",
            headers={"Authorization": f"Bearer {test_user.api_key}"}
        )

        assert get_version_response.status_code == 200
        retrieved_version = get_version_response.json()
        assert retrieved_version["id"] == version_id
        assert retrieved_version["project_id"] == project_id

        # 8. Check that project now shows version_count = 1
        get_project_again = client.get(
            f"/api/v1/projects/{project_id}",
            headers={"Authorization": f"Bearer {test_user.api_key}"}
        )

        assert get_project_again.status_code == 200
        project_with_version = get_project_again.json()
        assert project_with_version["version_count"] == 1

        # 9. Clean up - delete the project
        delete_response = client.delete(
            f"/api/v1/projects/{project_id}",
            headers={"Authorization": f"Bearer {test_user.api_key}"}
        )

        assert delete_response.status_code == 200

        # 10. Verify project is deleted
        final_get = client.get(
            f"/api/v1/projects/{project_id}",
            headers={"Authorization": f"Bearer {test_user.api_key}"}
        )

        assert final_get.status_code == 404

    def test_user_isolation(self, client, test_user):
        """Test that users can only access their own data."""
        # Create a project for test_user
        project_data = {
            "name": "User Isolation Test",
            "description": "Testing user data isolation"
        }

        create_response = client.post(
            "/api/v1/projects/",
            json=project_data,
            headers={"Authorization": f"Bearer {test_user.api_key}"}
        )

        assert create_response.status_code == 200
        project = create_response.json()

        # Try to access with wrong API key (simulate different user)
        wrong_key = "wrong_api_key_123456789012345678901234567890"

        # Should not be able to list projects
        list_response = client.get(
            "/api/v1/projects/",
            headers={"Authorization": f"Bearer {wrong_key}"}
        )

        assert list_response.status_code == 401

        # Should not be able to get specific project
        get_response = client.get(
            f"/api/v1/projects/{project['id']}",
            headers={"Authorization": f"Bearer {wrong_key}"}
        )

        assert get_response.status_code == 401

        # Clean up
        delete_response = client.delete(
            f"/api/v1/projects/{project['id']}",
            headers={"Authorization": f"Bearer {test_user.api_key}"}
        )

        assert delete_response.status_code == 200

    def test_concurrent_operations(self, client, test_user):
        """Test concurrent operations on the same project."""
        # Create a project
        project_data = {"name": "Concurrent Test Project"}
        create_response = client.post(
            "/api/v1/projects/",
            json=project_data,
            headers={"Authorization": f"Bearer {test_user.api_key}"}
        )

        assert create_response.status_code == 200
        project = create_response.json()
        project_id = project["id"]

        # Create multiple versions concurrently (in sequence for test)
        version_names = ["Version A", "Version B", "Version C"]

        created_versions = []
        for name in version_names:
            version_data = {
                "name": name,
                "image_url": f"https://example.com/{name.lower().replace(' ', '')}.png"
            }

            response = client.post(
                f"/api/v1/projects/{project_id}/versions",
                json=version_data,
                headers={"Authorization": f"Bearer {test_user.api_key}"}
            )

            assert response.status_code == 200
            created_versions.append(response.json())

        # Verify all versions were created
        list_response = client.get(
            f"/api/v1/projects/{project_id}/versions",
            headers={"Authorization": f"Bearer {test_user.api_key}"}
        )

        assert list_response.status_code == 200
        versions = list_response.json()
        assert len(versions) == len(version_names)

        # Verify project version count is updated
        get_project = client.get(
            f"/api/v1/projects/{project_id}",
            headers={"Authorization": f"Bearer {test_user.api_key}"}
        )

        assert get_project.status_code == 200
        project_data = get_project.json()
        assert project_data["version_count"] == len(version_names)

        # Clean up
        client.delete(
            f"/api/v1/projects/{project_id}",
            headers={"Authorization": f"Bearer {test_user.api_key}"}
        )

    def test_error_handling_and_recovery(self, client, test_user):
        """Test error handling and system recovery."""
        # Test invalid project data
        invalid_project_data = {
            "name": "",  # Empty name should fail validation
            "description": "Invalid project"
        }

        response = client.post(
            "/api/v1/projects/",
            json=invalid_project_data,
            headers={"Authorization": f"Bearer {test_user.api_key}"}
        )

        # Should fail validation (exact status code depends on Pydantic config)
        assert response.status_code >= 400

        # Test accessing non-existent project
        response = client.get(
            "/api/v1/projects/nonexistent_project_id",
            headers={"Authorization": f"Bearer {test_user.api_key}"}
        )

        assert response.status_code == 404

        # Test creating version for non-existent project
        version_data = {
            "name": "Version for Missing Project",
            "image_url": "https://example.com/test.png"
        }

        response = client.post(
            "/api/v1/projects/nonexistent_project_id/versions",
            json=version_data,
            headers={"Authorization": f"Bearer {test_user.api_key}"}
        )

        assert response.status_code == 404

        # Verify system is still functional after errors
        valid_project_data = {
            "name": "Recovery Test Project",
            "description": "Testing system recovery after errors"
        }

        response = client.post(
            "/api/v1/projects/",
            json=valid_project_data,
            headers={"Authorization": f"Bearer {test_user.api_key}"}
        )

        assert response.status_code == 200

        # Clean up
        project = response.json()
        client.delete(
            f"/api/v1/projects/{project['id']}",
            headers={"Authorization": f"Bearer {test_user.api_key}"}
        )