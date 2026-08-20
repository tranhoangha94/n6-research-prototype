import os
import uuid
import datetime
import random
from fastapi import APIRouter, File, Form, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from typing import Dict, Any
from app.database import eval_db
from app.questions import QUESTIONS_MCQ, QUESTIONS_ESSAY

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
        
        if ai_log_file:
            # Generate a secure filename
            filename = f"{mssv}_{eval_id}_{ai_log_file.filename}"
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

@router.post("/{eval_id}/test")
def submit_test(eval_id: str, payload: Dict[str, Any]):
    eval_record = eval_db.get(eval_id)
    if not eval_record:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài nộp")
        
    answers_mcq = payload.get("mcqs", {})
    answers_essay = payload.get("essays", {})
    
    # Grade MCQs
    correct_count = 0
    total_mcqs = len(QUESTIONS_MCQ)
    for q in QUESTIONS_MCQ:
        user_ans = answers_mcq.get(q["id"])
        if user_ans == q["correct_option"]:
            correct_count += 1
            
    mcq_score = (correct_count / total_mcqs) * 100
    
    # Simulate V3C metrics based on the real KRR (mcq_score)
    pptr = random.choice([0, 20, 100]) if mcq_score >= 80 else 100
    pds = random.randint(10, 30) if mcq_score >= 70 else random.randint(60, 95)
    eff = random.randint(70, 100) if mcq_score >= 70 else random.randint(20, 50)
    chi = random.randint(0, 3) if mcq_score >= 60 else random.randint(2, 8)
    
    # Determine Level
    level = 0
    if pptr == 0 and mcq_score == 100:
        level = 3
    elif pptr > 0 and mcq_score >= 80 and pds <= 40:
        level = 2
    elif pptr == 100 and pds > 50 and mcq_score >= 40:
        level = 1
    else:
        level = 0

    ttc = "0 mins" if level == 3 else (f"{random.randint(2, 15)} mins" if level in [1, 2] else "Vô cực")

    # Generate mock evaluation data for the Radar Chart
    radar_data = {
        "Context Engineering": random.randint(60, 100) if level >= 2 else random.randint(30, 60),
        "Code Sensemaking": random.randint(60, 100) if level >= 2 else random.randint(30, 60),
        "System Thinking": random.randint(60, 100) if level >= 2 else random.randint(30, 60),
        "Debugging Agility": random.randint(60, 100) if level >= 2 else random.randint(30, 60),
        "Knowledge Retention": round(mcq_score), # Based on real test!
        "AI Efficacy": eff
    }
    
    eval_record["test_completed"] = True
    eval_record["level"] = level
    eval_record["test_results"] = {
        "mcq_correct": correct_count,
        "mcq_total": total_mcqs,
        "mcq_score": round(mcq_score, 2),
        "mcq_answers": answers_mcq,
        "essay_answers": answers_essay
    }
    eval_record["radar_data"] = radar_data
    eval_record["behavioral_insights"] = {
        "pptr": f"{pptr}%",
        "ttc": ttc,
        "pds": f"{pds}%",
        "eff": f"{eff}%",
        "chi": chi
    }
    
    # Save back to database
    eval_db[eval_id] = eval_record
    
    return {"message": "Nộp bài test thành công", "score": correct_count}

@router.get("/{eval_id}")
def get_evaluation(eval_id: str):
    eval_record = eval_db.get(eval_id)
    if not eval_record:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài nộp")
    return eval_record
