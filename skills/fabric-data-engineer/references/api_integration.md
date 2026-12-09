# API Integration Reference

## Full Connector Notebook Template

### Header Cell
```markdown
# API Connector: <API Name>
| Field | Value |
|-------|-------|
| Source | <API Name> — <endpoint> |
| Destination | 101_raw/<api_name>/ |
| Owner | Data Engineering Team |
| Created Date | YYYY-MM-DD |
| Layer | 101_raw |
```

### Parameters Cell
```python
# Parameters
p_FullLoad   = False
p_StartDate  = "2024-01-01"
p_EndDate    = "2024-12-31"
BASE_URL     = "https://api.example.com/v1"
ENDPOINT     = "/data"
OUT_PATH     = "abfss://raw@<storage>.dfs.core.windows.net/101_raw/<api_name>/"
SECRET_NAME  = "<secret-name-in-keyvault>"
KV_NAME      = "<keyvault-name>"
PAGE_SIZE    = 100
MAX_RETRIES  = 3
```

### Auth Patterns

#### Bearer Token (from Key Vault)
```python
from notebookutils import mssparkutils
import requests

TOKEN = mssparkutils.credentials.getSecret(KV_NAME, SECRET_NAME)
HEADERS = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}
```

#### OAuth2 Client Credentials
```python
CLIENT_ID     = mssparkutils.credentials.getSecret(KV_NAME, "client-id")
CLIENT_SECRET = mssparkutils.credentials.getSecret(KV_NAME, "client-secret")
TOKEN_URL     = "https://auth.example.com/oauth/token"

resp = requests.post(TOKEN_URL, data={
    "grant_type": "client_credentials",
    "client_id": CLIENT_ID,
    "client_secret": CLIENT_SECRET
})
TOKEN = resp.json()["access_token"]
HEADERS = {"Authorization": f"Bearer {TOKEN}"}
```

#### API Key Header
```python
API_KEY = mssparkutils.credentials.getSecret(KV_NAME, SECRET_NAME)
HEADERS = {"X-API-Key": API_KEY}
```

### Pagination Patterns

#### Offset-Based Pagination
```python
import time, json

def fetch_all_pages(base_url, endpoint, headers, params, page_size=100, max_retries=3):
    all_records = []
    offset = 0
    
    while True:
        params.update({"limit": page_size, "offset": offset})
        
        for attempt in range(max_retries):
            try:
                resp = requests.get(f"{base_url}{endpoint}", headers=headers, params=params, timeout=30)
                resp.raise_for_status()
                break
            except requests.exceptions.RequestException as e:
                if attempt == max_retries - 1:
                    raise
                wait = 2 ** attempt
                logger.warning(f"Retry {attempt+1}/{max_retries} after {wait}s — {e}")
                time.sleep(wait)
        
        data = resp.json()
        records = data.get("data", data.get("results", data.get("items", [])))
        
        if not records:
            break
        
        all_records.extend(records)
        logger.info(f"Fetched {len(all_records)} records so far (offset={offset})")
        
        if len(records) < page_size:
            break
        
        offset += page_size
        time.sleep(0.2)  # Rate limit courtesy delay
    
    return all_records
```

#### Cursor-Based Pagination
```python
def fetch_cursor_pages(base_url, endpoint, headers, params, max_retries=3):
    all_records = []
    cursor = None
    
    while True:
        if cursor:
            params["cursor"] = cursor
        
        for attempt in range(max_retries):
            try:
                resp = requests.get(f"{base_url}{endpoint}", headers=headers, params=params, timeout=30)
                resp.raise_for_status()
                break
            except requests.exceptions.RequestException as e:
                if attempt == max_retries - 1:
                    raise
                time.sleep(2 ** attempt)
        
        data = resp.json()
        records = data.get("data", [])
        all_records.extend(records)
        
        cursor = data.get("next_cursor") or data.get("pagination", {}).get("next_cursor")
        if not cursor:
            break
        
        logger.info(f"Fetched {len(all_records)} records, cursor={cursor[:20]}...")
    
    return all_records
```

### Save Raw Response to 101_raw
```python
import json
from datetime import datetime

def save_raw_to_lakehouse(spark, records: list, out_path: str, batch_id: str):
    """Save raw API response as JSON lines to 101_raw — never transform first."""
    if not records:
        logger.warning("No records to save.")
        return
    
    df_raw = spark.createDataFrame([{"raw_payload": json.dumps(r), "_batch_id": batch_id, 
                                      "_ingestion_ts": datetime.utcnow().isoformat()} 
                                    for r in records])
    
    (df_raw.write.format("json")
     .mode("append")
     .save(f"{out_path}/{batch_id}/"))
    
    logger.info(f"Saved {len(records)} raw records → {out_path}/{batch_id}/")
```

### Incremental Date Filtering
```python
params = {}
if not p_FullLoad:
    params["start_date"] = p_StartDate
    params["end_date"]   = p_EndDate
    params["updated_after"] = p_StartDate  # adjust key to match API docs
```

## Reading API Documentation Checklist

When given an API doc URL, extract:
1. **Base URL** and versioning scheme
2. **Auth method** (Bearer, OAuth2, API Key, Basic)
3. **Rate limits** (requests/minute, requests/day)
4. **Pagination** (offset, cursor, page number, link headers)
5. **Date filtering params** (for incremental load)
6. **Response schema** (nested objects, arrays to explode)
7. **Error codes** and retry conditions (429 = rate limit, 5xx = retry, 4xx = fail fast)
8. **Webhooks vs polling** (prefer webhooks for real-time if available)
