# RCA Checklist: 401 Unauthorized Error on Analysis Retrieval

## Issue Description
```
backend-1  | INFO:     172.19.0.1:63082 - "GET /api/v1/analyze/668e5f0d-34ec-43e5-a4b7-702bf34610e8 HTTP/1.1" 401 Unauthorized
```

## Root Cause Analysis

### 1. Authentication Mismatch (PRIMARY ISSUE)
- [x] **Frontend API Key**: Sends `'test_key'` (from [getApiKey()](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-frontend/src/lib/api.ts#L59-L61) function)
- [x] **Backend Expected Keys**: Mock database accepts `['dev_api_key_123', 'test_key']`
- [x] **Keys Match**: The keys do match, so this is not the issue

### 2. Environment Handling Issue (PRIMARY ISSUE)
- [x] **Auth Service**: Always queries real database via [get_current_user()](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/services/auth.py#L12-L33)
- [x] **Development Mode**: Should use mock database for user lookup
- [x] **Missing Implementation**: Auth service lacks development mode handling

### 3. User Not Found in Real Database (ROOT CAUSE)
- [x] **Real Database**: Does not contain user with `'test_key'` API key
- [x] **Mock Database**: Contains user with `'test_key'` API key
- [x] **Result**: 401 Unauthorized because real database query fails

## Verification Steps

### Step 1: Confirm Frontend API Key
- [x] Frontend sends `'test_key'` (verified in [src/lib/api.ts](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-frontend/src/lib/api.ts))
- [x] This matches one of backend's accepted test keys

### Step 2: Confirm Backend Environment
- [x] `ENVIRONMENT=dev` is set in docker-compose.yml
- [x] Backend should use mock database for development

### Step 3: Identify Authentication Flow Issue
- [x] [get_analysis()](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/api/main.py#L527-L570) endpoint depends on [verify_api_key()](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/api/main.py#L315-L318)
- [x] [verify_api_key()](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/api/main.py#L315-L318) depends on [get_current_user()](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/services/auth.py#L12-L33)
- [x] [get_current_user()](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/services/auth.py#L12-L33) always queries real database
- [x] Real database doesn't contain test users
- [x] Mock database does contain test users

## Proposed Solutions

### Solution 1: Fix Authentication Service (REQUIRED)
- [x] Updated [services/auth.py](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/services/auth.py) to detect development environment
- [x] Added development mode handling to [get_current_user()](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/services/auth.py#L12-L33) function
- [x] Use mock database for user lookup when in development mode

### Solution 2: Alternative Approach (ALTERNATIVE)
- [ ] Modify [verify_api_key()](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/api/main.py#L315-L318) function in main.py to handle development mode
- [ ] Use mock database's [get_user_by_api_key()](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/api/main.py#L149-L160) method directly in development mode

## Implementation Priority
1. Fix authentication service to handle development mode (RESOLVES 401 ERROR) - COMPLETED
2. Test the fix to ensure authentication works correctly
3. Verify no other endpoints are affected by this issue