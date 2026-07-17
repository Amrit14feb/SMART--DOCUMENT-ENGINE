"""In-memory job queue that runs the document pipeline in the background.

Design choice: jobs are processed ONE AT A TIME by a single worker thread,
not concurrently. This keeps things simple and correct for a single-user
tool -- it sidesteps having to make the vector DB and every intermediate
data/ file fully concurrency-safe, at the cost of a second upload having to
wait for the first to finish. That's a reasonable trade-off here; if this
ever needs to serve multiple users at once, the fix is to give each job its
own working directory and pass those paths through run_document_pipeline's
stage calls instead of relying on the default paths.

Job state lives in memory only (the JOBS dict). Restarting the server
clears job history -- fine for a local/demo tool, not for production.
"""

import queue
import threading
import traceback
import uuid
from datetime import datetime, timezone

from app.intelligence.document_intelligence_engine import (
    run_document_pipeline,
    PIPELINE_STAGES,
)


JOBS = {}
_lock = threading.Lock()
_queue = queue.Queue()


def new_job_id():
    return uuid.uuid4().hex[:12]


def create_job(job_id, pdf_path, original_filename):
    """Register a new job and enqueue it for processing."""

    with _lock:
        JOBS[job_id] = {
            "id": job_id,
            "filename": original_filename,
            "status": "queued",
            "stage_index": 0,
            "stage_total": len(PIPELINE_STAGES),
            "stage_name": "Queued",
            "error": None,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "files": None,
        }

    _queue.put((job_id, pdf_path))
    return JOBS[job_id]


def get_job(job_id):
    with _lock:
        job = JOBS.get(job_id)
        return dict(job) if job else None


def _worker_loop():
    while True:
        job_id, pdf_path = _queue.get()

        with _lock:
            if job_id not in JOBS:
                _queue.task_done()
                continue
            JOBS[job_id]["status"] = "processing"

        def on_stage(i, total, name, _job_id=job_id):
            with _lock:
                if _job_id in JOBS:
                    JOBS[_job_id]["stage_index"] = i
                    JOBS[_job_id]["stage_name"] = name

        try:
            result = run_document_pipeline(
                pdf_path,
                output_basename=job_id,
                on_stage=on_stage,
            )
            with _lock:
                JOBS[job_id]["status"] = "done"
                JOBS[job_id]["files"] = {
                    "docx": result["docx"],
                    "pdf": result["pdf"],
                    "html": result["interactive_graph"],
                }

        except Exception as e:
            traceback.print_exc()
            with _lock:
                JOBS[job_id]["status"] = "error"
                JOBS[job_id]["error"] = str(e)

        finally:
            _queue.task_done()


_worker_started = False


def start_worker():
    global _worker_started
    if _worker_started:
        return
    thread = threading.Thread(target=_worker_loop, daemon=True)
    thread.start()
    _worker_started = True