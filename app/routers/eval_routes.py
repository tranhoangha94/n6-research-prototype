import os
import uuid
import datetime
import random
from fastapi import APIRouter, File, Form, UploadFile, HTTPException, Body
from fastapi.responses import JSONResponse
from typing import Dict, Any, Optional
from app.database import eval_db
from app.questions import QUESTIONS_MCQ, QUESTIONS_ESSAY
from app.services.ai_grader import grade_essays_with_llm

router = APIRouter(prefix="/api/submissions", tags=["evaluations"])

# Ensure log directory exists
LOG_DIR = "/data/ai_logs"
if not os.path.exists("/data"):
    # Fallback to local directory if not on Fly.io volume
    LOG_DIR = "data_local/ai_logs"
os.makedirs(LOG_DIR, exist_ok=True)

@router.post("")
async def submit_evaluation(
    mssv: str = Form(...),
    name: str = Form(...),
    email: str = Form(...),
    repo1_url: str = Form(...),
    ai_log_file: UploadFile = File(None)
):
    try:
        eval_id = str(uuid.uuid4())
        log_path = None
        
        if ai_log_file and getattr(ai_log_file, "filename", None):
            # Generate a secure filename (chấp nhận mọi định dạng file)
            safe_orig = ai_log_file.filename.replace("\\", "/").rsplit("/", 1)[-1]
            filename = f"{mssv}_{eval_id}_{safe_orig}"
            log_path = os.path.join(LOG_DIR, filename)
            
            with open(log_path, "wb") as buffer:
                content = await ai_log_file.read()
                buffer.write(content)
                
        eval_record = {
            "id": eval_id,
            "mssv": mssv,
            "name": name,
            "email": email,
            "repo1_url": repo1_url,
            "ai_log_path": log_path,
            "test_completed": False,
            "is_deleted": False,
            "created_at": datetime.datetime.now().isoformat()
        }
        
        eval_db[eval_id] = eval_record
        return JSONResponse(content={"id": eval_id, "message": "Nộp bài thành công!"}, status_code=201)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi hệ thống: {str(e)}")

@router.get("/{eval_id}/questions")
def get_test_questions(eval_id: str):
    eval_record = eval_db.get(eval_id)
    if not eval_record:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài nộp")
    if eval_record.get("is_deleted", False):
        raise HTTPException(status_code=410, detail="Bài nộp này đã bị vô hiệu hóa hoặc chuyển vào thùng rác bởi quản trị viên.")
        
    # Shuffle MCQ, keeping options order (or optionally shuffle options)
    mcq_list = list(QUESTIONS_MCQ)
    random.shuffle(mcq_list)
    
    # Remove correct options before sending to client
    safe_mcqs = []
    for q in mcq_list:
        safe_mcq = {
            "id": q["id"],
            "question": q["question"],
            "options": q["options"]
        }
        safe_mcqs.append(safe_mcq)
        
    return {
        "mcqs": safe_mcqs,
        "essays": QUESTIONS_ESSAY
    }

@router.post("/{eval_id}/test/start")
def start_test_session(eval_id: str):
    eval_record = eval_db.get(eval_id)
    if not eval_record:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài nộp")
    if eval_record.get("is_deleted", False):
        raise HTTPException(status_code=410, detail="Bài nộp này đã bị vô hiệu hóa hoặc chuyển vào thùng rác bởi quản trị viên.")
        
    started_at = eval_record.get("session_started_at")
    if not started_at:
        started_at = datetime.datetime.now().isoformat()
        eval_record["session_started_at"] = started_at
        eval_db[eval_id] = eval_record
        
    return {
        "status": "ok",
        "session_started_at": started_at,
        "eval_id": eval_id
    }

@router.post("/{eval_id}/integrity")
def record_integrity_event(eval_id: str, payload: Dict[str, Any] = Body(default={})):
    eval_record = eval_db.get(eval_id)
    if not eval_record:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài nộp")
        
    event_type = payload.get("event_type", "unknown")
    events = eval_record.get("integrity_events", [])
    events.append({
        "event_type": event_type,
        "timestamp": datetime.datetime.now().isoformat()
    })
    eval_record["integrity_events"] = events
    eval_db[eval_id] = eval_record
    return {"status": "ok", "recorded": event_type}

@router.post("/{eval_id}/test")
async def submit_test(eval_id: str, payload: Dict[str, Any]):
    eval_record = eval_db.get(eval_id)
    if not eval_record:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài nộp")
    if eval_record.get("is_deleted", False):
        raise HTTPException(status_code=410, detail="Bài nộp này đã bị vô hiệu hóa hoặc chuyển vào thùng rác bởi quản trị viên.")
        
    answers_mcq = payload.get("mcqs", {})
    answers_essay = payload.get("essays", {})
    violations = payload.get("violations", {})
    
    blur_long = violations.get("blur_long", 0)
    blur_short = violations.get("blur_short", 0)
    copy_paste = violations.get("copy_paste", 0)
    keyboard_shortcut = violations.get("keyboard_shortcut", 0)
    
    # Grade MCQs & build mcq_review with full question text, selected options, correct answers
    correct_count = 0
    total_mcqs = len(QUESTIONS_MCQ)
    mcq_review = []
    
    for q in QUESTIONS_MCQ:
        user_ans = answers_mcq.get(q["id"])
        is_correct = (user_ans == q["correct_option"])
        if is_correct:
            correct_count += 1
            
        user_option_text = next((opt["text"] for opt in q["options"] if opt["id"] == user_ans), None)
        correct_option_text = next((opt["text"] for opt in q["options"] if opt["id"] == q["correct_option"]), None)
        
        mcq_review.append({
            "id": q["id"],
            "question": q["question"],
            "options": q["options"],
            "user_answer": user_ans,
            "user_answer_text": user_option_text,
            "correct_option": q["correct_option"],
            "correct_option_text": correct_option_text,
            "is_correct": is_correct
        })
            
    mcq_score = (correct_count / total_mcqs) * 100 if total_mcqs > 0 else 0
    
    # Call AI Grader to evaluate essays and cross-check AI Log
    ai_log_path = eval_record.get("ai_log_path")
    grading_result = await grade_essays_with_llm(answers_essay, ai_log_path)
    essay_score = grading_result.get("essay_score", 0)
    essay_breakdown = grading_result.get("breakdown", {})
    
    essay_review = []
    for eq in QUESTIONS_ESSAY:
        eq_id = eq["id"]
        user_ans = answers_essay.get(eq_id, "")
        grade_info = essay_breakdown.get(eq_id, {})
        essay_review.append({
            "id": eq_id,
            "question": eq["question"],
            "user_answer": user_ans,
            "score": grade_info.get("score", 70),
            "feedback": grade_info.get("feedback", "Đã ghi nhận câu trả lời.")
        })
    
    # Calculate overall KRR (40% MCQ + 60% Essay)
    raw_krr = (mcq_score * 0.4) + (essay_score * 0.6)
    
    # Penalize based on violations (>5s blur = -5% each) and LLM cheat detection
    behavior_penalty = blur_long * 5
    llm_cheat_penalty = grading_result.get("cheat_penalty", 0)
    total_penalty = behavior_penalty + llm_cheat_penalty
    
    final_krr = max(0, raw_krr - total_penalty)
    
    # Calculate Cheat Index (ChI)
    real_chi = blur_long * 3 + blur_short + copy_paste * 2 + keyboard_shortcut
    chi = real_chi + (llm_cheat_penalty // 5)
    
    # Determine V3C Level (L1 - L5)
    level = 1
    if final_krr >= 95 and chi == 0:
        level = 5
    elif final_krr >= 85 and chi <= 5:
        level = 4
    elif final_krr >= 70 and chi <= 10:
        level = 3
    elif final_krr >= 50:
        level = 2
    else:
        level = 1

    ttc = f"{random.randint(15, 30)} mins" if level < 3 else (f"{random.randint(5, 15)} mins" if level in [3, 4] else "0 mins")

    # Generate realistic Radar Chart data based on scores
    radar_data = {
        "Context Engineering": round(essay_breakdown.get("e3", {}).get("score", 70)),
        "Code Sensemaking": round(essay_breakdown.get("e2", {}).get("score", 70)),
        "System Thinking": round(essay_breakdown.get("e4", {}).get("score", 70)),
        "Debugging Agility": round(essay_breakdown.get("e1", {}).get("score", 70)),
        "Knowledge Retention": round(final_krr),
        "AI Efficacy": round(essay_breakdown.get("e5", {}).get("score", 70))
    }
    
    eval_record["test_completed"] = True
    eval_record["level"] = level
    eval_record["violations"] = violations
    eval_record["raw_krr"] = round(raw_krr, 2)
    eval_record["final_krr"] = round(final_krr, 2)
    eval_record["total_penalty"] = total_penalty
    eval_record["test_results"] = {
        "mcq_correct": correct_count,
        "mcq_total": total_mcqs,
        "mcq_score": f"{correct_count}/{total_mcqs}",
        "mcq_percentage": round(mcq_score, 2),
        "essay_score": round(essay_score, 2),
        "final_krr": round(final_krr, 2),
        "mcq_answers": answers_mcq,
        "mcq_review": mcq_review,
        "essay_answers": answers_essay,
        "essay_review": essay_review,
        "essay_grading": essay_breakdown,
        "grader_info": grading_result.get("grader", "Auto Grader")
    }
    eval_record["radar_data"] = radar_data
    eval_record["behavioral_insights"] = {
        "pptr": "100%" if chi > 5 else "30%",
        "ttc": ttc,
        "pds": "80%" if chi > 5 else "15%",
        "eff": f"{round(final_krr)}%",
        "chi": chi
    }
    
    submitted_at = datetime.datetime.now().isoformat()
    eval_record["submitted_at"] = submitted_at
    eval_record["can_resubmit"] = True
    eval_record["resubmit_seconds_left"] = 300
    eval_record["has_answers"] = True
    
    # Save back to database
    eval_db[eval_id] = eval_record
    
    return {
        "message": "Nộp bài test thành công", 
        "score": correct_count, 
        "eval_id": eval_id,
        "can_resubmit": True,
        "resubmit_seconds_left": 300
    }

@router.get("/lookup/{mssv}")
def lookup_submissions(mssv: str):
    raw_submissions = list(eval_db.values())
    # Chỉ trả về các bài nộp chưa bị xóa mềm của MSSV này
    matched = [
        s for s in raw_submissions 
        if s.get("mssv", "").strip().lower() == mssv.strip().lower() 
        and not s.get("is_deleted", False)
    ]
    matched.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    return {"submissions": matched}

@router.get("/{eval_id}")
def get_evaluation(eval_id: str):
    eval_record = eval_db.get(eval_id)
    if not eval_record:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài nộp")
    if eval_record.get("is_deleted", False):
        raise HTTPException(status_code=410, detail="Bài nộp này đã bị vô hiệu hóa hoặc chuyển vào thùng rác bởi quản trị viên.")
        
    # Tính toán cửa sổ nộp lại 5 phút
    submitted_at_str = eval_record.get("submitted_at")
    if submitted_at_str:
        try:
            submitted_at = datetime.datetime.fromisoformat(submitted_at_str)
            elapsed = (datetime.datetime.now() - submitted_at).total_seconds()
            remaining = max(0, int(300 - elapsed))
            eval_record["can_resubmit"] = (remaining > 0)
            eval_record["resubmit_seconds_left"] = remaining
        except Exception:
            eval_record["can_resubmit"] = False
            eval_record["resubmit_seconds_left"] = 0
    else:
        eval_record["can_resubmit"] = False
        eval_record["resubmit_seconds_left"] = 0

    eval_record["has_answers"] = bool(eval_record.get("test_completed"))

    # Tự động bổ sung mcq_review & essay_review nếu bài nộp cũ chưa có
    if eval_record.get("test_completed") and "test_results" in eval_record:
        tr = eval_record["test_results"]
        if "mcq_review" not in tr or not tr["mcq_review"]:
            answers_mcq = tr.get("mcq_answers", {})
            mcq_review = []
            for q in QUESTIONS_MCQ:
                user_ans = answers_mcq.get(q["id"])
                is_correct = (user_ans == q["correct_option"])
                user_option_text = next((opt["text"] for opt in q["options"] if opt["id"] == user_ans), None)
                correct_option_text = next((opt["text"] for opt in q["options"] if opt["id"] == q["correct_option"]), None)
                mcq_review.append({
                    "id": q["id"],
                    "question": q["question"],
                    "options": q["options"],
                    "user_answer": user_ans,
                    "user_answer_text": user_option_text,
                    "correct_option": q["correct_option"],
                    "correct_option_text": correct_option_text,
                    "is_correct": is_correct
                })
            tr["mcq_review"] = mcq_review
            
        if "essay_review" not in tr or not tr["essay_review"]:
            answers_essay = tr.get("essay_answers", {})
            essay_grading = tr.get("essay_grading", {})
            essay_review = []
            for eq in QUESTIONS_ESSAY:
                eq_id = eq["id"]
                user_ans = answers_essay.get(eq_id, "")
                grade_info = essay_grading.get(eq_id, {})
                essay_review.append({
                    "id": eq_id,
                    "question": eq["question"],
                    "user_answer": user_ans,
                    "score": grade_info.get("score", 70),
                    "feedback": grade_info.get("feedback", "Đã ghi nhận câu trả lời.")
                })
            tr["essay_review"] = essay_review
            
    return eval_record

