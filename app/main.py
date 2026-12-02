import os
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Header
from fastapi.responses import FileResponse

from app.assignments import ASSIGNMENTS
from app.database import (
    init_db, get_last_code_hash, get_or_update_session,
    log_attempt, get_instructor_dashboard_data, approve_review
)
from app.security import normalize_ast_fingerprint, is_meaningful_edit, sanitize_hint_output
from app.nexus_client import analyze_submission_nexus, transcribe_audio_nexus, synthesize_speech_nexus

app = FastAPI(title="LabMentor — Staged Debugging Assistant")
init_db()

INSTRUCTOR_PASSCODE = os.getenv("INSTRUCTOR_PASSCODE", "CU-AIT-2026")
ALLOWED_IMAGE_TYPES = {"image/png", "image/jpeg", "image/webp"}
MAX_FILE_BYTES = 5 * 1024 * 1024


@app.get("/")
def serve_home():
    return FileResponse("static/index.html")


@app.get("/api/assignments")
def list_assignments():
    return [
        {
            "id": a["id"],
            "title": a["title"],
            "prompt": a["prompt"],
            "starter_code": a["starter_code"],
            "rubric": a["rubric"],
            "public_tests": a["public_tests"]
        }
        for a in ASSIGNMENTS.values()
    ]


@app.post("/api/debug")
async def debug_submission(
    session_id: str = Form(...),
    assignment_id: str = Form(...),
    student_code: str = Form(...),
    error_text: str = Form(""),
    voice_text_fallback: str = Form(""),
    enable_tts: bool = Form(False),
    screenshot: UploadFile | None = File(None),
    audio_question: UploadFile | None = File(None)
):
    if assignment_id not in ASSIGNMENTS:
        raise HTTPException(status_code=404, detail="Unknown assignment")
    if not student_code.strip():
        raise HTTPException(status_code=400, detail="Student code cannot be empty")

    assignment = ASSIGNMENTS[assignment_id]

    image_bytes, image_mime = None, None
    if screenshot and screenshot.filename:
        if screenshot.content_type not in ALLOWED_IMAGE_TYPES:
            raise HTTPException(status_code=400, detail="Unsupported image format. Upload PNG, JPEG, or WEBP.")
        image_bytes = await screenshot.read()
        if len(image_bytes) > MAX_FILE_BYTES:
            raise HTTPException(status_code=400, detail="Image exceeds 5MB limit.")
        image_mime = screenshot.content_type

    voice_transcript = voice_text_fallback.strip()
    if audio_question and audio_question.filename:
        audio_bytes = await audio_question.read()
        if len(audio_bytes) > MAX_FILE_BYTES:
            raise HTTPException(status_code=400, detail="Audio exceeds 5MB limit.")
        try:
            stt_text = await transcribe_audio_nexus(audio_bytes, audio_question.filename)
            voice_transcript = f"{voice_transcript} {stt_text}".strip()
        except Exception:
            voice_transcript = f"{voice_transcript} [Audio unreadable]".strip()

    prev_hash = get_last_code_hash(session_id, assignment_id)
    new_hash = normalize_ast_fingerprint(student_code)
    code_changed = is_meaningful_edit(prev_hash, student_code)
    session_state = get_or_update_session(session_id, assignment_id, new_hash, code_changed)

    try:
        diagnosis, telemetry = await analyze_submission_nexus(
            assignment=assignment,
            student_code=student_code,
            error_text=error_text,
            voice_transcript=voice_transcript,
            image_bytes=image_bytes,
            image_mime=image_mime,
            hint_level=session_state["hint_level"]
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Nexus AI processing error: {str(exc)}")

    safe_hint, was_redacted = sanitize_hint_output(
        diagnosis.hint_text,
        assignment["reference_solution"],
        assignment["hidden_tests"]
    )
    diagnosis.hint_text = safe_hint

    audio_data_url = await synthesize_speech_nexus(safe_hint) if enable_tts else None

    log_id = log_attempt({
        "session_id": session_id,
        "assignment_id": assignment_id,
        "attempt_number": session_state["attempt_number"],
        "hint_level": session_state["hint_level"],
        "misconception_tag": diagnosis.misconception_tag,
        "diagnosis_status": diagnosis.diagnosis_status,
        "confidence_score": diagnosis.confidence_score,
        "requires_instructor_review": diagnosis.requires_instructor_review,
        "code_snippet": student_code,
        "hint_text": safe_hint,
        **telemetry
    })

    return {
        "log_id": log_id,
        "attempt_number": session_state["attempt_number"],
        "unlocked_new_level": session_state["unlocked_new"],
        "voice_transcript": voice_transcript,
        "guardrail_triggered": was_redacted,
        "diagnosis": diagnosis.model_dump(),
        "audio_output_url": audio_data_url,
        "telemetry": telemetry
    }


@app.get("/api/instructor/dashboard")
def instructor_dashboard(x_instructor_token: str = Header(default="")):
    if x_instructor_token != INSTRUCTOR_PASSCODE:
        raise HTTPException(status_code=403, detail="Unauthorized: valid instructor token required.")
    return get_instructor_dashboard_data()


@app.post("/api/instructor/approve/{log_id}")
def instructor_approve(
    log_id: int,
    note: str = Form("Reviewed and approved by instructor."),
    x_instructor_token: str = Header(default="")
):
    if x_instructor_token != INSTRUCTOR_PASSCODE:
        raise HTTPException(status_code=403, detail="Unauthorized")
    approve_review(log_id, note)
    return {"status": "approved", "log_id": log_id} 