from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile, File, Form, status
from fastapi.responses import JSONResponse

from backend.core.config import Config
from backend.core.logger import get_logger, log_request
from backend.core.utils import (
    generate_uuid,
    load_json_file,
    save_json_file,
    validate_project_structure,
)
from backend.models.base import BaseResponse, ErrorResponse

router = APIRouter(tags=["core"])
log = get_logger("routes_core")


@router.get("/health")
def health_check():
    """Проверка работоспособности сервиса."""
    start_time = datetime.now()

    response = BaseResponse(
        message="KRT Planning System is running",
        timestamp=start_time.isoformat(),
    ).dict()

    duration = (datetime.now() - start_time).total_seconds() * 1000
    log_request(log, "GET", "/health", 200, duration, len(json.dumps(response).encode()))

    return response


@router.post("/files/upload")
async def upload_file(
    file: UploadFile = File(...),
    file_type: str = Form("unknown"),
):
    """Загрузка файла."""
    start_time = datetime.now()

    try:
        if not file.filename:
            raise HTTPException(status_code=400, detail=ErrorResponse(error="Empty filename").dict())

        file_type_normalized = file_type if file_type in {"excel", "ahp", "project"} else "unknown"

        file_id = generate_uuid()
        safe_name = file.filename.replace(" ", "_")
        filename = f"{file_id}_{safe_name}"
        upload_path = Path(Config.UPLOAD_DIR)
        upload_path.mkdir(parents=True, exist_ok=True)
        filepath = upload_path / filename

        with filepath.open("wb") as buffer:
            buffer.write(await file.read())

        file_size = filepath.stat().st_size
        log.info(f"File uploaded: {filename}, type: {file_type_normalized}, size: {file_size} bytes")

        response = {
            "fileId": file_id,
            "filename": filename,
            "type": file_type_normalized,
            "size": file_size,
        }

        duration = (datetime.now() - start_time).total_seconds() * 1000
        log_request(log, "POST", "/files/upload", 200, duration, len(json.dumps(response).encode()))

        return response
    except HTTPException:
        raise
    except Exception as exc:  # pragma: no cover - defensive
        log.error(f"File upload error: {exc}")
        duration = (datetime.now() - start_time).total_seconds() * 1000
        log_request(log, "POST", "/files/upload", 500, duration, 0)
        raise HTTPException(status_code=500, detail=ErrorResponse(error=f"Upload failed: {exc}").dict())


@router.get("/projects")
def get_projects():
    """Получить список сохраненных проектов."""
    start_time = datetime.now()

    try:
        projects = load_json_file(Config.PROJECTS_FILE, [])
        response = {"projects": projects}

        duration = (datetime.now() - start_time).total_seconds() * 1000
        log_request(log, "GET", "/projects", 200, duration, len(json.dumps(response).encode()))

        return response
    except Exception as exc:  # pragma: no cover - defensive
        log.error(f"Error loading projects: {exc}")
        duration = (datetime.now() - start_time).total_seconds() * 1000
        log_request(log, "GET", "/projects", 500, duration, 0)
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse(error=f"Failed to load projects: {exc}").dict(),
        )


@router.post("/projects", status_code=status.HTTP_201_CREATED)
def save_project(data: dict):
    """Сохранить проект."""
    start_time = datetime.now()

    try:
        errors = validate_project_structure(data)
        if errors:
            raise HTTPException(
                status_code=400,
                detail=ErrorResponse(
                    error="Invalid project structure",
                    details={"errors": errors},
                ).dict(),
            )

        projects = load_json_file(Config.PROJECTS_FILE, [])
        project_id = generate_uuid()
        project = {
            "id": project_id,
            "name": data.get("site", {}).get(
                "name", f"Проект {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            ),
            "date": datetime.now().isoformat(),
            "irr": data.get("kpi", {}).get("irrAnnual", 0),
            "npv": data.get("kpi", {}).get("npv", 0),
            "data": data,
        }
        projects.append(project)

        if not save_json_file(Config.PROJECTS_FILE, projects):
            raise HTTPException(
                status_code=500,
                detail=ErrorResponse(error="Failed to save project").dict(),
            )

        log.info(f"Project saved: {project_id} - {project['name']}")

        response = {"projectId": project_id, "message": "Project saved successfully"}
        duration = (datetime.now() - start_time).total_seconds() * 1000
        log_request(log, "POST", "/projects", 201, duration, len(json.dumps(response).encode()))
        return response
    except HTTPException:
        raise
    except Exception as exc:  # pragma: no cover - defensive
        log.error(f"Error saving project: {exc}")
        duration = (datetime.now() - start_time).total_seconds() * 1000
        log_request(log, "POST", "/projects", 500, duration, 0)
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse(error=f"Failed to save project: {exc}").dict(),
        )


@router.get("/projects/{project_id}")
def get_project(project_id: str):
    """Получить конкретный проект."""
    start_time = datetime.now()

    try:
        projects = load_json_file(Config.PROJECTS_FILE, [])
        project = next((p for p in projects if p["id"] == project_id), None)

        if not project:
            raise HTTPException(
                status_code=404,
                detail=ErrorResponse(error="Project not found").dict(),
            )

        duration = (datetime.now() - start_time).total_seconds() * 1000
        log_request(log, "GET", f"/projects/{project_id}", 200, duration, len(json.dumps(project).encode()))

        return project
    except HTTPException:
        raise
    except Exception as exc:  # pragma: no cover - defensive
        log.error(f"Error loading project {project_id}: {exc}")
        duration = (datetime.now() - start_time).total_seconds() * 1000
        log_request(log, "GET", f"/projects/{project_id}", 500, duration, 0)
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse(error=f"Failed to load project: {exc}").dict(),
        )


@router.delete("/projects/{project_id}")
def delete_project(project_id: str):
    """Удалить проект."""
    start_time = datetime.now()

    try:
        projects = load_json_file(Config.PROJECTS_FILE, [])
        original_length = len(projects)
        projects = [p for p in projects if p["id"] != project_id]

        if len(projects) == original_length:
            raise HTTPException(
                status_code=404,
                detail=ErrorResponse(error="Project not found").dict(),
            )

        if not save_json_file(Config.PROJECTS_FILE, projects):
            raise HTTPException(
                status_code=500,
                detail=ErrorResponse(error="Failed to delete project").dict(),
            )

        log.info(f"Project deleted: {project_id}")
        response = {"message": "Project deleted successfully"}

        duration = (datetime.now() - start_time).total_seconds() * 1000
        log_request(log, "DELETE", f"/projects/{project_id}", 200, duration, len(json.dumps(response).encode()))

        return response
    except HTTPException:
        raise
    except Exception as exc:  # pragma: no cover - defensive
        log.error(f"Error deleting project {project_id}: {exc}")
        duration = (datetime.now() - start_time).total_seconds() * 1000
        log_request(log, "DELETE", f"/projects/{project_id}", 500, duration, 0)
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse(error=f"Failed to delete project: {exc}").dict(),
        )
