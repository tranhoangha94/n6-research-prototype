QUESTIONS_MCQ = [
    {
        "id": "q1",
        "question": "Giả sử code chỉ viết `if not payload.title:` (không gọi `.strip()`) trước khi từ chối request. Khi client gửi `POST /tasks` với `title=\"   \"` (chỉ chứa khoảng trắng), API sẽ trả về gì?",
        "options": [
            {"id": "A", "text": "422 — vì title rỗng sau khi loại bỏ khoảng trắng"},
            {"id": "B", "text": "201 — vì `\"   \"` không phải chuỗi rỗng nên request được coi là hợp lệ"},
            {"id": "C", "text": "400 — vì Pydantic tự động từ chối chuỗi toàn khoảng trắng"},
            {"id": "D", "text": "500 — vì server bị lỗi khi xử lý chuỗi khoảng trắng"}
        ],
        "correct_option": "B"
    },
    {
        "id": "q2",
        "question": "Gọi `DELETE /tasks/{id}` hai lần liên tiếp lên cùng một `id` đã bị xóa ở lần đầu. Lần gọi thứ hai nên trả về gì để đúng tinh thần REST?",
        "options": [
            {"id": "A", "text": "204 — coi như xóa thành công lại lần nữa"},
            {"id": "B", "text": "404 — vì task đã không còn tồn tại để xóa"},
            {"id": "C", "text": "500 — vì hệ thống gặp lỗi khi xóa vật không tồn tại"},
            {"id": "D", "text": "201 — vì đây được coi là tạo mới một hành động xóa"}
        ],
        "correct_option": "B"
    },
    {
        "id": "q3",
        "question": "`PATCH /tasks/{task_id}` chỉ nhận field `title`, không được tự ý đổi field `done` dù client không gửi field đó lên. Đây là nguyên tắc thiết kế API nào?",
        "options": [
            {"id": "A", "text": "Partial update chỉ nên thay đổi field được gửi lên, giữ nguyên các field khác"},
            {"id": "B", "text": "PUT và PATCH luôn hoạt động giống hệt nhau nên không cần phân biệt"},
            {"id": "C", "text": "Field `done` bắt buộc phải được client gửi kèm mỗi lần PATCH"},
            {"id": "D", "text": "API REST không cho phép sửa từng field riêng lẻ"}
        ],
        "correct_option": "A"
    },
    {
        "id": "q4",
        "question": "Task được tạo không kèm `description`. Response trả về `description: null` thay vì `description: \"\"`. Ưu điểm của cách này là gì?",
        "options": [
            {"id": "A", "text": "Không có ưu điểm gì khác biệt, hai cách hoàn toàn tương đương"},
            {"id": "B", "text": "`null` phân biệt rõ \"chưa từng có dữ liệu\" với \"có dữ liệu nhưng là chuỗi rỗng\", còn `\"\"` thì không phân biệt được hai trường hợp này"},
            {"id": "C", "text": "`null` giúp giảm dung lượng response so với `\"\"`"},
            {"id": "D", "text": "`\"\"` luôn gây lỗi validate còn `null` thì không"}
        ],
        "correct_option": "B"
    },
    {
        "id": "q5",
        "question": "Nếu schema cho `PATCH /tasks/{id}` bắt buộc cả `title` lẫn `description` (không dùng kiểu Optional), điều gì xảy ra khi client chỉ muốn sửa riêng `description`?",
        "options": [
            {"id": "A", "text": "Request vẫn thành công bình thường vì FastAPI tự điền giá trị mặc định"},
            {"id": "B", "text": "Request bị từ chối (422) vì thiếu field `title` bắt buộc — dù client không có ý định sửa title"},
            {"id": "C", "text": "`title` sẽ tự động được giữ nguyên giá trị cũ mà không cần gửi lên"},
            {"id": "D", "text": "Không có gì khác biệt, vì PATCH luôn cho phép gửi thiếu field"}
        ],
        "correct_option": "B"
    },
    {
        "id": "q6",
        "question": "Vì sao nên có endpoint riêng `PATCH /tasks/{id}/reopen` thay vì cho phép client gửi `PATCH /tasks/{id}` với body `{\"done\": false}`?",
        "options": [
            {"id": "A", "text": "Vì FastAPI không cho phép PATCH thay đổi field kiểu boolean"},
            {"id": "B", "text": "Vì tách riêng hành động nghiệp vụ giúp kiểm soát chặt field nào được đổi qua endpoint nào, tránh client tự ý đổi `done` qua endpoint sửa title"},
            {"id": "C", "text": "Vì endpoint reopen luôn xử lý nhanh hơn PATCH thông thường"},
            {"id": "D", "text": "Không có lý do kỹ thuật, chỉ là quy ước đặt tên cho đẹp"}
        ],
        "correct_option": "B"
    },
    {
        "id": "q7",
        "question": "Cho 3 task: `{id:1, done:true}`, `{id:2, done:false}`, `{id:3, done:true}`. Gọi `GET /tasks?done=true` trả về ID nào?",
        "options": [
            {"id": "A", "text": "[1, 2, 3]"},
            {"id": "B", "text": "[2]"},
            {"id": "C", "text": "[1, 3]"},
            {"id": "D", "text": "[] (mảng rỗng)"}
        ],
        "correct_option": "C"
    },
    {
        "id": "q8",
        "question": "Có 23 task, gọi `GET /tasks?page=3&page_size=10`. Trang này có bao nhiêu item, và `total` trả về bao nhiêu?",
        "options": [
            {"id": "A", "text": "10 item, total = 23"},
            {"id": "B", "text": "3 item, total = 23"},
            {"id": "C", "text": "3 item, total = 30"},
            {"id": "D", "text": "0 item, total = 23"}
        ],
        "correct_option": "B"
    },
    {
        "id": "q9",
        "question": "Thuật toán word-overlap tính điểm liên quan bằng cách đếm số từ trùng giữa query và content. Hạn chế lớn nhất của cách này so với TF-IDF là gì?",
        "options": [
            {"id": "A", "text": "Word-overlap không thể chạy local, luôn cần gọi API ngoài"},
            {"id": "B", "text": "Word-overlap cho điểm ngang nhau giữa từ hiếm và từ phổ biến (như \"là\", \"và\"), khiến note chứa nhiều từ phổ biến dễ bị đánh giá liên quan sai"},
            {"id": "C", "text": "Word-overlap chỉ hoạt động với tiếng Anh, không hoạt động với tiếng Việt"},
            {"id": "D", "text": "Word-overlap luôn trả về điểm số âm"}
        ],
        "correct_option": "B"
    }
]

QUESTIONS_ESSAY = [
    {
        "id": "e1",
        "question": "Kể lại 1 lần agent AI của bạn đưa ra code SAI hoặc thiếu case khi làm một trong các bài B1-B9. Bạn phát hiện ra bằng cách nào (đọc diff, chạy test, đọc traceback...)? Bạn đã prompt lại agent như thế nào để sửa đúng?"
    },
    {
        "id": "e2",
        "question": "Chọn 1 bài bất kỳ trong B1-B9 bạn đã làm, giải thích **bằng lời của chính bạn** (không được chép lại comment/docstring trong code) logic chính của endpoint đó hoạt động ra sao, từ lúc nhận request đến lúc trả response."
    },
    {
        "id": "e3",
        "question": "Nếu phải mở rộng bài B7 (filter theo `done`) để hỗ trợ thêm tìm kiếm full-text theo `title`, bạn sẽ thiết kế lại query param và luồng xử lý ra sao? Không cần viết code, chỉ mô tả thiết kế."
    },
    {
        "id": "e4",
        "question": "Bài B9 yêu cầu không được gọi API embedding/LLM ngoài để tính điểm liên quan. Nêu 1 rủi ro cụ thể có thể xảy ra nếu học viên vẫn gọi API ngoài trong bài nộp."
    },
    {
        "id": "e5",
        "question": "Trong log AI bạn tự ghi (`ai-log/entries`), có bài nào bạn ghi `outcome` là \"partial\" hoặc \"fail\" không? Nếu có, mô tả lại vì sao agent không ra được kết quả đúng ngay, và bạn đã tự làm gì để hoàn thiện nốt phần còn thiếu."
    }
]
