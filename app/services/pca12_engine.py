"""
PCA-12 Cognitive Engine - Python Implementation
Ported from Astraxion Core (PCA-12) for backend telemetry processing and mathematical axiom experimentation.
"""

import base64
import hashlib
import hmac
import json
import math
from typing import Any, Dict, List, Tuple

# Secret key for XOR-Obfuscation and HMAC payload verification
TELEMETRY_SECRET_KEY = b"Astraxion_Ontic_Key_2026_VibeProof_8b464492"

DEFAULT_W51 = [
    [0.9, 0.4, -0.6, 0.0, 0.2, -0.3, 0.1, 0.0, 0.2, -0.5, 0.3, 0.1],
    [-0.3, 0.5, -0.2, 0.1, 0.4, 0.1, 0.0, 0.3, 0.75, 0.4, 0.2, 0.5],
    [0.4, 0.2, 0.8, 0.6, -0.2, 0.3, 0.4, 0.1, -0.5, -0.5, -0.3, -0.2],
    [0.5, 0.85, -0.4, 0.3, 0.6, -0.2, 0.2, 0.0, 0.1, -0.4, 0.2, 0.0],
    [0.6, 0.6, -0.5, 0.0, 0.9, -0.2, 0.5, 0.2, 0.0, -0.3, 0.1, 0.2],
    [0.3, 0.1, 0.2, 0.5, 0.0, 0.7, 0.3, 0.5, 0.4, 0.1, 0.2, 0.6],
    [-0.2, -0.4, 0.5, 0.2, -0.3, 0.8, 0.1, 0.4, -0.3, 0.5, 0.1, 0.4],
    [0.7, 0.3, -0.4, 0.1, 0.8, -0.3, 0.4, 0.3, 0.5, -0.2, 0.4, 0.2],
    [-0.7, -0.2, 0.6, -0.2, 0.2, 0.4, -0.1, 0.2, 0.3, 0.85, 0.5, 0.3],
    [-0.8, -0.5, 0.7, -0.1, -0.2, 0.5, -0.2, 0.1, -0.6, 0.7, 0.6, -0.1],
    [-0.8, -0.5, 0.7, 0.3, -0.3, 0.6, -0.1, 0.2, -0.6, 0.9, 0.4, 0.3],
    [-0.6, -0.4, 0.9, 0.2, -0.4, 0.5, 0.0, 0.1, -0.9, 0.6, 0.2, -0.2],
]

ARCHETYPES = [
    {
        "name": "The Sovereign",
        "vietnameseName": "Nhà Vua (Sovereign)",
        "centroid": [0.9, 0.8, 0.9, 0.5, 0.8, 0.5, 0.9, 0.8, 0.8, 0.1, 0.9, 0.95],
    },
    {
        "name": "The Scholar",
        "vietnameseName": "Học Giả (Scholar)",
        "centroid": [0.7, 0.9, 0.6, 0.8, 0.7, 0.4, 0.5, 0.6, 0.6, 0.2, 0.8, 0.7],
    },
    {
        "name": "The Warrior",
        "vietnameseName": "Chiến Binh (Warrior)",
        "centroid": [0.6, 0.7, 0.9, 0.4, 0.9, 0.3, 0.5, 0.7, 0.5, 0.3, 0.4, 0.7],
    },
    {
        "name": "The Alchemist",
        "vietnameseName": "Nhà Giả Kim (Alchemist)",
        "centroid": [0.8, 0.8, 0.7, 0.6, 0.4, 0.9, 0.8, 0.9, 0.9, 0.2, 0.8, 0.85],
    },
    {
        "name": "The Wanderer",
        "vietnameseName": "Kẻ Du Mục (Wanderer)",
        "centroid": [0.5, 0.6, 0.4, 0.8, 0.3, 0.8, 0.7, 0.6, 0.9, 0.4, 0.6, 0.5],
    },
    {
        "name": "The Observer",
        "vietnameseName": "Người Quan Sát (Observer)",
        "centroid": [0.7, 0.5, 0.7, 0.9, 0.8, 0.3, 0.6, 0.5, 0.5, 0.1, 0.9, 0.6],
    },
]


def dot_product(v1: List[float], v2: List[float]) -> float:
    if len(v1) != len(v2):
        return 0.0
    return sum(a * b for a, b in zip(v1, v2))


def magnitude(v: List[float]) -> float:
    return math.sqrt(sum(a * a for a in v))


def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    mag1 = magnitude(v1)
    mag2 = magnitude(v2)
    if mag1 == 0.0 or mag2 == 0.0:
        return 0.0
    return dot_product(v1, v2) / (mag1 * mag2)


def clamp(val: float, min_val: float = 0.05, max_val: float = 0.95) -> float:
    return max(min_val, min(val, max_val))


def xor_decrypt(data_b64: str) -> str:
    """Decrypt XOR-Base64 obfuscated payload."""
    try:
        raw_bytes = base64.b64decode(data_b64)
        decrypted = bytearray()
        key_len = len(TELEMETRY_SECRET_KEY)
        for i, b in enumerate(raw_bytes):
            decrypted.append(b ^ TELEMETRY_SECRET_KEY[i % key_len])
        return decrypted.decode("utf-8")
    except Exception:
        return data_b64


def verify_hmac(payload_str: str, signature: str) -> bool:
    """Verify HMAC SHA-256 payload signature."""
    if not signature:
        return True
    computed = hmac.new(TELEMETRY_SECRET_KEY, payload_str.encode("utf-8"), hashlib.sha256).hexdigest()
    return hmac.compare_digest(computed, signature)


def compute_metrics_from_events(events: List[Dict[str, Any]]) -> Dict[str, float]:
    """Extract micro-metrics (KPS, CAD, SV, HL, ERR, BUR) from raw event log batch."""
    if not events:
        return {"kps": 0.5, "cad": 50.0, "sv": 100.0, "hl": 200.0, "err": 0.0, "bur": 10.0}

    latencies = []
    scroll_distances = []
    click_count = 0
    err_count = 0

    for ev in events:
        etype = ev.get("event_type") or ev.get("type")
        data = ev.get("data") or {}

        if etype == "key_down":
            lat = data.get("latency", 0)
            if lat > 0:
                latencies.append(lat)
            code = data.get("key_code", "")
            if code in ["Backspace", "Delete"]:
                err_count += 1
        elif etype == "scroll":
            scroll_distances.append(abs(data.get("y", 0)))
        elif etype == "click":
            click_count += 1

    total_events = len(events)
    time_span_s = max(5.0, total_events * 0.2)

    kps = min(8.0, len(latencies) / time_span_s) if latencies else 0.5

    if len(latencies) > 1:
        mean_lat = sum(latencies) / len(latencies)
        variance = sum((x - mean_lat) ** 2 for x in latencies) / len(latencies)
        cad = min(300.0, max(10.0, math.sqrt(variance)))
    else:
        cad = 50.0

    sv = min(1000.0, (sum(scroll_distances) / time_span_s)) if scroll_distances else 50.0
    hl = min(2000.0, max(50.0, sum(latencies) / len(latencies))) if latencies else 200.0
    err = min(0.5, err_count / max(1, len(latencies))) if latencies else 0.02
    bur = min(60.0, time_span_s)

    return {"kps": kps, "cad": cad, "sv": sv, "hl": hl, "err": err, "bur": bur}


def compute_pca12_state(metrics: Dict[str, float], prev_phases: Dict[str, float] = None) -> Dict[str, Any]:
    """Compute PCA-12 5-Domain vectors, Coherence, Resonance Index, and Archetype."""
    if prev_phases is None:
        prev_phases = {"phiB": 0.0, "phiA": 0.0, "phiC": 0.0}

    kps = metrics.get("kps", 0.5)
    cad = metrics.get("cad", 50.0)
    sv = metrics.get("sv", 100.0)
    hl = metrics.get("hl", 200.0)
    err = metrics.get("err", 0.02)
    bur = metrics.get("bur", 10.0)

    d1_base = [
        clamp(err * 1.5),
        clamp(kps * (sv / 1000.0) * (1.0 - cad / 300.0)),
        clamp((300.0 - cad) / 300.0),
        clamp((hl / 2000.0) * 0.8),
        clamp((kps / 8.0) * 0.7),
        clamp((sv / 1000.0) * 0.4),
        clamp(max(0.0, 1.0 - (err + cad / 300.0))),
        clamp(err * 1.2),
        clamp((1.0 - hl / 2000.0) * (kps / 8.0)),
        clamp((bur / 60.0) * 0.7),
        clamp(max(0.1, (bur / 60.0) * (1.0 - err))),
        clamp((1.0 - err) * (bur / 60.0)),
    ]

    d2_logic = [
        clamp((1.0 - err) * 0.8),
        clamp((1.0 - cad / 300.0) * 0.7),
        clamp(hl / 2000.0),
        clamp((1.0 - err) * (1.0 - cad / 300.0)),
        clamp((bur / 60.0) * 0.8),
        clamp((bur / 60.0) * 0.7),
        clamp(((1.0 - err) + (bur / 60.0)) / 2.0),
        0.5,
        0.6,
        0.5,
        0.4,
        0.5,
    ]

    d3_action = [
        clamp((kps / 8.0) * 0.8),
        clamp((kps / 8.0) * 0.6),
        0.5,
        clamp((sv / 1000.0) * 0.8),
        clamp((1.0 - cad / 300.0) * 0.9),
        0.4,
        clamp((hl / 2000.0) * 0.8),
        0.3,
        0.5,
        clamp((sv / 1000.0) * 0.6),
        clamp((bur / 60.0) * 0.8),
        clamp(bur / 60.0),
    ]

    is_stressed = err > 0.25 or cad > 200.0
    is_high_activity = kps > 4.5 or sv > 600.0
    d5_field = [
        0.8 if is_stressed else 0.1,
        0.6 if is_stressed else 0.2,
        0.7 if (not is_stressed and hl > 1000.0) else 0.2,
        0.5,
        0.8 if is_high_activity else 0.3,
        0.6 if not is_stressed else 0.2,
        0.4,
        0.5,
        0.9 if (is_stressed and is_high_activity) else 0.2,
        0.8 if (is_high_activity and not is_stressed) else 0.3,
        0.4,
        0.9 if is_high_activity else 0.4,
    ]
    d5_field = [clamp(v) for v in d5_field]

    d1_final = []
    for i, base_val in enumerate(d1_base):
        row_effect = dot_product(DEFAULT_W51[i], d5_field)
        warped_val = base_val + math.tanh(row_effect)
        d1_final.append(max(0.0, min(warped_val, 1.0)))

    coherence = cosine_similarity(d2_logic, d3_action)

    delta_b = (kps * 0.15) % (2 * math.pi)
    delta_a = ((sv / 150.0) * 0.1) % (2 * math.pi)
    delta_c = ((200.0 / (cad + 1.0)) * 0.1) % (2 * math.pi)

    phi_b = (prev_phases.get("phiB", 0.0) + delta_b) % (2 * math.pi)
    phi_a = (prev_phases.get("phiA", 0.0) + delta_a) % (2 * math.pi)
    phi_c = (prev_phases.get("phiC", 0.0) + delta_c) % (2 * math.pi)

    ri_raw = (math.cos(phi_b - phi_a) + math.cos(phi_a - phi_c) + math.cos(phi_c - phi_b)) / 3.0
    resonance_index = (ri_raw + 1.0) / 2.0

    raw_presence = 5000.0 / ((cad + 1.0) * (hl + 1.0))
    presence = clamp(raw_presence, 0.1, 0.95)

    d4_axes = [
        presence,
        (d1_final[8] + d2_logic[4]) / 2.0,
        (bur / 60.0) * 0.8 + 0.1,
        (sv / 1000.0) * 0.5 + 0.3,
        d2_logic[3],
        (d3_action[10] + (300.0 - cad) / 300.0) / 2.0,
        resonance_index,
        (d3_action[0] + d1_final[11]) / 2.0,
        d3_action[9],
        err * 1.5,
        d2_logic[2],
        coherence,
    ]
    d4_axes = [max(0.0, min(v, 1.0)) for v in d4_axes]

    best_sim = -2.0
    best_archetype = ARCHETYPES[0]["name"]
    for arch in ARCHETYPES:
        sim = cosine_similarity(d4_axes, arch["centroid"])
        if sim > best_sim:
            best_sim = sim
            best_archetype = arch["name"]

    is_sovereign = coherence > 0.8 and resonance_index > 0.8

    return {
        "state": {
            "metrics": metrics,
            "d1_final": d1_final,
            "d2_logic": d2_logic,
            "d3_action": d3_action,
            "d4_ontic": {
                "axes": d4_axes,
                "current_archetype": best_archetype,
                "coherence_score": round(coherence, 4),
                "resonance_index": round(resonance_index, 4),
            },
            "d5_field": d5_field,
            "is_sovereign": is_sovereign,
        },
        "next_phases": {"phiB": phi_b, "phiA": phi_a, "phiC": phi_c},
    }
