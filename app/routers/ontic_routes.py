import datetime
import json
from typing import Any, Dict, Optional
from fastapi import APIRouter, HTTPException, Request

from app.database import DB_PATH, get_conn, init_db
from app.services.pca12_engine import (
    compute_metrics_from_events,
    compute_pca12_state,
    verify_hmac,
    xor_decrypt,
)

router = APIRouter(prefix="/api/v1/ontic", tags=["ontic"])


@router.post("/log")
async def receive_ontic_log(request: Request):
    """Receive and securely store raw interaction events and compute PCA-12 cognitive state."""
    init_db()
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(400, "Invalid JSON payload")

    user_id = body.get("user_id", "anonymous")
    submission_id = body.get("submission_id")
    encrypted_payload = body.get("payload")
    signature = body.get("signature", "")
    raw_events = body.get("events", [])

    if encrypted_payload:
        if not verify_hmac(encrypted_payload, signature):
            raise HTTPException(403, "Payload signature mismatch")
        decrypted_str = xor_decrypt(encrypted_payload)
        try:
            parsed = json.loads(decrypted_str)
            if isinstance(parsed, list):
                raw_events = parsed
            elif isinstance(parsed, dict) and "events" in parsed:
                raw_events = parsed["events"]
        except Exception:
            pass

    metrics = compute_metrics_from_events(raw_events)
    state_res = compute_pca12_state(metrics)
    state = state_res["state"]
    d4 = state["d4_ontic"]

    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    raw_json_str = json.dumps(raw_events)

    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO ontic_telemetry (
                submission_id, user_id, raw_events_encrypted,
                kps, cad, sv, hl, err, bur,
                archetype, coherence_score, resonance_index, is_sovereign, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                submission_id,
                user_id,
                raw_json_str,
                metrics["kps"],
                metrics["cad"],
                metrics["sv"],
                metrics["hl"],
                metrics["err"],
                metrics["bur"],
                d4["current_archetype"],
                d4["coherence_score"],
                d4["resonance_index"],
                1 if state["is_sovereign"] else 0,
                now_iso,
            ),
        )
        conn.commit()

    return {
        "status": "ok",
        "archetype": d4["current_archetype"],
        "coherence_score": d4["coherence_score"],
        "resonance_index": d4["resonance_index"],
        "is_sovereign": state["is_sovereign"],
    }


@router.post("/submission/{submission_id}")
async def submission_telemetry(submission_id: int, request: Request):
    """Submission-bound telemetry logging endpoint."""
    body = await request.json()
    body["submission_id"] = submission_id
    return await receive_ontic_log(request)


@router.get("/stats/{submission_id}")
def get_submission_ontic_stats(submission_id: int):
    """Retrieve telemetry metrics for experimental analysis."""
    init_db()
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT * FROM ontic_telemetry 
            WHERE submission_id = ? 
            ORDER BY id DESC LIMIT 50
            """,
            (submission_id,),
        ).fetchall()

    results = []
    for r in rows:
        results.append(
            {
                "id": r["id"],
                "user_id": r["user_id"],
                "kps": r["kps"],
                "cad": r["cad"],
                "sv": r["sv"],
                "hl": r["hl"],
                "err": r["err"],
                "bur": r["bur"],
                "archetype": r["archetype"],
                "coherence_score": r["coherence_score"],
                "resonance_index": r["resonance_index"],
                "is_sovereign": bool(r["is_sovereign"]),
                "created_at": r["created_at"],
            }
        )

    return {"submission_id": submission_id, "count": len(results), "records": results}
