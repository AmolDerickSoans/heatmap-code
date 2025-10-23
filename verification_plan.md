# Verification Plan for RCA Fixes

## Original Issue
```
backend-1  | INFO:     172.19.0.1:56038 - "OPTIONS /api/v1/upload HTTP/1.1" 200 OK
backend-1  | INFO:     127.0.0.1:49888 - "GET /health HTTP/1.1" 200 OK
backend-1  | INFO:     172.19.0.1:56038 - "POST /api/v1/upload HTTP/1.1" 401 Unauthorized
```

## Test Plan

### Test 1: Authentication Token Verification
**Objective**: Confirm frontend sends correct API key that backend accepts

**Steps**:
1. Check that frontend [src/lib/api.ts](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-frontend/src/lib/api.ts) `getApiKey()` function returns `'test_key'`
2. Verify backend [services/auth.py](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-backend/services/auth.py) accepts `'test_key'` in development mode
3. Confirm both use the same token value

**Expected Result**: Authentication should succeed with 200 OK status

### Test 2: File Upload Format Verification
**Objective**: Confirm frontend sends file in format expected by backend

**Steps**:
1. Check that frontend uses `FormData` with field name `'file'`
2. Verify backend expects `UploadFile = File(...)` parameter
3. Confirm content-type is `multipart/form-data`

**Expected Result**: File upload should be processed successfully

### Test 3: Environment Configuration Verification
**Objective**: Confirm environment variables are properly set

**Steps**:
1. Check [gazemap-frontend/.env.local](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-frontend/.env.local) contains `NEXT_PUBLIC_API_KEY=test_key`
2. Verify [gazemap-frontend/.env.local](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-frontend/.env.local) contains `NEXT_PUBLIC_API_URL=http://localhost:8000`
3. Confirm docker-compose.yml sets backend to development mode

**Expected Result**: Configuration should be consistent and functional

## Implementation Verification

### Fix 1: Authentication Token Mismatch - COMPLETED
- [x] Updated frontend [src/lib/api.ts](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-frontend/src/lib/api.ts) to use `'test_key'`
- [x] Verified backend accepts `'test_key'` in development mode
- [x] Confirmed token values match

### Fix 2: Data Format Mismatch - COMPLETED
- [x] Updated frontend to use `FormData` instead of JSON
- [x] Changed field name to `'file'` to match backend expectation
- [x] Removed base64 encoding which was incompatible

### Fix 3: Environment Configuration - COMPLETED
- [x] Added `NEXT_PUBLIC_API_KEY=test_key` to [gazemap-frontend/.env.local](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-frontend/.env.local)
- [x] Added `NEXT_PUBLIC_API_URL=http://localhost:8000` to [gazemap-frontend/.env.local](file:///Users/amoldericksoans/Documents/heatmap-code/gazemap-frontend/.env.local)
- [x] Verified docker-compose.yml sets proper environment

## Expected Outcome
After implementing these fixes, the original error should be resolved:
- OPTIONS request should still return 200 OK (CORS preflight)
- GET /health should still return 200 OK (health check)
- POST /api/v1/upload should now return 200 OK instead of 401 Unauthorized

The file upload functionality should work correctly without authentication errors.