# Deployment Information

## Public URL
https://hocmk210388-production.up.railway.app/

## Platform
Railway

## Test Commands

### Health Check
```bash
curl https://hocmk210388-production.up.railway.app/health
# Expected: {"status":"ok"} (hoặc JSON health tương đương)
```

### API Test (with authentication)
```bash
curl -X POST https://hocmk210388-production.up.railway.app/ask \
  -H "X-API-Key: <AGENT_API_KEY>" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"test","question":"Hello"}'
```

## Environment Variables Set
- PORT
- REDIS_URL
- AGENT_API_KEY
- LOG_LEVEL

## Screenshots
- [Deployment dashboard](screenshots/dashboard.png)
- [Service running](screenshots/running1.png)
- [Test results](screenshots/test_result2.png)
