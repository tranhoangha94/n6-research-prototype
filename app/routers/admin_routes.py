from fastapi import APIRouter, HTTPException, Query
from app.database import eval_db
import os

router = APIRouter(prefix="/api/admin", tags=["admin"])

ADMIN_KEY = os.getenv("ADMIN_KEY", "vinuni-labcoach-2026")

@router.get("/submissions")
def get_all_submissions(key: str = Query(...)):
    if key != ADMIN_KEY:
        raise HTTPException(status_code=403, detail="Mã truy cập không hợp lệ")
        
    # Convert dict values to a list and return
    submissions = list(eval_db.values())
    
    # Sort by created_at descending (newest first)
    submissions.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    
    return {"submissions": submissions}

@router.get("/submissions/{eval_id}/log")
def get_submission_log(eval_id: str, key: str = Query(...)):
    if key != ADMIN_KEY:
        raise HTTPException(status_code=403, detail="Mã truy cập không hợp lệ")
        
    eval_record = eval_db.get(eval_id)
    if not eval_record:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài nộp")
        
    log_path = eval_record.get("ai_log_path")
    if not log_path or not os.path.exists(log_path):
        raise HTTPException(status_code=404, detail="Học viên không nộp file AI Log hoặc file bị lỗi")
        
    try:
        with open(log_path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
        return {"content": content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi đọc file: {str(e)}")
