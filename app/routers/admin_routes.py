import os
import datetime
from typing import Optional
from fastapi import APIRouter, HTTPException, Query, Header
from app.database import eval_db

router = APIRouter(prefix="/api/admin", tags=["admin"])

ADMIN_KEY = os.getenv("ADMIN_KEY", "vinuni-labcoach-2026")

def check_admin_auth(key: Optional[str] = None, x_admin_key: Optional[str] = None):
    # Hỗ trợ cả Query param và Header X-Admin-Key
    token = x_admin_key or key
    if not token or token.strip() != ADMIN_KEY:
        raise HTTPException(status_code=403, detail="Mã truy cập không hợp lệ")

@router.get("/submissions")
def get_all_submissions(key: Optional[str] = Query(None), x_admin_key: Optional[str] = Header(None, alias="X-Admin-Key")):
    check_admin_auth(key, x_admin_key)
        
    # Convert dict values to a list and return
    raw_submissions = list(eval_db.values())
    submissions = []
    for sub in raw_submissions:
        # Đảm bảo trường is_deleted luôn có giá trị boolean để tương thích ngược
        if "is_deleted" not in sub:
            sub["is_deleted"] = False
        submissions.append(sub)
    
    # Sort by created_at descending (newest first)
    submissions.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    
    return {"submissions": submissions}

@router.get("/submissions/{eval_id}/log")
def get_submission_log(eval_id: str, key: Optional[str] = Query(None), x_admin_key: Optional[str] = Header(None, alias="X-Admin-Key")):
    check_admin_auth(key, x_admin_key)
        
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

@router.post("/submissions/{eval_id}/soft-delete")
@router.delete("/submissions/{eval_id}")
def soft_delete_submission(eval_id: str, key: Optional[str] = Query(None), x_admin_key: Optional[str] = Header(None, alias="X-Admin-Key")):
    check_admin_auth(key, x_admin_key)
    
    eval_record = eval_db.get(eval_id)
    if not eval_record:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài nộp")
        
    eval_record["is_deleted"] = True
    eval_record["deleted_at"] = datetime.datetime.now().isoformat()
    eval_db[eval_id] = eval_record
    
    return {
        "status": "success",
        "message": f"Đã chuyển bài nộp của {eval_record.get('name', 'sinh viên')} vào thùng rác",
        "id": eval_id,
        "is_deleted": True
    }

@router.post("/submissions/{eval_id}/restore")
def restore_submission(eval_id: str, key: Optional[str] = Query(None), x_admin_key: Optional[str] = Header(None, alias="X-Admin-Key")):
    check_admin_auth(key, x_admin_key)
    
    eval_record = eval_db.get(eval_id)
    if not eval_record:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài nộp")
        
    eval_record["is_deleted"] = False
    eval_record["restored_at"] = datetime.datetime.now().isoformat()
    eval_db[eval_id] = eval_record
    
    return {
        "status": "success",
        "message": f"Đã khôi phục bài nộp của {eval_record.get('name', 'sinh viên')} thành công",
        "id": eval_id,
        "is_deleted": False
    }

