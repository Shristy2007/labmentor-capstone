# LabMentor — Multimodal Python Lab Debugging Assistant

**LabMentor** is an AI-powered programming lab debugging tutor designed for introductory Python courses. Instead of leaking complete working solutions, it diagnoses student misconceptions from code, tracebacks, error screenshots, and spoken questions, delivering **three-level staged hints** (`L1` conceptual nudge, `L2` faulty logic pinpoint, `L3` single-line syntax cue) while protecting hidden assignment test cases and reference solutions.

---

## Team Details
* **Institution:** Chandigarh University — B.Tech CSE (IoT & AI), Section `BIT1(A)`
* **Team Members:**
  * **Shristy Paul** (`25BIT10007`)
  * **Tanish Sharma** (`25BIT10003`)
  * **Dhruv Garg** (`25BIT10009`)
  * **Manyata Pati** (`25BIT10029`)

---

## Architecture & Key Features
* **Backend & Storage:** `FastAPI` + `SQLite` (`labmentor.db`) + `Pydantic` structured schema validation + async `HTTPX` client.
* **Multimodal Pipeline (Nexus AI Platform):**
  * **Fast Text Diagnosis:** `gemma-4-e2b` (default ultra-low-cost model)
  * **Vision / Comparison Diagnosis:** `gemini-3.1-flash-lite` (code + screenshot analysis)
  * **Speech-to-Text (STT):** `whisper-1`
  * **Text-to-Speech (TTS):** `polly-standard`
* **3-Level Staged Pedagogy:** Enforces progressive hint escalation (`L1` -> `L2` -> `L3`) mapped to 14 Python misconception tags (`BOUNDARY_OFF_BY_ONE`, `EARLY_RETURN`, `PRINT_VS_RETURN`, `MUTATING_WHILE_ITERATING`, etc.).
* **Security & Red-Team Guardrails (`app/security.py`):**
  * Input sanitization against prompt-injection and jailbreak attempts.
  * Output redaction preventing leakage of system prompts, hidden test cases, or full reference solutions.
  * Passcode-protected Instructor Console (`CU-AIT-2026`) for managing lab assignments.
* **Token & Cost Optimization (`app/nexus_client.py`):**
  * **0-Token Local Pre-Checks:** Handles `off_topic` and `missing_evidence` requests locally without invoking external LLM endpoints.
  * **Compact System Prompt & Output Cap:** Trimmed system instructions (~75 tokens) with `temperature=0.0` and `max_tokens=140`.

---

## Local Setup & Running the App

1. **Clone the repository and install dependencies:**
   ```bash
   git clone [https://github.com/Shristy2007/labmentor-capstone.git](https://github.com/Shristy2007/labmentor-capstone.git)
   cd labmentor-capstone
   pip install -r requirements.txt # labmentor-capstone