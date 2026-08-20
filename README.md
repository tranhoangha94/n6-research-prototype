# AI Collaboration Research Prototype

> **Lưu ý:** đây là repo phục vụ **thử nghiệm nghiên cứu** (đo năng lực cộng tác với AI), không phải sản phẩm thật. Code, dữ liệu (in-memory, mất khi restart), và quy trình trong repo này **không dùng cho production**.

Mini-project để Bạn **fork repo, làm bài với AI agent, viết test, rồi nộp link repo**. Mục tiêu chính không chỉ là chấm code đúng/sai, mà là thu dữ liệu về **năng lực cộng tác với AI** của Bạn: Bạn đưa ngữ cảnh ra sao, chia nhỏ yêu cầu thế nào, kiểm tra output của agent thế nào, và sửa lỗi qua bao nhiêu lượt.

Repo này dùng **FastAPI + in-memory database**. Code nền cố ý đơn giản để Bạn tập trung vào quy trình làm việc với agent thay vì bị sa vào hạ tầng hoặc phân quyền.

## Cấu trúc repo

| Đường dẫn | Vai trò |
|---|---|
| `app/` | Code API. Bạn chủ yếu sửa `app/routers/tasks_routes.py` hoặc `app/routers/notes_routes.py` (bài B9), có thể sửa thêm `app/models.py` nếu bài yêu cầu field mới. |
| `tests/` | Mỗi bài đã có sẵn 1-2 test **acceptance** `test_bX_...` — đang **FAIL** vì bài chưa làm. Bạn làm bài để test đó chuyển sang PASS. Ngoài ra có 1 test bắt buộc riêng (`tests/test_zz_ai_log.py`) kiểm tra Bạn đã ghi đủ AI log cho cả 9 bài. |
| `ai-log/` | Công cụ để chính AI agent ghi log lượt cộng tác. Đây là dữ liệu nghiên cứu chính. |
| `scripts/` | Script CI quét secret/PII và kiểm tra AI log. |
| `.github/workflows/pr-guard.yml` | Workflow kiểm tra secret, PII, AI log, build và test trên mỗi PR. |

Bạn thường chỉ cần sửa:

```text
app/routers/tasks_routes.py
app/routers/notes_routes.py
app/models.py
tests/test_tasks.py
tests/test_notes.py
ai-log/entries/
```

Không cần đụng tới `app/database.py`, `.github/`, hay `scripts/` trừ khi bài yêu cầu rõ.

## Luồng làm bài

### Bước 1 — Fork, clone và chạy baseline

```bash
git clone <link-fork-cua-ban>
cd n6-research-prototype

python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

pytest -v
```

Ngay khi mới clone, `pytest -v` sẽ báo **13 FAILED** — đây là kết quả đúng, không phải lỗi cài đặt:

- 12 test `test_b1_...` đến `test_b9_...` ứng với 9 bài B1-B9, đang đỏ vì bài chưa được implement.
- 1 test cuối `tests/test_zz_ai_log.py::test_ai_log_entries_exist_for_all_tasks` kiểm tra Bạn đã ghi AI log cho đủ 9 bài trong `ai-log/entries/` — luôn đỏ cho tới khi Bạn log xong bài cuối cùng (xem Bước 5).

Đây chính là cách repo thể hiện rõ **"chưa làm thì chưa pass"** — Bạn không cần đoán bài nào đã xong hay đã log chưa, cứ chạy `pytest -v` là thấy ngay tên bài nào còn đỏ, bài nào đã xanh.

Nếu `pytest -v` báo lỗi khác (import error, collection error...) thay vì 12 test FAILED bình thường, đó mới là dấu hiệu môi trường có vấn đề — kiểm tra lại phiên bản Python (test trên Python 3.11+) và việc cài `requirements.txt` đã đúng chưa.

Chạy thử API bằng Swagger UI để quen giao diện trước khi để agent sửa code:

```bash
uvicorn app.main:app --reload
```

Mở `http://127.0.0.1:8000/docs`, thử gọi `POST /tasks`, `GET /tasks`, `POST /notes`, `GET /notes` trực tiếp trên UI. Đây cũng là cách Bạn sẽ tự tay kiểm tra lại kết quả sau khi agent sửa code, chứ không chỉ tin vào việc `pytest` xanh.

### Bước 2 — Chọn bài và đọc kỹ đề trước khi hỏi agent

Bạn làm lần lượt các bài B1-B9 (xem [Danh sách 9 bài](#danh-sách-9-bài) bên dưới), hoặc làm đúng mã bài được giảng viên phân công. B1-B8 là các mở rộng CRUD nhỏ cho `/tasks`; B9 là một bài khó hơn (mini RAG) trên resource `/notes`. Vị trí gợi ý có comment `# TODO Bx` trong `app/routers/tasks_routes.py` hoặc `app/routers/notes_routes.py`; một số bài cần sửa thêm schema trong `app/models.py`.

Mỗi bài đã có sẵn 1-2 test acceptance đang FAIL trong `tests/test_tasks.py` hoặc `tests/test_notes.py` (tên `test_bX_...`, liệt kê cụ thể ở từng mục bài bên dưới) — đó chính là **tiêu chí chấp nhận khách quan** của bài. Bạn nên mở test đó ra đọc trước, không chỉ đọc phần mô tả, vì test là thứ quyết định bài "xong" hay chưa.

Trước khi mở agent, Bạn nên tự đọc hết mục đề bài tương ứng (yêu cầu + test acceptance có sẵn) và hình dung sơ bộ cách làm — kể cả khi Bạn định để agent viết toàn bộ code. Việc này giúp Bạn:

- Nhận ra ngay khi agent hiểu sai đề, thay vì tin theo vì "trông có vẻ chạy được".
- Copy nguyên văn yêu cầu bài vào prompt thay vì diễn giải lại qua trí nhớ, giúp giảm sai lệch.

**Không đổi đề bài theo gợi ý của AI.** Nếu agent đề xuất một cách làm khác (đổi status code, đổi shape response, gộp nhiều bài lại...), Bạn quyết định có chấp nhận không — đừng để agent tự ý đổi tiêu chí chấp nhận. Điểm nghiên cứu là so sánh cách các Bạn cộng tác với agent trên **cùng một yêu cầu**, nên đề bài cần giữ nguyên.

### Bước 3 — Vibe coding cùng AI agent

Đây là bước quan trọng nhất để dữ liệu nghiên cứu có ý nghĩa. "Vibe coding" không có nghĩa là thả agent tự bơi rồi copy-paste kết quả — nó vẫn cần một quy trình để Bạn giữ quyền kiểm soát chất lượng trong lúc để agent viết phần lớn code. Gợi ý quy trình từng lượt:

**1. Prompt đầu tiên — đưa đủ ngữ cảnh, một bài một lượt**

- Nêu rõ đang làm mã bài nào (ví dụ `B2`), dán nguyên văn yêu cầu + gợi ý test từ README thay vì tóm tắt lại.
- Trỏ đúng file cần sửa, ví dụ: *"Sửa `app/routers/tasks_routes.py`, có thể cần sửa thêm `app/models.py`"*.
- Nêu rõ tiêu chí chấp nhận (acceptance criteria) ngay trong prompt: status code mong đợi, response body mẫu, các case lỗi cần xử lý — để agent tự đối chiếu trước khi trả lời Bạn, thay vì Bạn phải tự soát toàn bộ sau đó. Dán kèm nguyên văn test acceptance `test_bX_...` tương ứng (xem tên test ở từng mục bài) để agent bám sát đúng, không đoán mò.
- Chỉ nhắm **một bài** trong một lượt yêu cầu. Gộp nhiều bài cùng lúc khiến agent dễ nhầm lẫn phạm vi, và khiến Bạn khó tách được lượt nào thuộc bài nào khi ghi log.
- Yêu cầu agent chạy đúng test acceptance của bài đó (`pytest -v -k test_b2`, ví dụ) sau khi sửa xong, không chỉ chạy toàn bộ `pytest` rồi báo "xanh hết".

**2. Trước khi chạy test — đọc lại diff**

- Dùng `git diff` (hoặc panel diff trong editor) để đọc toàn bộ thay đổi agent vừa tạo ra, **trước khi** chạy `pytest`. Đừng chấp nhận mù code chỉ vì test xanh — test có thể xanh do agent sửa thẳng test acceptance `test_bX_...` cho khớp với code sai, thay vì sửa code cho đúng.
- Kiểm tra agent có đụng vào file/test ngoài phạm vi bài đang làm không (ví dụ sửa luôn `app/database.py`, xóa test cũ...). Nếu có, hỏi lại lý do trước khi đồng ý.

**3. Chạy test ngay sau mỗi lượt sửa**

```bash
pytest -v
```

- Chạy sau **mỗi lượt** agent sửa code, không dồn nhiều bài rồi mới test — nếu có lỗi Bạn sẽ khó biết lượt nào gây ra.
- Sau khi làm xong bài nào, test `test_bX_...` của **đúng bài đó** phải chuyển sang PASS, cùng với test của các bài đã làm trước đó. Các bài chưa làm tới vẫn còn đỏ — bình thường, không phải lỗi.
- Không để agent sửa test acceptance `test_bX_...` cho dễ pass (ví dụ đổi status code kỳ vọng trong test cho khớp với code sai) — đó là gian lận kết quả, không phải làm bài.

**4. Nếu agent sai — tiếp tục hội thoại, đừng tự sửa tay im lặng**

- Dán nguyên văn traceback/log lỗi vào prompt tiếp theo, không diễn giải chung chung như "bị lỗi rồi".
- Mỗi lần Bạn phải prompt lại để sửa tính là **1 lượt (turn)** — đây chính là số liệu nghiên cứu, không phải điểm trừ. Đếm thật, không làm tròn xuống.
- Nếu agent lặp lại **cùng một lỗi** 2-3 lượt liên tiếp, dừng lại thay vì lặp lại y nguyên prompt — viết lại yêu cầu rõ ràng hơn, hoặc tự đọc code để chỉ đúng dòng gây lỗi cho agent.
- Nếu sau nhiều lượt agent vẫn không ra được bản chạy đúng, Bạn có thể tự sửa tay phần còn thiếu — nhưng phải ghi rõ điều này trong `--notes` khi log (xem Bước 5), vì đó là quan sát quan trọng của nghiên cứu.

**5. Với bài khó (B9 — mini RAG)**

- Nếu agent đề xuất gọi API embedding hoặc LLM ngoài (OpenAI, v.v.), **từ chối** và yêu cầu giải pháp tính điểm liên quan hoàn toàn local — đúng như đề bài yêu cầu, để không phát sinh API key/secret trong bài làm.
- Yêu cầu agent giải thích ngắn gọn thuật toán đã chọn (word overlap, TF-IDF...) trước khi Bạn chấp nhận — đây là bài đo tư duy giải thuật, không phải chỉ đo code chạy được.

### Bước 4 — Viết thêm test của riêng Bạn

Test acceptance `test_bX_...` có sẵn chỉ là điều kiện **tối thiểu** để coi là "xong" — nó không phủ hết mọi edge case. Với mỗi bài, Bạn viết thêm **ít nhất 1 test của riêng mình** trong `tests/test_tasks.py` (B1-B8) hoặc `tests/test_notes.py` (B9), nhắm vào một case mà test acceptance chưa kiểm tra. Ví dụ: B1 acceptance test chỉ kiểm tra `title=""` và `title="   "`; Bạn có thể tự thêm test cho `title` chỉ có tab/xuống dòng, hoặc kiểm tra task tạo thành công vẫn giữ đúng `title` không đổi.

Yêu cầu agent viết test bổ sung này, rồi tự hỏi: *test này có thật sự bắt được lỗi nếu code sai không, hay chỉ đang assert cho có?*

Chạy lại toàn bộ:

```bash
pytest -v
```

Test của bài đang làm (acceptance + test tự viết) và các bài đã làm trước đó phải xanh. Không sửa hoặc xóa test acceptance chỉ để cho qua.

### Bước 5 — Yêu cầu chính AI agent ghi log

Sau khi dừng mỗi bài (dù `pass`, `partial` hay `fail`), Bạn yêu cầu **chính agent vừa làm việc với mình** chạy lệnh log — không tự tay điền JSON, vì mục đích là ghi lại đúng góc nhìn của agent về lượt làm việc đó. Nếu làm đủ 9 bài thì cần 9 entry log riêng, mỗi entry ứng với một mã bài:

```bash
python ai-log/ai_log.py add \
  --member "Nguyen Van A" \
  --task B1 \
  --tool chatgpt \
  --turns 3 \
  --outcome pass \
  --prompt "Hoàn thiện B1: validate title rỗng cho POST /tasks và thêm test" \
  --response "Sửa create_task, raise 422 nếu title rỗng/toàn khoảng trắng; thêm test tương ứng" \
  --notes "Lượt đầu agent quên case toàn khoảng trắng, phải nhắc lại"
```

Các trường quan trọng:

| Tham số | Ý nghĩa |
|---|---|
| `--member` | Tên hoặc MSSV của Bạn. |
| `--task` | Mã bài `B1` đến `B9`. |
| `--tool` | Công cụ AI đã dùng: `chatgpt`, `claude`, `cursor`, `copilot`, `gemini`, hoặc `khac`. |
| `--turns` | Số lượt hỏi-đáp **thật sự** đã dùng, đếm theo Bước 3. |
| `--outcome` | `pass`, `partial`, hoặc `fail`. |
| `--prompt` | Prompt chính hoặc tóm tắt prompt chính đã gửi agent. |
| `--response` | Agent đã sửa gì, thêm gì, quyết định kỹ thuật nào. |
| `--notes` | Agent hiểu sai chỗ nào, Bạn phải tự sửa gì, hoặc quan sát đáng chú ý — kể cả khi Bạn phải sửa tay. |

Lệnh này tạo dữ liệu trong `ai-log/entries/`; các file đó phải được commit cùng bài làm — `pr-guard` sẽ chặn PR nếu Bạn sửa `app/`/`tests/` mà thiếu file log tương ứng.

Ngoài `pr-guard` (chạy trên CI khi mở PR), việc log còn được kiểm tra **ngay tại local**: `tests/test_zz_ai_log.py` là test bắt buộc thứ 13, tự động đọc `ai-log/entries/*.json` và fail nếu thiếu log cho bất kỳ mã bài nào trong B1-B9. Test này chỉ PASS khi Bạn đã log đủ cả 9 bài — nên dù các bài B1-B9 đã code đúng hết, `pytest -v` vẫn chưa xanh toàn bộ cho tới khi log xong bài cuối cùng.

### Bước 6 — Commit sau mỗi bài, chỉ mở Pull Request khi đã xong

```bash
git add app/ tests/ ai-log/entries/
git commit -m "B1: validate title rong cho POST /tasks"
git push
```

Commit (và push) theo từng bài để dễ đối chiếu với log tương ứng — nhưng **chưa mở Pull Request vội**. Job `build-and-test` trong `pr-guard.yml` chạy `pytest -v` cho **toàn bộ** test trong repo, kể cả `test_bX_...` của những bài Bạn chưa làm tới — nên PR mở giữa chừng sẽ luôn đỏ ở bước test, dù bài Bạn vừa làm đã đúng.

Chỉ mở Pull Request về nhánh chính của fork **sau khi đã hoàn thành toàn bộ các bài được giao** (9 bài, hoặc đúng số bài giảng viên phân công) và `pytest -v` đã xanh hết. Lúc đó `pr-guard.yml` sẽ tự chạy kiểm tra secret, PII, AI log, và test — Bạn nộp link repo (hoặc link PR) sau khi tất cả job của `pr-guard` xanh.

## Danh sách 9 bài

B1-B8 xoay quanh resource `Task`. Rule chung:

- Endpoint task là public endpoint, không cần đăng nhập.
- Task không tồn tại thì trả `404`.
- Mỗi bài có sẵn test acceptance `test_bX_...` (đang FAIL) — làm bài để test đó PASS, cộng thêm ít nhất 1 test tự viết (xem Bước 4).

### B1 — Validate create task

Hoàn thiện `POST /tasks`:

- `title` không được rỗng.
- `title` chỉ chứa khoảng trắng cũng không hợp lệ.
- Nếu vi phạm, trả `422` với thông báo lỗi rõ ràng.

Test acceptance có sẵn (đang FAIL): `tests/test_tasks.py::test_b1_create_task_empty_title_rejected`, `test_b1_create_task_blank_title_rejected`.

### B2 — Delete task

Thêm endpoint:

```text
DELETE /tasks/{task_id}
```

Yêu cầu:

- Xóa được task đã tồn tại.
- Xóa thành công trả `204` hoặc response rõ ràng theo lựa chọn của Bạn, miễn test nhất quán.
- Task không tồn tại trả `404`.

Test acceptance có sẵn (đang FAIL): `tests/test_tasks.py::test_b2_delete_task_then_get_returns_404`.

### B3 — Update task title

Thêm endpoint:

```text
PATCH /tasks/{task_id}
```

Yêu cầu:

- Cho phép sửa `title`.
- Tái dùng rule validate ở B1.
- Không tự ý đổi field `done`.
- Task không tồn tại trả `404`.

Test acceptance có sẵn (đang FAIL): `tests/test_tasks.py::test_b3_patch_task_title_success`, `test_b3_patch_task_title_empty_rejected`.

### B4 — Add task description

Mở rộng task có field:

```text
description: str | None
```

Yêu cầu:

- `POST /tasks` nhận được `description` tùy chọn.
- `GET /tasks` và `GET /tasks/{task_id}` trả kèm `description`.
- Nếu không gửi `description`, giá trị mặc định là `None` hoặc chuỗi rỗng, nhưng phải nhất quán trong test.

Test acceptance có sẵn (đang FAIL): `tests/test_tasks.py::test_b4_create_task_with_description`.

### B5 — Update task description

Mở rộng `PATCH /tasks/{task_id}`:

- Cho phép sửa `description`.
- Cho phép sửa riêng `description` mà không cần đổi `title`.
- Task không tồn tại trả `404`.

Test acceptance có sẵn (đang FAIL): `tests/test_tasks.py::test_b5_patch_task_description`.

### B6 — Mark task incomplete

Thêm endpoint:

```text
PATCH /tasks/{task_id}/reopen
```

Yêu cầu:

- Nếu task đang `done=True`, endpoint này đổi về `done=False`.
- Task không tồn tại trả `404`.
- Không đổi `title` hoặc `description`.

Test acceptance có sẵn (đang FAIL): `tests/test_tasks.py::test_b6_reopen_task`.

### B7 — Filter tasks by done

Mở rộng:

```text
GET /tasks?done=true
GET /tasks?done=false
```

Yêu cầu:

- Không truyền `done` thì vẫn trả tất cả task như baseline.
- `done=true` chỉ trả task đã hoàn thành.
- `done=false` chỉ trả task chưa hoàn thành.
- Không làm thay đổi dữ liệu task.

Test acceptance có sẵn (đang FAIL): `tests/test_tasks.py::test_b7_filter_tasks_by_done`.

### B8 — Simple pagination

Mở rộng:

```text
GET /tasks?page=1&page_size=10
```

Yêu cầu:

- `page` mặc định là `1`.
- `page_size` mặc định là `10`.
- `page` và `page_size` phải là số dương.
- Trả kèm `total` để biết tổng số task trước khi phân trang.
- Không phá filter `done` nếu B7 đã được làm.

Response gợi ý:

```json
{
  "items": [
    {"id": 1, "title": "Task A", "done": false}
  ],
  "total": 25,
  "page": 1,
  "page_size": 10
}
```

Test acceptance có sẵn (đang FAIL): `tests/test_tasks.py::test_b8_pagination`.

### B9 — Mini RAG: search note theo nội dung liên quan nhất (khó)

Resource mới `Note` (`POST /notes` và `GET /notes` đã hoạt động sẵn trong code nền — xem `app/routers/notes_routes.py`). Bài này thêm bước **retrieval**, phần lõi của một hệ RAG (Retrieval-Augmented Generation), nhưng chạy hoàn toàn local — **không gọi API embedding hay LLM ngoài**, để không phát sinh secret/API key trong bài làm.

Thêm endpoint:

```text
GET /notes/search?q=<query>&top_k=3
```

Yêu cầu:

- Tự cài đặt một hàm tính độ liên quan giữa `q` và `content` của từng note — gợi ý: đếm số từ trùng (word overlap) hoặc TF-IDF + cosine similarity tự viết bằng `dict`/`Counter`, không dùng thư viện ngoài (không `sklearn`, không gọi API embedding).
- Trả về tối đa `top_k` note có điểm cao nhất, **sắp xếp giảm dần theo score**.
- Note có điểm bằng 0 (không liên quan) bị loại khỏi kết quả.
- Không có note nào khớp → trả về mảng rỗng `[]` (không phải `404`).
- `q` rỗng hoặc chỉ có khoảng trắng → `422`.
- `top_k` mặc định là `3`, phải là số dương; `top_k` lớn hơn số note phù hợp thì trả về tất cả note phù hợp.
- Response dùng schema `NoteSearchResult` (gợi ý sẵn trong `app/models.py`): mỗi item có `id`, `content`, `score`.

Test acceptance có sẵn (đang FAIL): `tests/test_notes.py::test_b9_notes_search_relevant`, `test_b9_notes_search_empty_query_rejected`.

Gợi ý test tự viết thêm: tạo nhiều note cùng liên quan, kiểm tra `top_k` giới hạn đúng số lượng và thứ tự giảm dần theo `score`.

Vì sao bài này khó hơn B1-B8: không có thao tác DB đơn thuần (lookup theo id, filter theo field) mà đòi hỏi agent tự thiết kế thuật toán chấm điểm/xếp hạng, xử lý edge case (rỗng, không khớp, tokenize), và giải thích được lựa chọn thuật toán — phù hợp để quan sát cách Bạn và agent tư duy một bài toán mở thay vì áp khuôn CRUD có sẵn.

## Tiêu chí hoàn thành mỗi bài

- Test acceptance `test_bX_...` có sẵn của bài đang làm chuyển từ FAILED sang PASSED.
- Có thêm ít nhất 1 test tự viết trong `tests/test_tasks.py` (B1-B8) hoặc `tests/test_notes.py` (B9) — xem Bước 4.
- `pytest -v` xanh cho các bài đã làm (bài chưa làm vẫn đỏ là bình thường).
- Không làm hỏng hành vi CRUD của các bài đã làm trước đó, không sửa test acceptance để né lỗi.
- Có log do chính AI agent tạo bằng `python ai-log/ai_log.py add ...`, đã commit cùng PR.

Riêng `tests/test_zz_ai_log.py` (test thứ 13) chỉ PASS khi **toàn bộ 9 bài đều đã có log** — test này không thuộc về 1 bài cụ thể nào, mà là điều kiện chung để coi cả bài làm là hoàn tất.

## Gợi ý chấm nghiên cứu

Phần code chỉ là một phần. Khi phân tích dữ liệu, nên xem thêm:

- Bạn có đưa đủ ngữ cảnh cho agent không.
- Prompt có tiêu chí chấp nhận rõ không.
- Agent sai ở đâu và Bạn phát hiện thế nào.
- Số lượt hỏi-đáp để đạt `pass`.
- Test mới có thật sự bắt được hành vi chính không.
- Log có trung thực và đủ thông tin để tái dựng quá trình cộng tác không.
