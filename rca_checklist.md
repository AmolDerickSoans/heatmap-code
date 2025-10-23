# RCA Checklist: 401 Unauthorized Error on File Upload

## Issue Description
```
backend-1  | INFO:     172.19.0.1:56038 - "OPTIONS /api/v1/upload HTTP/1.1" 200 OK
backend-1  | INFO:     127.0.0.1:49888 - "GET /health HTTP/1.1" 200 OK
backend-1  | INFO:     172.19.0.1:56038 - "POST /api/v1/upload HTTP/1.1" 401 Unauthorized
```

## Root Cause Analysis

### 1. Authentication Token Mismatch (PRIMARY ISSUE) - RESOLVED
- [x] **Frontend API Key**: Now sends `'test_key'` (updated in [src/lib/api.ts](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-frontend/src/lib/api.ts))
- [x] **Backend Expected Keys**: Accepts `['dev_api_key_123', 'test_key']` in dev mode (from [services/auth.py](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/services/auth.py))
- [x] **Token Match**: `'test_key'` = `'test_key'` ✅

### 2. Data Format Mismatch (SECONDARY ISSUE) - RESOLVED
- [x] **Frontend Request**: Now sends multipart/form-data with file parameter (updated in [src/lib/api.ts](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-frontend/src/lib/api.ts))
- [x] **Backend Expectation**: Expects multipart/form-data with `UploadFile` parameter (from [api/main.py](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/api/main.py))
- [x] **Content-Type**: Frontend now sends `multipart/form-data`, matching backend expectation ✅

### 3. Environment Configuration - RESOLVED
- [x] **Backend Environment**: Correctly set to `dev` in docker-compose.yml
- [x] **Frontend Environment**: Added proper API key configuration in `.env.local` ✅

## Verification Steps

### Step 1: Confirm Authentication Token Mismatch - RESOLVED
- [x] Frontend now sends `'test_key'` (updated in [src/lib/api.ts](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-frontend/src/lib/api.ts))
- [x] Backend accepts `['dev_api_key_123', 'test_key']` (verified in [services/auth.py](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/services/auth.py))
- [x] Tokens now match, resolving 401 Unauthorized error ✅

### Step 2: Confirm Data Format Mismatch - RESOLVED
- [x] Frontend now sends multipart/form-data with file parameter (updated in [src/lib/api.ts](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-frontend/src/lib/api.ts))
- [x] Backend expects multipart/form-data with `UploadFile` (verified in [api/main.py](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/api/main.py))
- [x] Data formats now match, enabling successful file uploads ✅

### Step 3: Environment Configuration - RESOLVED
- [x] Backend environment correctly set to `dev` in docker-compose.yml
- [x] Frontend now has proper API key configuration in `.env.local` ✅

## Proposed Solutions

### Solution 1: Fix Authentication Token Mismatch (REQUIRED)
- [x] Updated frontend [src/lib/api.ts](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-frontend/src/lib/api.ts) to use `test_key` instead of `test-api-key`
- [x] Updated fallback value in `getApiKey()` function from `'test-api-key'` to `'test_key'`
- [x] Added `NEXT_PUBLIC_API_KEY=test_key` to frontend `.env.local` for environment-based configuration

### Solution 2: Fix Data Format Mismatch (REQUIRED)
- [x] Updated frontend upload function in [src/lib/api.ts](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-frontend/src/lib/api.ts) to send proper multipart/form-data
- [x] Replaced JSON with `FormData` API for file uploads
- [x] Send file as `multipart/form-data` with field name `file` to match backend expectation
- [x] Removed base64 file encoding which was incompatible with backend

### Solution 3: Environment Configuration (RECOMMENDED)
- [x] Added `NEXT_PUBLIC_API_KEY=test_key` to frontend `.env.local` file
- [x] Added `NEXT_PUBLIC_API_URL=http://localhost:8000` for consistent API endpoint configuration
- [x] This makes the API key configurable without code changes

## Implementation Priority
1. Fix authentication token mismatch (RESOLVES 401 ERROR) - COMPLETED
2. Fix data format mismatch (ENABLES UPLOAD FUNCTIONALITY) - COMPLETED
3. Verify environment configuration (IMPROVES MAINTAINABILITY) - COMPLETED