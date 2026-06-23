#!/usr/bin/env python3
import base64
import glob
import os
from datetime import datetime
from pathlib import Path

import requests

ORGANIZATION = "navisafit"
PROJECT = "GoApp"
PLAN_ID = 2867
SUITE_ID = 15335
TEST_CASE_ID = 15336

BASE_TEST = f"https://dev.azure.com/{ORGANIZATION}/{PROJECT}/_apis/test"
BASE_TESTPLAN = f"https://dev.azure.com/{ORGANIZATION}/{PROJECT}/_apis/testplan"

ROOT = Path(__file__).resolve().parent
ENV_PRIMARY = ROOT / "env"
ENV_FALLBACK = ROOT.parent / "forgotpassword" / "env"


def load_pat() -> str:
    candidates = []
    if ENV_PRIMARY.exists():
        candidates.extend(ENV_PRIMARY.read_text(encoding="utf-8").splitlines())
    if ENV_FALLBACK.exists():
        candidates.extend(ENV_FALLBACK.read_text(encoding="utf-8").splitlines())

    for line in candidates:
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("ADO_PAT="):
            return s.split("=", 1)[1].strip()
        if s.startswith("ADO_PAT:"):
            return s.split(":", 1)[1].strip()

    raise RuntimeError("ADO_PAT no encontrado en env")


def ado_headers(pat: str) -> dict:
    token = base64.b64encode(f":{pat}".encode("utf-8")).decode("ascii")
    return {
        "Authorization": f"Basic {token}",
        "Content-Type": "application/json",
    }


def list_evidence_files() -> list[Path]:
    files: list[Path] = []
    files.extend(Path(ROOT / "evidence-validacion").glob("*.png"))
    files.extend(Path(ROOT / "test-results").rglob("*.webm"))
    return sorted(files)


def find_test_point_id(headers: dict) -> int:
    resp = requests.get(
        f"{BASE_TESTPLAN}/Plans/{PLAN_ID}/Suites/{SUITE_ID}/TestPoint?api-version=7.0-preview.2",
        headers=headers,
        timeout=60,
    )
    resp.raise_for_status()
    data = resp.json()
    for point in data.get("value", []):
        ref = point.get("testCaseReference", {})
        if str(ref.get("id")) == str(TEST_CASE_ID):
            return int(point["id"])
    raise RuntimeError(f"No se encontro Test Point para TC {TEST_CASE_ID} en suite {SUITE_ID}")


def mark_passed_and_get_result(headers: dict, test_point_id: int) -> tuple[int, int]:
    patch_resp = requests.patch(
        f"{BASE_TESTPLAN}/Plans/{PLAN_ID}/Suites/{SUITE_ID}/TestPoint?api-version=7.0-preview.2",
        headers=headers,
        json=[{"id": test_point_id, "results": {"outcome": "passed", "state": "completed"}}],
        timeout=60,
    )
    patch_resp.raise_for_status()

    get_resp = requests.get(
        f"{BASE_TESTPLAN}/Plans/{PLAN_ID}/Suites/{SUITE_ID}/TestPoint?api-version=7.0-preview.2",
        headers=headers,
        timeout=60,
    )
    get_resp.raise_for_status()

    for point in get_resp.json().get("value", []):
        if int(point.get("id", 0)) == test_point_id:
            results = point.get("results", {})
            run_id = int(results.get("lastTestRunId"))
            result_id = int(results.get("lastResultId"))
            return run_id, result_id

    raise RuntimeError("No fue posible obtener run/result del test point")


def update_result_comment(headers: dict, run_id: int, result_id: int, files: list[Path], test_point_id: int) -> None:
    files_text = "\n".join(f"- {f.name}" for f in files)
    comment = (
        "Validacion bug 33195 - CancelacionAutomaticaViajes\n"
        "Ejecucion desde Swagger UI con evidencia adjunta (imagenes y video).\n"
        f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"Test Point: {test_point_id}\n\n"
        "Adjuntos:\n"
        f"{files_text}"
    )

    patch = requests.patch(
        f"{BASE_TEST}/runs/{run_id}/results?api-version=7.1",
        headers=headers,
        json=[
            {
                "id": result_id,
                "outcome": "Passed",
                "comment": comment,
            }
        ],
        timeout=60,
    )
    patch.raise_for_status()


def upload_attachments(headers: dict, run_id: int, result_id: int, files: list[Path]) -> tuple[int, int]:
    url = f"{BASE_TEST}/runs/{run_id}/results/{result_id}/attachments?api-version=7.1-preview.1"
    ok = 0
    for file_path in files:
        stream = base64.b64encode(file_path.read_bytes()).decode("ascii")
        resp = requests.post(
            url,
            headers=headers,
            json={
                "stream": stream,
                "fileName": file_path.name,
                "attachmentType": "GeneralAttachment",
            },
            timeout=120,
        )
        if resp.status_code in (200, 201):
            ok += 1
            print(f"OK   {file_path.name}")
        else:
            print(f"FAIL {file_path.name} -> HTTP {resp.status_code}")
    return ok, len(files)


def main() -> None:
    pat = load_pat()
    headers = ado_headers(pat)
    files = list_evidence_files()
    if not files:
        raise RuntimeError("No hay evidencias para subir")

    print(f"Evidencias encontradas: {len(files)}")
    test_point_id = find_test_point_id(headers)
    print(f"Test Point encontrado: {test_point_id}")

    run_id, result_id = mark_passed_and_get_result(headers, test_point_id)
    print(f"Run: {run_id} | Result: {result_id}")

    update_result_comment(headers, run_id, result_id, files, test_point_id)
    ok, total = upload_attachments(headers, run_id, result_id, files)

    print("-" * 60)
    print(f"Adjuntos subidos: {ok}/{total}")
    print(f"Plan URL: https://dev.azure.com/{ORGANIZATION}/{PROJECT}/_testPlans/define?planId={PLAN_ID}&suiteId={SUITE_ID}")
    print(f"Run URL:  https://dev.azure.com/{ORGANIZATION}/{PROJECT}/_TestManagement/runs?runId={run_id}&_a=runCharts")


if __name__ == "__main__":
    main()
