# AI Agent Plan: Backend Code Migration

**Objective**: Move all backend-related files and directories into a new top-level directory named `gazemap-backend`.

This plan is designed to be executed by an AI agent. Each step is granular and includes verification commands.

---

### Step 1: Create the `gazemap-backend` Directory

1.  **Action**: Create a new directory named `gazemap-backend` in the project root.
    ```bash
    mkdir gazemap-backend
    ```

2.  **Verification**: Confirm that the directory was created successfully.
    ```bash
    ls -F | grep "gazemap-backend/"
    ```
    *Expected Output*: `gazemap-backend/`

---

### Step 2: Move Core Backend Directories

1.  **Action**: Move the `api` directory into `gazemap-backend`.
    ```bash
    mv api gazemap-backend/
    ```

2.  **Action**: Move the `database` directory into `gazemap-backend`.
    ```bash
    mv database gazemap-backend/
    ```

3.  **Action**: Move the `migrations` directory into `gazemap-backend`.
    ```bash
    mv migrations gazemap-backend/
    ```

4.  **Action**: Move the `services` directory into `gazemap-backend`.
    ```bash
    mv services gazemap-backend/
    ```

5.  **Action**: Move the `tests` directory into `gazemap-backend`.
    ```bash
    mv tests gazemap-backend/
    ```

6.  **Verification**: List the contents of `gazemap-backend` to ensure all directories were moved.
    ```bash
    ls -F gazemap-backend/
    ```
    *Expected Output*: Should contain `api/`, `database/`, `migrations/`, `services/`, and `tests/`.

---

### Step 3: Move Backend-Related Root Files

1.  **Action**: Move the following files from the root directory into the `gazemap-backend` directory.
    ```bash
    mv alembic.ini gazemap-backend/
    mv logging_config.py gazemap-backend/
    mv logging.json gazemap-backend/
    mv pytest.ini gazemap-backend/
    mv requirements.txt gazemap-backend/
    mv dev.sh gazemap-backend/
    mv prod.sh gazemap-backend/
    mv run-dev.sh gazemap-backend/
    ```

2.  **Verification**: List the contents of `gazemap-backend` again to confirm the files were moved.
    ```bash
    ls gazemap-backend/
    ```
    *Expected Output*: Should show the files moved in the previous step.

---

### Step 4: Update Paths in Configuration Files

This is a critical step. Carefully read and update the following files.

#### 4.1: `Dockerfile`

1.  **Action**: Read the `Dockerfile`.
2.  **Analysis**: Identify all `COPY` and `ADD` commands that reference the moved files and directories.
3.  **Action**: For each identified command, prepend `gazemap-backend/` to the source path.

    *Example*:
    -   `COPY requirements.txt .` becomes `COPY gazemap-backend/requirements.txt .`
    -   `COPY api /app/api` becomes `COPY gazemap-backend/api /app/api`
    -   `COPY . .` should be carefully evaluated. If the build context is changed (see next step), this might not need to change.

#### 4.2: `docker-compose.*.yml` Files

1.  **Action**: Read `docker-compose.yml`, `docker-compose.override.yml`, and `docker-compose.prod.yml`.
2.  **Analysis**: Locate the service definition for the backend API (it might be named `api`, `backend`, or `web`).
3.  **Action**: Modify the `build` context for the backend service.
    *   Change `context: .` to `context: ./gazemap-backend`.
4.  **Action**: Modify the `volumes` for the backend service. Prepend `gazemap-backend/` to any local paths.
    *Example*:
    -   `./api:/app/api` becomes `./gazemap-backend/api:/app/api`
    -   `./services:/app/services` becomes `./gazemap-backend/services:/app/services`

#### 4.3: `.github/workflows/ci.yml`

1.  **Action**: Read the `.github/workflows/ci.yml` file.
2.  **Analysis**: Look for the job that runs the backend tests.
3.  **Action**: Adjust the `working-directory` for any steps that run backend commands.
    *   Add `working-directory: ./gazemap-backend` to steps that run `pip install`, `pytest`, etc.
    *Example*:
    ```yaml
    - name: Install dependencies
      run: pip install -r requirements.txt
      working-directory: ./gazemap-backend # Add this line

    - name: Test with pytest
      run: pytest
      working-directory: ./gazemap-backend # Add this line
    ```

---

### Step 5: Final Verification

1.  **Action**: After all paths have been updated, attempt to build the backend service using Docker Compose. This will verify that the `Dockerfile` and `docker-compose.yml` changes are correct.
    ```bash
    docker-compose build api # Or the name of your backend service
    ```
    *Expected Behavior*: The Docker image should build successfully without any "file not found" errors.

2.  **Action**: Run the backend tests to ensure the application logic is still functioning correctly.
    ```bash
    docker-compose run --rm api pytest # Or the name of your backend service
    ```
    *Expected Behavior*: All tests should pass.

---

This plan provides a complete, step-by-step guide for the migration. Proceed with each action and verify carefully.
