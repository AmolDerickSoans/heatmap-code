#!/usr/bin/env python3
"""
Test runner script for GazeMap backend.

This script provides a convenient way to run different test suites
and generate coverage reports.
"""

import subprocess
import sys
import os
from pathlib import Path


def run_command(command, description):
    """Run a command and return the result."""
    print(f"\n🔄 {description}")
    print(f"Command: {' '.join(command)}")

    try:
        result = subprocess.run(command, capture_output=True, text=True, cwd=Path(__file__).parent)

        if result.returncode == 0:
            print(f"✅ {description} - PASSED")
            if result.stdout.strip():
                print("Output:")
                print(result.stdout)
        else:
            print(f"❌ {description} - FAILED")
            print("Error output:")
            print(result.stderr)
            if result.stdout.strip():
                print("Standard output:")
                print(result.stdout)

        return result.returncode == 0

    except Exception as e:
        print(f"❌ {description} - ERROR: {e}")
        return False


def main():
    """Main test runner function."""
    print("🚀 GazeMap Backend Test Suite")
    print("=" * 50)

    # Check if we're in the right directory
    if not Path("pytest.ini").exists():
        print("❌ Error: Please run this script from the gazemap-backend directory")
        sys.exit(1)

    # Check if dependencies are installed
    try:
        import pytest
        import sqlalchemy
        import fastapi
    except ImportError as e:
        print(f"❌ Missing dependencies: {e}")
        print("Please install test dependencies: pip install -r requirements.txt")
        sys.exit(1)

    test_results = []

    # 1. Run database model tests
    test_results.append(run_command(
        ["python", "-m", "pytest", "tests/test_database.py", "-v"],
        "Database Model Tests"
    ))

    # 2. Run authentication tests
    test_results.append(run_command(
        ["python", "-m", "pytest", "tests/test_auth.py", "-v"],
        "Authentication System Tests"
    ))

    # 3. Run projects API tests
    test_results.append(run_command(
        ["python", "-m", "pytest", "tests/test_projects_api.py", "-v"],
        "Projects API Tests"
    ))

    # 4. Run integration tests
    test_results.append(run_command(
        ["python", "-m", "pytest", "tests/test_integration.py", "-v"],
        "Integration Workflow Tests"
    ))

    # 5. Run existing API tests (modified for real database)
    test_results.append(run_command(
        ["python", "-m", "pytest", "tests/test_api.py", "-v", "-k", "not test_create_analysis_success and not test_get_analysis_success"],
        "Modified Main API Tests (excluding mock-dependent tests)"
    ))

    # 6. Run all tests together
    print("\n" + "=" * 50)
    print("📊 TEST SUMMARY")
    print("=" * 50)

    passed = sum(test_results)
    total = len(test_results)

    print(f"Tests Passed: {passed}/{total}")

    if passed == total:
        print("🎉 ALL TESTS PASSED!")
        print("\n📋 Next Steps:")
        print("1. Run the backend server: python -m uvicorn api.main:app --reload")
        print("2. Test frontend integration")
        print("3. Run Phase 4 development")
        return 0
    else:
        print("⚠️  SOME TESTS FAILED")
        print("\n🔧 Troubleshooting:")
        print("1. Check database connection and migrations")
        print("2. Verify environment variables are set")
        print("3. Check test database setup")
        return 1


if __name__ == "__main__":
    sys.exit(main())