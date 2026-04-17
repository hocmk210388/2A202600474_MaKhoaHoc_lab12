#  Delivery Checklist — Day 12 Lab Submission

> **Student Name:** Mã Khoa Học
> **Student ID:** 2A202600474
> **Date:** 17/04/2026

---

##  Submission Requirements

Submit a **GitHub repository** containing:

### 1. Mission Answers (40 points)

Create a file `MISSION_ANSWERS.md` with your answers to all exercises:

```markdown
# Day 12 Lab - Mission Answers

## Part 1: Localhost vs Production

### Exercise 1.1: Anti-patterns found
1. **Hardcoded secrets trong source code**  
   `OPENAI_API_KEY` và `DATABASE_URL` được ghi thẳng trong code. Nếu push GitHub sẽ lộ secret ngay.

2. **Không dùng config management theo environment**  
   Giá trị `DEBUG`, `MAX_TOKENS`, key, DB URL đều hardcode thay vì đọc từ biến môi trường.

3. **Rò rỉ secret qua log**  
   Có dòng `print(f"[DEBUG] Using key: {OPENAI_API_KEY}")`, tức là API key bị in ra log.

4. **Logging không chuẩn production**  
   Dùng `print()` thay vì structured logging (JSON log, level rõ ràng, traceable).

5. **Thiếu health check endpoint**  
   Không có `GET /health`, khiến platform khó kiểm tra liveness để restart khi app lỗi.

### Exercise 1.3: Comparison table
| Feature | Develop | Production | Why Important? |
|---------|---------|------------|----------------|
| Config  | Hardcode trực tiếp trong code | Dùng env vars qua `settings` | Dễ đổi theo môi trường, tránh lộ secrets |
| Health check | Không có `/health` và `/ready` | Có `GET /health` + `GET /ready` | Nền tảng cloud cần để giám sát và restart |
| Logging | `print()` thủ công, có thể lộ secret | Structured JSON logging | Dễ monitor và an toàn hơn |
| Shutdown | Không có lifecycle rõ ràng | Có lifespan + SIGTERM handling | Tránh rớt request khi deploy/restart |
| Network binding | `host="localhost"` | `0.0.0.0` | Cho phép truy cập từ container/network |
| Port config | Cố định 8000 | Đọc từ `PORT` env var | Tương thích Railway/Render |

## Part 2: Docker

### Exercise 2.1: Dockerfile questions
1. Base image: `python:3.11`
2. Working directory: `/app`
3. `COPY requirements.txt` trước để tận dụng Docker layer cache khi build lại.
4. `CMD` là lệnh mặc định có thể override; `ENTRYPOINT` là executable chính của container.

### Exercise 2.3: Image size comparison
- Develop: [1.66] MB
- Production: [236] MB
- Difference: ~85.8% smaller (giảm khoảng 1.424 GB)

## Part 3: Cloud Deployment

### Exercise 3.1: Railway deployment
- URL: https://hocmk210388-production.up.railway.app/
- Screenshot: `screenshots/railway-deploy.png` (đã chụp và lưu trong repo)
```
https://hocmk210388-production.up.railway.app/
```
## Part 4: API Security

### Exercise 4.1-4.3: Test results
- Exercise 4.1 (API Key):
  - Không gửi key: nhận lỗi unauthorized.
  - Gửi key sai (`secret-key-123`): `{"detail":"Invalid API key."}`.
  - Gửi key đúng (`demo-key-change-in-production`) + query param: request thành công.

```
  % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                 Dload  Upload   Total   Spent    Left  Speed
100    88  100    67  100    21   1242    389 --:--:-- --:--:-- --:--:--  1660{"detail":"Missing API key. Include header: X-API-Key: <your-key>"}
```
```
curl -G "http://localhost:8000/ask" -X POST \
  -H "X-API-Key: demo-key-change-in-production" \
  --data-urlencode "question=Hello"
  % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                 Dload  Upload   Total   Spent    Left  Speed
100   145  100   145    0     0    912      0 --:--:-- --:--:-- --:--:--   911{"question":"Hello","answer":"Đây là câu trả lời từ AI agent (mock). Trong production, đây sẽ là response từ OpenAI/Anthropic."}

```

- Exercise 4.2 (JWT):
  - Endpoint đúng để lấy token là `/auth/token`.
  - Credential demo hợp lệ: `student/demo123`.
  - Dùng `Authorization: Bearer <token>` gọi `/ask` thành công.

```
curl http://localhost:8000/auth/token -X POST \
  -H "Content-Type: application/json" \
  -d '{"username":"student","password":"demo123"}'
  % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                 Dload  Upload   Total   Spent    Left  Speed
100   350  100   307  100    43  25731   3604 --:--:-- --:--:-- --:--:-- 31818{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJzdHVkZW50Iiwicm9sZSI6InVzZXIiLCJpYXQiOjE3NzY0MjA2NjEsImV4cCI6MTc3NjQyNDI2MX0.0CIFH9FABLKgpbnbkU_CMPXhCd70p4_pnM_2ZiKafDM","token_type":"bearer","expires_in_minutes":60,"hint":"Include in header: Authorization: Bearer eyJhbGciOiJIUzI1NiIs..."}


```
```
 curl http://localhost:8000/ask -X POST \                                                                                             -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"question":"Explain JWT"}'
  % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                 Dload  Upload   Total   Spent    Left  Speed
100   241  100   215  100    26   1093    132 --:--:-- --:--:-- --:--:--  1223{"question":"Explain JWT","answer":"Đây là câu trả lời từ AI agent (mock). Trong production, đây sẽ là response từ OpenAI/Anthropic.","usage":{"requests_remaining":9,"budget_remaining_usd":2.1e-05}}

```

- Exercise 4.3 (Rate limit):
  - User tier giới hạn 10 req/60s.
  - Sau request thứ 10 bắt đầu trả `429` với detail `Rate limit exceeded`.

### Exercise 4.4: Cost guard implementation
- Cách triển khai:
  - Cài đặt cost guard theo từng user và kiểm tra budget trước khi gọi LLM.
  - Logic dùng chi phí token ước tính (input/output) và chặn request khi vượt ngưỡng budget.
  - Trả về HTTP `402` khi user vượt budget; ở mức toàn dịch vụ có thể trả tạm thời không khả dụng nếu cần.
  - Usage/cost được ghi nhận sau khi response thành công để đảm bảo số liệu chính xác.
  - Trong luồng production-ready, trạng thái budget được lưu trong Redis theo key tách theo user và mốc thời gian (tháng/ngày) để hỗ trợ reset và chạy đa instance nhất quán.
- Kết quả kiểm tra:
  - Xác nhận request bình thường vẫn đi qua khi còn budget.
  - Xác nhận trả lỗi khi request làm vượt budget đã cấu hình.
  - Xác nhận response trả về thông tin rõ ràng về nguyên nhân và bối cảnh budget/reset cho phía client.

## Part 5: Scaling & Reliability

### Exercise 5.1-5.5: Implementation notes
- 5.1 Health checks:
  - Đã triển khai `GET /health` (liveness) và `GET /ready` (readiness).
  - `/health` trả trạng thái process/runtime; `/ready` kiểm tra dependency đã sẵn sàng trước khi nhận traffic.
  - Test: endpoint trả 200 khi chạy bình thường; readiness trả 503 khi dependency không sẵn sàng.

- 5.2 Graceful shutdown:
  - Đã thêm xử lý SIGTERM + luồng lifecycle khi shutdown.
  - Server dừng nhận request mới, chờ request đang xử lý hoàn tất rồi thoát an toàn.
  - Test: gửi signal terminate không làm rớt request đang chạy đột ngột; có log shutdown đầy đủ.

- 5.3 Stateless design:
  - Đã chuyển state hội thoại/session từ in-memory sang shared storage (Redis).
  - Bất kỳ instance nào cũng có thể tiếp tục session vì state đã được externalize.
  - Test: request lặp với cùng session/user vẫn giữ đúng history khi đi qua các instance khác nhau.

- 5.4 Load balancing:
  - Đã triển khai Nginx đứng trước nhiều replica agent bằng Docker Compose.
  - Traffic từ bên ngoài đi vào Nginx; Nginx phân phối request về các instance agent.
  - Test: dịch vụ vẫn truy cập ổn qua một entrypoint duy nhất trong khi nhiều backend cùng hoạt động.

- 5.5 Stateless verification:
  - Đã chạy kịch bản kiểm thử stateless (`test_stateless.py`) với stack đa instance.
  - Quan sát thấy response được trả từ các instance khác nhau nhưng conversation/history vẫn nhất quán.
  - Kết quả xác nhận hệ thống tương thích scale-out khi state được lưu trên Redis.
```

---

### 2. Full Source Code - Lab 06 Complete (60 points)

Your final production-ready agent with all files:

```
your-repo/
├── app/
│   ├── main.py              # Main application
│   ├── config.py            # Configuration
│   ├── auth.py              # Authentication
│   ├── rate_limiter.py      # Rate limiting
│   └── cost_guard.py        # Cost protection
├── utils/
│   └── mock_llm.py          # Mock LLM (provided)
├── Dockerfile               # Multi-stage build
├── docker-compose.yml       # Full stack
├── requirements.txt         # Dependencies
├── .env.example             # Environment template
├── .dockerignore            # Docker ignore
├── railway.toml             # Railway config (or render.yaml)
└── README.md                # Setup instructions
```

**Requirements:**
-  All code runs without errors
-  Multi-stage Dockerfile (image < 500 MB)
-  API key authentication
-  Rate limiting (10 req/min)
-  Cost guard ($10/month)
-  Health + readiness checks
-  Graceful shutdown
-  Stateless design (Redis)
-  No hardcoded secrets

---

### 3. Service Domain Link

Create a file `DEPLOYMENT.md` with your deployed service information:

```markdown
# Deployment Information

## Public URL
https://hocmk210388-production.up.railway.app/

## Platform
Railway 

## Test Commands

### Health Check
```bash
curl https://hocmk210388-production.up.railway.app/health
# Expected: {"status": "ok"}
```

### API Test (with authentication)
```bash
curl -X POST https://hocmk210388-production.up.railway.app/ask \
  -H "X-API-Key: <AGENT_API_KEY>" \
  -H "Content-Type: application/json" \
  -d '{"user_id": "test", "question": "Hello"}'
```

## Environment Variables Set
- PORT
- REDIS_URL
- AGENT_API_KEY
- LOG_LEVEL

## Screenshots
- [Deployment dashboard](screenshots/dashboard.png)
- [Service running](screenshots/running.png)
- [Test results](screenshots/test.png)
```

##  Pre-Submission Checklist

- [x] Repository is public (or instructor has access)
- [x] `MISSION_ANSWERS.md` completed with all exercises (filled in this checklist/copy work)
- [x] `DEPLOYMENT.md` has working public URL
- [x] All source code in `app/` directory
- [x] `README.md` has clear setup instructions
- [x] No `.env` file committed (only `.env.example`)
- [x] No hardcoded secrets in code
- [x] Public URL is accessible and working
- [x] Screenshots included in `screenshots/` folder
- [x] Repository has clear commit history

---

##  Self-Test

Before submitting, verify your deployment:

```bash
# 1. Health check
curl https://hocmk210388-production.up.railway.app/health

# 2. Authentication required
curl https://hocmk210388-production.up.railway.app/ask
# Should return 401

# 3. With API key works
curl -H "X-API-Key: <AGENT_API_KEY>" https://hocmk210388-production.up.railway.app/ask \
  -X POST -d '{"user_id":"test","question":"Hello"}'
# Should return 200

# 4. Rate limiting
for i in {1..15}; do 
  curl -H "X-API-Key: <AGENT_API_KEY>" https://hocmk210388-production.up.railway.app/ask \
    -X POST -d '{"user_id":"test","question":"test"}'; 
done
# Should eventually return 429
```

---

##  Submission

**Submit your GitHub repository URL:**

```
https://github.com/hocmk210388/day12-agent-deployment
```

**Deadline:** 17/4/2026

---

##  Quick Tips

1.  Test your public URL from a different device
2.  Make sure repository is public or instructor has access
3.  Include screenshots of working deployment
4.  Write clear commit messages
5.  Test all commands in DEPLOYMENT.md work
6.  No secrets in code or commit history

---

##  Need Help?

- Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- Review [CODE_LAB.md](CODE_LAB.md)
- Ask in office hours
- Post in discussion forum

---

**Good luck! **
