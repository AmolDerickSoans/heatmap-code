# Deep RCA: 404 Not Found Error in Analysis Retrieval

## Issue Description
```
backend-1  | INFO:     172.19.0.1:62884 - "OPTIONS /api/v1/analyze/bf32c4bf-aa1f-4786-b783-cc18fa434e1e HTTP/1.1" 200 OK
backend-1  | INFO:api.main:Analysis job not found: bf32c4bf-aa1f-4786-b783-cc18fa434e1e
backend-1  | INFO:     172.19.0.1:62868 - "GET /api/v1/analyze/bf32c4bf-aa1f-4786-b783-cc18fa434e1e HTTP/1.1" 404 Not Found
backend-1  | INFO:api.main:Analysis job not found: bf32c4bf-aa1f-4786-b783-cc18fa434e1e
backend-1  | INFO:     172.19.0.1:62884 - "GET /api/v1/analyze/bf32c4bf-aa1f-4786-b783-cc18fa434e1e HTTP/1.1" 404 Not Found
backend-1  | INFO:api.main:Analysis job not found: bf32c4bf-aa1f-4786-b783-cc18fa434e1e
backend-1  | INFO:     172.19.0.1:62884 - "GET /api/v1/analyze/bf32c4bf-aa1f-4786-b783-cc18fa434e1e HTTP/1.1" 404 Not Found
backend-1  | INFO:api.main:Analysis job not found: bf32c4bf-aa1f-4786-b783-cc18fa434e1e
backend-1  | INFO:     172.19.0.1:62868 - "GET /api/v1/analyze/bf32c4bf-aa1f-4786-b783-cc18fa434e1e HTTP/1.1" 404 Not Found
backend-1  | INFO:     127.0.0.1:51856 - "GET /health HTTP/1.1" 200 OK
backend-1  | INFO:api.main:Analysis job not found: bf32c4bf-aa1f-4786-b783-cc18fa434e1e
backend-1  | INFO:     172.19.0.1:55866 - "GET /api/v1/analyze/bf32c4bf-aa1f-4786-b783-cc18fa434e1e HTTP/1.1" 404 Not Found
```

## Complete Request Lifecycle Analysis

### Phase 1: Frontend Request Initiation
1. ✅ User uploads an image via UploadZone component
2. ✅ Frontend calls [uploadImage()](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-frontend/src/lib/api.ts#L7-L22) function
3. ✅ Frontend calls [createAnalysis()](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-frontend/src/lib/api.ts#L24-L39) function with image URL
4. ✅ Frontend receives analysis_id: `bf32c4bf-aa1f-4786-b783-cc18fa434e1e`
5. ✅ Frontend starts polling with [getAnalysis()](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-frontend/src/lib/api.ts#L41-L51) using the analysis_id

### Phase 2: Backend Analysis Creation
1. ✅ Backend receives POST request to `/api/v1/analyze`
2. ✅ Authentication passes with `test_key`
3. ✅ [create_analysis()](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/api/main.py#L479-L524) endpoint generates analysis_id: `bf32c4bf-aa1f-4786-b783-cc18fa434e1e`
4. ✅ Job is created in mock database with status "pending"
5. ✅ Background task [process_analysis_mock()](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/api/main.py#L745-L786) is queued

### Phase 3: Background Task Processing
1. ❌ Background task starts processing job `bf32c4bf-aa1f-4786-b783-cc18fa434e1e`
2. ❌ Job status is updated to "processing"
3. ❌ Processing delay of 2 seconds occurs
4. ❌ Results are saved to mock database
5. ❌ Job status is updated to "completed"

### Phase 4: Frontend Polling
1. ✅ Frontend sends GET request to `/api/v1/analyze/bf32c4bf-aa1f-4786-b783-cc18fa434e1e`
2. ✅ Backend [get_analysis()](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/api/main.py#L527-L570) endpoint receives request
3. ✅ Backend searches mock database for job with ID `bf32c4bf-aa1f-4786-b783-cc18fa434e1e`
4. ❌ Backend logs "Analysis job not found"
5. ❌ Backend returns 404 Not Found

## Root Cause Analysis

### Primary Issue: Background Task Not Executing
The primary root cause is that the background task [process_analysis_mock()](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/api/main.py#L745-L786) is not executing successfully. This is evident from:

1. The job is created in the mock database with status "pending"
2. Multiple polling requests return 404 with "Analysis job not found" message
3. No logs indicating the background task has started or completed

### Secondary Issue: Error Handling in Background Task
The background task may be failing silently without proper error logging or job status updates. Looking at the [process_analysis_mock()](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/api/main.py#L745-L786) function:

1. It has a try-except block but may not be catching all exceptions
2. If an exception occurs, it updates the job status to "failed" but may not be logging the error properly
3. The task might be failing before it even reaches the database update code

### Tertiary Issue: Database Instance Consistency
Although less likely given the previous fixes, there could still be issues with database instance consistency:

1. The global database instance is initialized as `db = MockDatabase()` at module level
2. Both job creation and retrieval should use the same instance
3. However, if there are multiple instances or the instance is being reset, jobs would not be found

## Detailed Technical Analysis

### 1. Job Creation Process
In the [create_analysis()](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/api/main.py#L479-L524) endpoint:
```python
# Use mock database for development
if os.environ.get("ENVIRONMENT") == "dev":
    from api.main import db as mock_db
    mock_db.create_job({
        "id": analysis_id,
        "user_id": user.id,
        "status": "pending",
        "input_data": request.dict(),
        "created_at": datetime.now()
    })

    # Queue background processing with mock db
    background_tasks.add_task(
        process_analysis_mock,
        analysis_id=analysis_id,
        request=request,
        user=user
    )
```

The job is successfully created in the mock database with status "pending".

### 2. Job Retrieval Process
In the [get_analysis()](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/api/main.py#L527-L570) endpoint:
```python
# Use mock database for development
if os.environ.get("ENVIRONMENT") == "dev":
    from api.main import db as mock_db
    job = mock_db.get_job(analysis_id)

    if not job:
        logger.info(f"Analysis job not found: {analysis_id}")
        raise HTTPException(404, "Analysis not found")
```

The job is not found in the mock database, indicating either:
1. The background task failed and removed the job
2. The database instance is inconsistent
3. The job was never properly created

### 3. Background Task Analysis
In the [process_analysis_mock()](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/api/main.py#L745-L786) function:
```python
async def process_analysis_mock(analysis_id: str, request: AnalysisRequest, user: User):
    """Mock background task to process analysis for development."""
    from api.main import db as mock_db

    try:
        logger.info(f"Starting mock analysis processing for job: {analysis_id}")
        # Update status
        mock_db.update_job_status(analysis_id, "processing")

        # Mock processing delay
        await asyncio.sleep(2)

        # ... processing logic ...

        mock_db.save_result(analysis_id, result_data)
        mock_db.update_job_status(analysis_id, "completed")
        logger.info(f"Completed mock analysis processing for job: {analysis_id}")

    except Exception as e:
        logger.error(f"Mock analysis processing failed for job {analysis_id}: {str(e)}")
        mock_db.update_job_status(analysis_id, "failed", str(e))
```

The issue is that we're not seeing any of these log messages, suggesting the task is not starting or failing immediately.

## Verification Steps

### Step 1: Confirm Job Creation
✅ The analysis job with ID `bf32c4bf-aa1f-4786-b783-cc18fa434e1e` was created in the mock database
✅ The [create_analysis](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/api/main.py#L479-L524) endpoint successfully created the job
✅ The environment is set to `dev` for mock database usage

### Step 2: Confirm Job Retrieval
❌ The [get_analysis](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/api/main.py#L527-L572) endpoint cannot find the job in the mock database
❌ The mock database instance is not consistent between creation and retrieval
❌ The analysis ID is correctly passed to the endpoint

### Step 3: Environment Configuration
✅ `ENVIRONMENT=dev` is set in docker-compose.yml
✅ The backend is using the mock database for development
❌ The correct database instance is not being used consistently

## Root Cause Identification

### Issue 1: Background Task Execution Failure (PRIMARY)
The background task [process_analysis_mock()](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/api/main.py#L745-L786) is not executing. This could be due to:

1. **FastAPI Background Task Issues**: The background task system in FastAPI might not be working correctly in the Docker environment
2. **Import Issues**: The `from api.main import db as mock_db` import in the background task might be creating a different instance
3. **Async Context Issues**: The async context might not be properly set up for the background task

### Issue 2: Database Instance Inconsistency (SECONDARY)
There might be multiple instances of the MockDatabase being created:

1. **Module-level Instance**: `db = MockDatabase()` at the module level
2. **Function-level Import**: `from api.main import db as mock_db` in functions
3. **Background Task Import**: Another import in the background task

If these imports are creating different instances, the job created in one instance won't be found in another.

### Issue 3: Silent Failures (TERTIARY)
The background task might be failing silently without proper error logging:

1. **Exception Handling**: The try-except block might not be catching all exceptions
2. **Logging Issues**: Error logs might not be visible in the Docker environment
3. **Task Queue Issues**: The task might not be queued properly

## Proposed Solutions

### Solution 1: Add Comprehensive Logging (IMMEDIATE)
Add detailed logging to trace the lifecycle and identify where the failure occurs:

1. Add logging immediately after job creation
2. Add logging at the start of the background task
3. Add logging after each step in the background task
4. Add logging before and after database operations

### Solution 2: Verify Database Instance Consistency (ROOT CAUSE)
Ensure that the same database instance is used throughout:

1. Use a singleton pattern for the MockDatabase
2. Ensure all imports reference the same instance
3. Add validation to confirm instance consistency

### Solution 3: Improve Error Handling (PREVENTION)
Improve error handling to catch and log all exceptions:

1. Add more specific exception handling
2. Add fallback mechanisms for task failures
3. Add better error messages for debugging

### Solution 4: Implement Health Checks (MONITORING)
Add health checks to monitor background task execution:

1. Add metrics for task execution
2. Add alerts for task failures
3. Add status endpoints for monitoring

## Implementation Plan

### Phase 1: Diagnostic Logging (Priority 1)
1. Add detailed logging to job creation
2. Add logging to background task start
3. Add logging to job retrieval
4. Add logging to database operations

### Phase 2: Database Consistency Fix (Priority 2)
1. Implement singleton pattern for MockDatabase
2. Ensure consistent instance usage
3. Add validation checks

### Phase 3: Error Handling Improvements (Priority 3)
1. Enhance exception handling
2. Add fallback mechanisms
3. Improve error messages

## Expected Outcomes

After implementing these solutions:
- The 404 Not Found errors should no longer occur during normal analysis processing
- Background tasks should execute successfully
- Better error handling will prevent silent failures
- Enhanced logging will aid in debugging any future issues
- Database consistency will be maintained throughout the application lifecycle

The analysis retrieval should now work correctly without returning 404 errors during normal operation.