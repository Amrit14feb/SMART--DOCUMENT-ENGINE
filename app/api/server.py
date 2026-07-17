"""Web API + frontend for the Document Intelligence Engine.

Run with:
    uvicorn app.api.server:app --reload

Then open http://127.0.0.1:8000 and upload a PDF.
"""

import os
import shutil

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

from app.api import jobs


UPLOAD_DIR = "uploads"
MAX_UPLOAD_BYTES = 50 * 1024 * 1024  # 50 MB

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs("outputs", exist_ok=True)

jobs.start_worker()

app = FastAPI(title="Document Intelligence Engine")

_STATIC_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "static")
if os.path.isdir(_STATIC_DIR):
    app.mount("/static", StaticFiles(directory=_STATIC_DIR), name="static")


@app.get("/", response_class=HTMLResponse)
def index():
    index_path = os.path.join(_STATIC_DIR, "index.html")
    if not os.path.exists(index_path):
        raise HTTPException(404, "Frontend not found (static/index.html missing).")
    with open(index_path, "r", encoding="utf-8") as f:
        return f.read()


@app.post("/api/upload")
async def upload(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Please upload a PDF file.")

    job_id = jobs.new_job_id()
    save_path = os.path.join(UPLOAD_DIR, f"{job_id}.pdf")

    size = 0
    with open(save_path, "wb") as out:
        while chunk := await file.read(1024 * 1024):
            size += len(chunk)
            if size > MAX_UPLOAD_BYTES:
                out.close()
                os.remove(save_path)
                raise HTTPException(413, "File too large (50 MB limit).")
            out.write(chunk)

    if size == 0:
        os.remove(save_path)
        raise HTTPException(400, "Uploaded file is empty.")

    job = jobs.create_job(job_id, save_path, file.filename)
    return {"job_id": job["id"], "status": job["status"]}


@app.get("/api/status/{job_id}")
def status(job_id: str):
    job = jobs.get_job(job_id)
    if not job:
        raise HTTPException(404, "Unknown job_id.")
    return job


@app.get("/api/download/{job_id}/{filetype}")
def download(job_id: str, filetype: str):
    job = jobs.get_job(job_id)
    if not job:
        raise HTTPException(404, "Unknown job_id.")
    if job["status"] != "done":
        raise HTTPException(409, f"Job is not finished yet (status: {job['status']}).")

    filetype_map = {
        "docx": ("docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
        "pdf": ("pdf", "application/pdf"),
        "html": ("html", "text/html"),
    }
    if filetype not in filetype_map:
        raise HTTPException(400, "filetype must be one of: docx, pdf, html")

    key, media_type = filetype_map[filetype]
    path = job["files"][key]

    if not os.path.exists(path):
        raise HTTPException(404, "Output file no longer exists.")

    download_name = f"report.{filetype}"
    return FileResponse(path, media_type=media_type, filename=download_name)