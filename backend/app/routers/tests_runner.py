"""UI 테스트 러너. pytest를 서브프로세스로 실행하고 JSON 리포트를 중계한다.

대상은 tests/unit (장치 기능 단위 테스트)만으로 한정한다.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/api/tests", tags=["tests"])

BACKEND_DIR = Path(__file__).resolve().parents[2]
UNIT_DIR = "tests/unit"


@router.get("")
def list_tests():
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", UNIT_DIR, "--collect-only", "-q"],
        cwd=BACKEND_DIR,
        capture_output=True,
        text=True,
    )
    node_ids = [line.strip() for line in proc.stdout.splitlines() if "::" in line]
    return {"tests": node_ids}


class RunRequest(BaseModel):
    node_ids: List[str] = []  # 비어 있으면 tests/unit 전체
    marker: Optional[str] = None


@router.post("/run")
def run_tests(req: RunRequest):
    # node_ids 옵션 주입 차단: tests/unit/ 접두사가 없는 항목 거부
    for nid in req.node_ids:
        if not nid.startswith("tests/unit/"):
            raise HTTPException(
                status_code=400,
                detail=f"tests/unit 내 테스트만 실행 가능: {nid!r}",
            )

    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        report_path = Path(f.name)

    args = [
        sys.executable, "-m", "pytest", "-q",
        "--json-report", f"--json-report-file={report_path}",
    ]
    args += req.node_ids if req.node_ids else [UNIT_DIR]
    if req.marker:
        args += ["-m", req.marker]

    proc = subprocess.run(args, cwd=BACKEND_DIR, capture_output=True, text=True)

    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return {
            "returncode": proc.returncode,
            "summary": {},
            "results": [],
            "stdout": proc.stdout[-4000:],
            "stderr": proc.stderr[-4000:],
        }
    finally:
        report_path.unlink(missing_ok=True)

    results = [
        {
            "node_id": t["nodeid"],
            "outcome": t["outcome"],
            "duration": round(t.get("call", {}).get("duration", 0), 3),
            "message": str(t.get("call", {}).get("longrepr", ""))
            if t["outcome"] != "passed" else "",
        }
        for t in report.get("tests", [])
    ]
    return {
        "returncode": proc.returncode,
        "summary": report.get("summary", {}),
        "results": results,
        "stdout": proc.stdout[-4000:],
    }
