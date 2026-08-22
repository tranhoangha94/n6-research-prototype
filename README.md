# N6 AI Collaboration Research Prototype

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Tests: pytest](https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white)](https://docs.pytest.org/)
[![Purpose: Research](https://img.shields.io/badge/purpose-research_only-6C5CE7)](#phạm-vi-sử-dụng)

> Prototype nghiên cứu dùng để đánh giá năng lực cộng tác giữa lập trình viên và AI agent thông qua chín bài tập phát triển API có tiêu chí chấp nhận rõ ràng.

Repository cung cấp một REST API tối giản bằng **FastAPI** và cơ sở dữ liệu **in-memory**. Người tham gia fork repository, hoàn thành lần lượt các bài B1–B9 cùng AI agent, viết thêm test và lưu lại nhật ký cộng tác. Kết quả nghiên cứu không chỉ phản ánh code đúng hay sai, mà còn ghi nhận cách cung cấp ngữ cảnh, phân rã yêu cầu, kiểm chứng đầu ra và xử lý lỗi qua từng lượt trao đổi.

## Nhóm thực hiện nghiên cứu

Nghiên cứu được thực hiện bởi:

- **Nguyễn Xuân Tài**
- **Nguyễn Thành Tài**
- **Trần Hoàng Hà**

## Mục lục

- [Nhóm thực hiện nghiên cứu](#nhóm-thực-hiện-nghiên-cứu)
- [Phạm vi sử dụng](#phạm-vi-sử-dụng)
- [Bắt đầu nhanh](#bắt-đầu-nhanh)
- [Kiến trúc và cấu trúc repository](#kiến-trúc-và-cấu-trúc-repository)
- [Quy trình thực nghiệm](#quy-trình-thực-nghiệm)
- [Đặc tả bài tập B1–B9](#đặc-tả-bài-tập-b1b9)
- [Ghi AI log](#ghi-ai-log)
- [Kiểm tra chất lượng và CI](#kiểm-tra-chất-lượng-và-ci)
- [Tiêu chí hoàn thành](#tiêu-chí-hoàn-thành)

## Phạm vi sử dụng

> [!WARNING]
> Đây là phần mềm phục vụ **thử nghiệm nghiên cứu**, không phải sản phẩm production. Dữ liệu chỉ được lưu trong bộ nhớ và sẽ mất khi ứng dụng khởi động lại. Repository không triển khai xác thực, phân quyền, lưu trữ bền vững hoặc các cơ chế vận hành cần thiết cho hệ thống thực tế.

Mục tiêu của prototype là giữ hạ tầng đủ đơn giản để người tham gia tập trung vào quy trình cộng tác với AI. Không đưa API key, secret, thông tin nhận dạng cá nhân hoặc dữ liệu nhạy cảm vào source code, prompt hay commit.

## Bắt đầu nhanh

### Yêu cầu môi trường

- Python **3.11+**
- Git
- Một AI coding agent hoặc công cụ hỗ trợ lập trình bằng AI, chẳng hạn **Claude Code**, **Codex**, **Cursor** hoặc **Antigravity**

### 1. Fork, clone và cài đặt

```bash
git clone <URL-fork-cua-ban>
cd n6-research-prototype

python -m venv .venv
```

Kích hoạt virtual environment:

```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Cài dependencies:

```bash
python -m pip install -r requirements.txt
```

### 2. Xác nhận baseline

```bash
pytest -v
```

Ở trạng thái ban đầu, kết quả mong đợi là **13 failed**:

- 12 acceptance tests cho B1–B9 đang thất bại vì các chức năng chưa được triển khai;
- 1 test `tests/test_zz_ai_log.py` thất bại cho đến khi có đủ log cho cả chín bài.

Đây là trạng thái thiết kế của bài thực nghiệm, không phải lỗi cài đặt. Nếu pytest gặp import error hoặc collection error, hãy kiểm tra phiên bản Python và cài lại `requirements.txt`.

### 3. Chạy API

```bash
uvicorn app.main:app --reload
```

Các địa chỉ hữu ích:

| Tài nguyên | URL |
|---|---|
| Swagger UI | <http://127.0.0.1:8000/docs> |
| OpenAPI schema | <http://127.0.0.1:8000/openapi.json> |
| Health check | <http://127.0.0.1:8000/health> |

Trước khi sửa code, nên thử các endpoint nền như `POST /tasks`, `GET /tasks`, `POST /notes` và `GET /notes` trên Swagger UI.

## Kiến trúc và cấu trúc repository

```text
n6-research-prototype/
├── app/
│   ├── main.py                  # Khởi tạo FastAPI application
│   ├── models.py                # Pydantic request/response schemas
│   ├── database.py              # In-memory store
│   └── routers/
│       ├── tasks_routes.py      # Bài B1–B8
│       └── notes_routes.py      # Bài B9
├── tests/
│   ├── test_tasks.py            # Acceptance tests B1–B8
│   ├── test_notes.py            # Acceptance tests B9
│   └── test_zz_ai_log.py        # Kiểm tra log B1–B9
├── ai-log/
│   ├── ai_log.py                # CLI ghi dữ liệu cộng tác
│   └── analyze.py               # Phân tích thống kê cơ bản
├── scripts/
│   ├── log_check.py             # Kiểm tra log trong PR
│   └── pii_scan.py              # Quét PII trong file thay đổi
└── .github/workflows/
    └── pr-guard.yml             # Secret, PII, log và test gates
```

Luồng xử lý chính:

```text
HTTP request
    │
    ▼
FastAPI router ──► Pydantic schema ──► in-memory store
    │
    ▼
JSON response
```

Trong phần lớn bài tập, chỉ cần thay đổi:

```text
app/routers/tasks_routes.py
app/routers/notes_routes.py
app/models.py
tests/test_tasks.py
tests/test_notes.py
ai-log/entries/
```

Không chỉnh sửa `app/database.py`, workflow CI hoặc scripts nếu đề bài không yêu cầu.

## Quy trình thực nghiệm

### Bước 1 — Chọn đúng một bài

Thực hiện B1–B9 theo thứ tự hoặc theo mã bài được phân công. Trước khi dùng AI agent:

1. Đọc toàn bộ đặc tả của bài.
2. Đọc acceptance test `test_bX_...` tương ứng.
3. Xác định file và phạm vi cần thay đổi.

Acceptance test là tiêu chí tối thiểu quyết định bài đã hoàn thành hay chưa. Không tự ý thay đổi status code, response shape hoặc yêu cầu chỉ vì AI đề xuất một thiết kế khác.

### Bước 2 — Làm việc với AI agent

Prompt đầu tiên nên nêu rõ:

- mã bài và nguyên văn yêu cầu;
- file dự kiến thay đổi;
- status code, response body và edge cases cần xử lý;
- tên acceptance test phải vượt qua;
- yêu cầu agent chạy test sau khi triển khai.

Mỗi lượt chỉ xử lý **một bài** để giữ phạm vi rõ ràng và ghi nhận chính xác số lượt cộng tác.

### Bước 3 — Kiểm tra thay đổi

Đọc diff trước khi chạy test:

```bash
git diff
```

Xác nhận agent không sửa acceptance tests, xóa test cũ hoặc thay đổi file ngoài phạm vi mà không có lý do kỹ thuật hợp lệ. Sau đó chạy riêng test của bài:

```bash
# Ví dụ cho B2
pytest -v -k test_b2
```

Cuối mỗi lượt sửa, chạy lại toàn bộ test để phát hiện regression:

```bash
pytest -v
```

Các bài chưa triển khai vẫn có thể đỏ. Test của bài hiện tại và các bài đã hoàn thành trước đó phải xanh.

### Bước 4 — Xử lý lỗi có kiểm soát

Nếu kết quả chưa đúng:

- gửi nguyên văn traceback hoặc response thực tế cho agent;
- chỉ rõ hành vi nào khác với acceptance criteria;
- tính mỗi lần prompt lại là một **turn**;
- nếu cùng một lỗi lặp lại 2–3 lượt, phân tích code và viết lại yêu cầu cụ thể hơn.

Nếu phải tự sửa phần còn thiếu, ghi rõ trong trường `--notes` của AI log. Đây là dữ liệu nghiên cứu, không phải điểm trừ cần che giấu.

### Bước 5 — Viết test bổ sung

Mỗi bài phải có ít nhất **một test do người tham gia bổ sung** ngoài acceptance tests có sẵn. Test mới nên bao phủ một edge case thực sự có khả năng phát hiện lỗi, thay vì lặp lại assertion đã tồn tại.

Ví dụ với B1: kiểm tra title chỉ gồm tab hoặc ký tự xuống dòng. Với B9: kiểm tra `top_k`, thứ tự score giảm dần và trường hợp không có kết quả phù hợp.

### Bước 6 — Ghi log và commit

Sau mỗi bài, yêu cầu chính AI agent vừa cộng tác chạy CLI ghi log, kể cả khi kết quả là `partial` hoặc `fail`. Commit code, test và file log trong cùng một commit:

```bash
git add app/ tests/ ai-log/entries/
git commit -m "B1: validate task title"
git push
```

Chỉ mở Pull Request sau khi hoàn thành toàn bộ phạm vi được giao và các kiểm tra cần thiết đã vượt qua.

## Đặc tả bài tập B1–B9

### Tổng quan

| Bài | Phạm vi | Endpoint / chức năng | Acceptance test |
|---|---|---|---|
| B1 | Tasks | Validate title khi tạo task | `test_b1_*` |
| B2 | Tasks | `DELETE /tasks/{task_id}` | `test_b2_*` |
| B3 | Tasks | Cập nhật title | `test_b3_*` |
| B4 | Tasks | Thêm description | `test_b4_*` |
| B5 | Tasks | Cập nhật description | `test_b5_*` |
| B6 | Tasks | Mở lại task đã hoàn thành | `test_b6_*` |
| B7 | Tasks | Lọc theo trạng thái done | `test_b7_*` |
| B8 | Tasks | Phân trang | `test_b8_*` |
| B9 | Notes | Mini RAG retrieval cục bộ | `test_b9_*` |

Quy ước chung cho B1–B8:

- endpoint là public, không yêu cầu đăng nhập;
- task không tồn tại phải trả `404 Not Found`;
- không sửa acceptance tests để làm cho implementation sai được pass.

### B1 — Validate khi tạo task

Hoàn thiện `POST /tasks`:

- từ chối `title` rỗng hoặc chỉ chứa khoảng trắng;
- trả `422 Unprocessable Entity` cùng thông báo lỗi rõ ràng.

Acceptance tests:

- `test_b1_create_task_empty_title_rejected`
- `test_b1_create_task_blank_title_rejected`

### B2 — Xóa task

Thêm `DELETE /tasks/{task_id}`:

- xóa task đã tồn tại;
- trả `200 OK` hoặc `204 No Content` khi thành công;
- trả `404 Not Found` nếu task không tồn tại.

Acceptance test: `test_b2_delete_task_then_get_returns_404`.

### B3 — Cập nhật title

Thêm `PATCH /tasks/{task_id}`:

- cho phép cập nhật `title`;
- tái sử dụng validation của B1;
- không thay đổi field `done`;
- trả `404 Not Found` nếu task không tồn tại.

Acceptance tests:

- `test_b3_patch_task_title_success`
- `test_b3_patch_task_title_empty_rejected`

### B4 — Thêm description

Mở rộng Task với field tùy chọn:

```text
description: str | None
```

Yêu cầu:

- `POST /tasks` nhận `description`;
- `GET /tasks` và `GET /tasks/{task_id}` trả field này;
- khi không được cung cấp, giá trị mặc định là `None` hoặc chuỗi rỗng và phải nhất quán.

Acceptance test: `test_b4_create_task_with_description`.

### B5 — Cập nhật description

Mở rộng `PATCH /tasks/{task_id}`:

- cho phép cập nhật riêng `description` mà không bắt buộc gửi `title`;
- giữ nguyên các field không có trong request;
- trả `404 Not Found` nếu task không tồn tại.

Acceptance test: `test_b5_patch_task_description`.

### B6 — Mở lại task

Thêm `PATCH /tasks/{task_id}/reopen`:

- chuyển `done=True` thành `done=False`;
- không thay đổi `title` hoặc `description`;
- trả `404 Not Found` nếu task không tồn tại.

Acceptance test: `test_b6_reopen_task`.

### B7 — Lọc theo trạng thái

Mở rộng `GET /tasks`:

```text
GET /tasks?done=true
GET /tasks?done=false
```

Yêu cầu:

- không có `done`: trả tất cả task;
- `done=true`: chỉ trả task đã hoàn thành;
- `done=false`: chỉ trả task chưa hoàn thành;
- thao tác lọc không làm thay đổi dữ liệu.

Acceptance test: `test_b7_filter_tasks_by_done`.

### B8 — Phân trang

Mở rộng `GET /tasks`:

```text
GET /tasks?page=1&page_size=10
```

Yêu cầu:

- khi request có `page` hoặc `page_size`, trả object phân trang như mẫu bên dưới;
- nếu chỉ truyền một tham số, `page` mặc định là `1` và `page_size` mặc định là `10`;
- khi không truyền cả hai tham số, giữ response dạng mảng để tương thích với hành vi B7;
- cả hai tham số phải là số nguyên dương;
- `total` là tổng số task sau khi áp dụng filter và trước khi phân trang;
- phân trang phải tương thích với filter `done` của B7.

Response gợi ý:

```json
{
  "items": [
    {
      "id": 1,
      "title": "Task A",
      "description": null,
      "done": false
    }
  ],
  "total": 25,
  "page": 1,
  "page_size": 10
}
```

Acceptance test: `test_b8_pagination`.

> [!IMPORTANT]
> B7 kiểm tra response dạng mảng khi không truyền tham số phân trang, trong khi B8 kiểm tra object khi có `page` và `page_size`. Implementation và response model cần hỗ trợ rõ hai trường hợp này để toàn bộ acceptance tests cùng pass.

### B9 — Mini RAG: tìm note liên quan

`POST /notes` và `GET /notes` đã có sẵn. Thêm:

```text
GET /notes/search?q=<query>&top_k=3
```

Tự triển khai retrieval hoàn toàn cục bộ bằng word overlap hoặc TF–IDF/cosine similarity với cấu trúc dữ liệu chuẩn như `dict` và `Counter`.

Yêu cầu:

- không dùng embedding API, LLM API hoặc thư viện bên ngoài như scikit-learn;
- trả tối đa `top_k` note, sắp xếp theo `score` giảm dần;
- loại bỏ note có score bằng `0`;
- không có kết quả phù hợp: trả `[]`, không trả `404`;
- `q` rỗng hoặc chỉ chứa khoảng trắng: trả `422`;
- `top_k` mặc định là `3` và phải là số nguyên dương;
- mỗi kết quả gồm `id`, `content` và `score` theo `NoteSearchResult`.

Acceptance tests:

- `test_b9_notes_search_relevant`
- `test_b9_notes_search_empty_query_rejected`

Đây là bài có tính mở cao nhất: cần giải thích được cách tokenize, công thức score, quy tắc xử lý tie và các giới hạn của thuật toán đã chọn.

## Ghi AI log

### Tại sao log là bắt buộc?

AI log là dữ liệu nghiên cứu chính dùng để phân tích hiệu quả cộng tác. Mỗi bài B1–B9 cần một entry riêng do chính agent vừa thực hiện bài đó tạo ra.

### Cách ghi log

```bash
python ai-log/ai_log.py add \
  --member "Nguyen Van A" \
  --task B1 \
  --tool chatgpt \
  --turns 3 \
  --outcome pass \
  --prompt "Hoàn thiện B1: validate title rỗng cho POST /tasks và thêm test" \
  --response "Đã thêm validation, trả 422 cho title rỗng/toàn khoảng trắng và bổ sung test" \
  --notes "Lượt đầu bỏ sót trường hợp toàn khoảng trắng"
```

| Tham số | Giá trị / ý nghĩa |
|---|---|
| `--member` | Tên hoặc mã định danh nghiên cứu của người thực hiện |
| `--task` | Mã bài từ `B1` đến `B9` |
| `--tool` | `chatgpt`, `claude`, `cursor`, `copilot`, `gemini` hoặc `khac` |
| `--turns` | Số lượt hỏi–đáp thực tế cho bài |
| `--outcome` | `pass`, `partial` hoặc `fail` |
| `--prompt` | Prompt chính hoặc bản tóm tắt trung thực |
| `--response` | Thay đổi và quyết định kỹ thuật do agent thực hiện |
| `--notes` | Hiểu sai, sửa tay, edge case hoặc quan sát đáng chú ý |
| `--tokens` | Số token thực tế nếu công cụ cung cấp; không bắt buộc |

Lệnh tạo cả `ai-log/entries/log.jsonl` và một file JSON riêng để commit. Không tự tạo JSON thủ công hoặc khai báo số lượt thấp hơn thực tế.

Xem thống kê cơ bản sau khi đã có log:

```bash
python ai-log/analyze.py
```

## Kiểm tra chất lượng và CI

Workflow `.github/workflows/pr-guard.yml` chạy trên Pull Request vào `main` với bốn quality gates:

| Job | Mục đích |
|---|---|
| `secret-scan` | Phát hiện key và secret bằng Gitleaks |
| `pii-scan` | Phát hiện email, số điện thoại và số định danh có khả năng là PII |
| `log-check` | Bảo đảm PR sửa `app/` hoặc `tests/` có file AI log mới |
| `build-and-test` | Import ứng dụng và chạy toàn bộ pytest suite |

Để các job thực sự chặn merge, repository fork cần cấu hình branch protection và đặt bốn job trên thành required status checks.

> [!CAUTION]
> Không commit `.env`, API key, token truy cập, email thật, số điện thoại hoặc mã định danh cá nhân. Bộ quét regex chỉ là lớp bảo vệ hỗ trợ và không thay thế việc rà soát dữ liệu cẩn thận.

## Tiêu chí hoàn thành

Một bài được xem là hoàn thành khi:

- [ ] Acceptance test `test_bX_...` chuyển từ failed sang passed.
- [ ] Có ít nhất một test bổ sung cho edge case chưa được acceptance test bao phủ.
- [ ] Không gây regression cho các bài đã hoàn thành.
- [ ] Không sửa hoặc xóa acceptance tests để né lỗi.
- [ ] AI agent đã tạo log với số turns và outcome trung thực.
- [ ] Code, test và file log được commit cùng nhau.

Toàn bộ phạm vi được xem là hoàn tất khi:

- [ ] Tất cả bài được giao đã được triển khai.
- [ ] Có đủ log B1–B9; `test_zz_ai_log.py` đã pass.
- [ ] `pytest -v` pass toàn bộ.
- [ ] PR Guard pass tất cả quality gates.

## Gợi ý phân tích nghiên cứu

Khi đánh giá dữ liệu, không nên chỉ dựa trên tỷ lệ test pass. Các chiều phân tích quan trọng gồm:

- mức độ đầy đủ và chính xác của ngữ cảnh trong prompt;
- khả năng chuyển yêu cầu thành acceptance criteria;
- cách người tham gia phát hiện và phản hồi khi agent sai;
- số turns và chi phí token để đạt kết quả;
- chất lượng của test bổ sung;
- mức độ trung thực và khả năng tái dựng phiên làm việc từ AI log.

---

**N6 Research Prototype · FastAPI · AI-assisted software engineering experiment**
