import os
import json
import httpx

def parse_ai_logs(log_path):
    """
    Parses the student's uploaded log file (json or jsonl) and returns a list of log entries.
    """
    entries = []
    if not log_path or not os.path.exists(log_path):
        return entries
    
    try:
        with open(log_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return entries
            
            # Try parsing as JSONL
            for line in content.split("\n"):
                if line.strip():
                    try:
                        entries.append(json.loads(line.strip()))
                    except json.JSONDecodeError:
                        continue
            
            # If no entries, try parsing as a single JSON array or object
            if not entries:
                try:
                    data = json.loads(content)
                    if isinstance(data, list):
                        entries = data
                    elif isinstance(data, dict):
                        entries = [data]
                except json.JSONDecodeError:
                    pass
    except Exception as e:
        print(f"Error parsing log file: {e}")
    
    return entries

def fallback_local_grader(answers, log_entries):
    """
    Grading essays locally based on answers length, keywords, and log matching logic.
    Provides realistic grading and detailed feedback when API Key is missing.
    """
    results = {}
    total_score = 0
    cheat_signals = 0

    # Essay 1: e1 (AI code failure & prompt recovery)
    ans_e1 = answers.get("e1", "").strip()
    e1_score = 0
    e1_feedback = ""
    if len(ans_e1) < 20:
        e1_score = 30
        e1_feedback = "Câu trả lời quá ngắn. Cần mô tả chi tiết lỗi của AI và cách bạn sửa đổi."
        cheat_signals += 1
    else:
        # Check if they mention any task B1-B9
        mentioned_task = None
        for i in range(1, 10):
            if f"B{i}" in ans_e1:
                mentioned_task = f"B{i}"
                break
        
        if mentioned_task:
            # Check if this task exists in logs
            task_logs = [log for log in log_entries if log.get("task") == mentioned_task]
            if task_logs:
                e1_score = 90
                e1_feedback = f"Tốt. Câu trả lời khớp với lịch sử tương tác task {mentioned_task} trong AI Log."
            else:
                e1_score = 60
                e1_feedback = f"Nhận xét về task {mentioned_task} nhưng không tìm thấy log tương ứng trong Repo 1. Nghi vấn thiếu trung thực."
                cheat_signals += 2
        else:
            e1_score = 80
            e1_feedback = "Mô tả lỗi tốt, nhưng nên nêu cụ thể mã bài tập (B1-B9) bị lỗi."

    # Essay 2: e2 (Logic explanation of a task)
    ans_e2 = answers.get("e2", "").strip()
    e2_score = 0
    e2_feedback = ""
    if len(ans_e2) < 30:
        e2_score = 30
        e2_feedback = "Giải thích quá sơ sài. Chưa làm rõ được luồng hoạt động chính từ Request đến Response."
    else:
        # Check for key backend terms
        keywords = ["request", "response", "fastapi", "route", "database", "validate", "model", "query"]
        match_count = sum(1 for kw in keywords if kw in ans_e2.lower())
        if match_count >= 3:
            e2_score = 95
            e2_feedback = "Giải thích mạch lạc, hiểu rõ luồng đi của dữ liệu từ FastAPI router đến database."
        else:
            e2_score = 75
            e2_feedback = "Giải thích được logic cơ bản nhưng chưa sử dụng đúng thuật ngữ kỹ thuật của hệ thống."

    # Essay 3: e3 (Expansion of B7 query param and logic)
    ans_e3 = answers.get("e3", "").strip()
    e3_score = 0
    e3_feedback = ""
    if len(ans_e3) < 30:
        e3_score = 40
        e3_feedback = "Ý tưởng sơ sài. Chưa mô tả rõ query parameter mới."
    else:
        if "query" in ans_e3.lower() or "q" in ans_e3.lower() or "search" in ans_e3.lower():
            e3_score = 90
            e3_feedback = "Giải pháp tốt. Đã xác định đúng việc bổ sung param `q`/`query` và kết hợp điều kiện filter."
        else:
            e3_score = 70
            e3_feedback = "Ý tưởng ổn nhưng chưa đề xuất cụ thể tên query parameter để client gửi lên."

    # Essay 4: e4 (Risks of calling external API in B9)
    ans_e4 = answers.get("e4", "").strip()
    e4_score = 0
    e4_feedback = ""
    if len(ans_e4) < 20:
        e4_score = 40
        e4_feedback = "Câu trả lời quá ngắn. Chưa nêu được rủi ro bảo mật hoặc hiệu năng."
    else:
        risks = ["api key", "rò rỉ", "bảo mật", "chậm", "tốc độ", "mạng", "chi phí", "giới hạn", "leak"]
        has_risk = any(risk in ans_e4.lower() for risk in risks)
        if has_risk:
            e4_score = 95
            e4_feedback = "Chính xác. Rò rỉ API Key và làm chậm hệ thống (latency) do gọi API bên thứ ba là các rủi ro cốt lõi."
        else:
            e4_score = 70
            e4_feedback = "Nêu được rủi ro nhưng chưa chỉ ra được các vấn đề cốt lõi về bảo mật (API Key) hay hiệu năng."

    # Essay 5: e5 (Outcome partial/fail verification)
    ans_e5 = answers.get("e5", "").strip()
    e5_score = 0
    e5_feedback = ""
    
    # Check if there are any fail/partial tasks in log
    actual_fail_tasks = [log.get("task") for log in log_entries if log.get("outcome") in ["fail", "partial"]]
    
    if "không" in ans_e5.lower() or "no" in ans_e5.lower() or "không có" in ans_e5.lower():
        if not actual_fail_tasks:
            e5_score = 100
            e5_feedback = "Chính xác. Log của bạn không ghi nhận task nào bị fail hoặc partial."
        else:
            e5_score = 40
            e5_feedback = f"Khai báo sai lệch. Log của bạn có ghi nhận task {actual_fail_tasks[0]} là partial/fail nhưng bạn trả lời là không."
            cheat_signals += 3
    else:
        # Look for the task code in student answer
        claimed_task = None
        for t in actual_fail_tasks:
            if t in ans_e5:
                claimed_task = t
                break
        
        if claimed_task:
            e5_score = 95
            e5_feedback = f"Trùng khớp. Bạn đã khai báo đúng lỗi ở task {claimed_task} trùng khớp với AI Log."
        else:
            if actual_fail_tasks:
                e5_score = 60
                e5_feedback = f"Bạn mô tả lỗi nhưng không ghi đúng mã task. Log của bạn thực tế có task {', '.join(actual_fail_tasks)} bị lỗi."
            else:
                e5_score = 70
                e5_feedback = "Bạn khai báo có lỗi nhưng trong AI Log thực tế ghi nhận 100% pass. Có sự mâu thuẫn nhẹ."
                cheat_signals += 1

    results = {
        "e1": {"score": e1_score, "feedback": e1_feedback},
        "e2": {"score": e2_score, "feedback": e2_feedback},
        "e3": {"score": e3_score, "feedback": e3_feedback},
        "e4": {"score": e4_score, "feedback": e4_feedback},
        "e5": {"score": e5_score, "feedback": e5_feedback}
    }
    
    avg_score = sum(item["score"] for item in results.values()) / 5
    return {
        "essay_score": round(avg_score, 2),
        "breakdown": results,
        "cheat_penalty": cheat_signals * 5,
        "grader": "Local Grader Rule Engine (No API Key)"
    }

async def grade_essays_with_llm(answers: dict, log_path: str) -> dict:
    """
    Evaluates the student's essays and compares them against their AI logs.
    """
    log_entries = parse_ai_logs(log_path)
    
    # Check for GEMINI API key in environment
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return fallback_local_grader(answers, log_entries)
        
    # Prepare logs summary for the prompt
    logs_summary = []
    for entry in log_entries:
        logs_summary.append({
            "task": entry.get("task"),
            "outcome": entry.get("outcome"),
            "tool": entry.get("tool"),
            "turns": entry.get("turns"),
            "prompt": entry.get("prompt", "")[:100] + "...",
            "response": entry.get("response", "")[:100] + "...",
            "notes": entry.get("notes", "")
        })
        
    prompt = f"""
    Bạn là một Giám khảo chấm thi nghiêm khắc cho Lab Coach. 
    Nhiệm vụ của bạn là đánh giá 5 câu trả lời tự luận của sinh viên dựa trên bộ dữ liệu tương tác AI (AI Log) mà sinh viên đã nộp từ Repo 1.

    DỮ LIỆU TƯƠNG TÁC AI (AI LOG) CỦA SINH VIÊN:
    {json.dumps(logs_summary, ensure_ascii=False, indent=2)}

    CÂU HỎI VÀ CÂU TRẢ LỜI TỰ LUẬN CỦA SINH VIÊN:
    1. Câu 1 (e1) - Kể lại lần AI đưa ra code sai/thiếu case và cách sửa: 
       Trả lời: "{answers.get("e1", "")}"
    2. Câu 2 (e2) - Giải thích logic hoạt động của 1 endpoint trong bài B1-B9:
       Trả lời: "{answers.get("e2", "")}"
    3. Câu 3 (e3) - Thiết kế API mở rộng cho bài B7 (chèn full-text search):
       Trả lời: "{answers.get("e3", "")}"
    4. Câu 4 (e4) - Rủi ro của việc gọi API ngoài trong bài B9:
       Trả lời: "{answers.get("e4", "")}"
    5. Câu 5 (e5) - Có bài nào bị outcome là partial/fail không và mô tả:
       Trả lời: "{answers.get("e5", "")}"

    YÊU CẦU ĐÁNH GIÁ:
    - Đối với e1 và e5: Đối chiếu cực kỳ kỹ với Dữ liệu AI Log. Nếu sinh viên bịa ra lỗi không có trong log, hoặc khai báo không có lỗi trong khi log ghi nhận lỗi (hoặc ngược lại) -> tính là gian lận, trừ điểm trung thực.
    - Đối với e2 và e3: Đánh giá xem sinh viên hiểu code và thiết kế hệ thống ở mức độ nào.
    - Đối với e4: Nêu được rủi ro bảo mật (lộ API key) và hiệu năng (latency do gọi mạng ngoài).

    Hãy trả về kết quả dưới định dạng JSON duy nhất, KHÔNG ĐƯỢC CHÈN THÊM markdown block hay chữ nào khác ngoài JSON.
    Cấu trúc JSON phản hồi bắt buộc:
    {{
        "essay_score": <điểm trung bình tự luận, thang 100>,
        "cheat_penalty": <điểm phạt gian lận thêm, ví dụ 10 nếu phát hiện khai báo sai lệch log>,
        "breakdown": {{
            "e1": {{ "score": <điểm câu e1>, "feedback": "<nhận xét câu e1>" }},
            "e2": {{ "score": <điểm câu e2>, "feedback": "<nhận xét câu e2>" }},
            "e3": {{ "score": <điểm câu e3>, "feedback": "<nhận xét câu e3>" }},
            "e4": {{ "score": <điểm câu e4>, "feedback": "<nhận xét câu e4>" }},
            "e5": {{ "score": <điểm câu e5>, "feedback": "<nhận xét câu e5>" }}
        }},
        "grader": "Gemini 1.5 Flash AI Grader"
    }}
    """
    
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
        headers = {"Content-Type": "application/json"}
        payload = {
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {
                "responseMimeType": "application/json"
            }
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=headers, json=payload, timeout=30.0)
            if response.status_code == 200:
                res_data = response.json()
                text_content = res_data["candidates"][0]["content"]["parts"][0]["text"]
                return json.loads(text_content.strip())
    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        
    return fallback_local_grader(answers, log_entries)
