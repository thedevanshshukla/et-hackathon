from __future__ import annotations

from pathlib import Path
from urllib.parse import quote

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse

from app.models import ActionRequest, AnalysisRequest
from app.services.audit import AuditAgent
from app.services.orchestrator import auto_approve_remaining, approve_issue, build_response, reject_issue, run_analysis
from app.services.scenario_loader import list_scenarios, load_scenario_dataset
from app.services.upload_parser import build_dataset_from_uploads
from app.store import state

app = FastAPI(title="AutoCFO")

root_dir = Path(__file__).resolve().parent.parent
static_dir = root_dir / "frontend"
samples_dir = root_dir / "sample_inputs"


@app.get("/")
def index() -> FileResponse:
    return FileResponse(static_dir / "index.html")


@app.get("/assets/{file_path:path}")
def asset_file(file_path: str):
    target = (static_dir / file_path).resolve()
    if not str(target).startswith(str(static_dir.resolve())) or not target.is_file():
        raise HTTPException(status_code=404, detail="Asset not found")
    return FileResponse(target)


@app.get("/samples", response_class=HTMLResponse)
def sample_browser() -> HTMLResponse:
    items: list[str] = []
    for path in sorted(samples_dir.rglob("*")):
        relative = path.relative_to(samples_dir).as_posix()
        if path.is_dir():
            items.append(f"<div class='sample-dir'>{relative}</div>")
        else:
            href = f"/sample-files/{quote(relative)}"
            items.append(
                "<a class='sample-file' href='{}' target='_blank' rel='noreferrer'>".format(href)
                + f"<span>{relative}</span><span>open file</span></a>"
            )

    html = f"""
    <!DOCTYPE html>
    <html lang='en'>
      <head>
        <meta charset='UTF-8' />
        <meta name='viewport' content='width=device-width, initial-scale=1.0' />
        <title>Sample Inputs</title>
        <style>
          body {{ margin: 0; font-family: Segoe UI, Tahoma, Geneva, Verdana, sans-serif; background: linear-gradient(180deg, #f4f7fb 0%, #e9eef5 100%); color: #132033; }}
          .wrap {{ width: min(980px, calc(100% - 32px)); margin: 0 auto; padding: 36px 0 48px; }}
          .panel {{ background: rgba(255,255,255,0.9); border: 1px solid rgba(19,32,51,0.08); border-radius: 24px; box-shadow: 0 20px 60px rgba(28,49,74,0.1); padding: 24px; }}
          h1 {{ margin: 0 0 10px; font-size: 2rem; }}
          p {{ margin: 0 0 20px; color: #5b6b81; line-height: 1.6; }}
          .grid {{ display: grid; gap: 10px; }}
          .sample-dir {{ margin-top: 16px; font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.12em; color: #4f6ddf; font-weight: 700; }}
          .sample-file {{ display: flex; justify-content: space-between; gap: 12px; padding: 14px 16px; border-radius: 16px; background: #f8fbff; border: 1px solid rgba(79,109,223,0.12); color: #132033; text-decoration: none; }}
          .sample-file:hover {{ background: #eef4ff; }}
        </style>
      </head>
      <body>
        <div class='wrap'>
          <div class='panel'>
            <h1>Sample Input Library</h1>
            <p>Open any sample file directly in the browser and upload it back into AutoCFO from the main dashboard.</p>
            <div class='grid'>{''.join(items)}</div>
          </div>
        </div>
      </body>
    </html>
    """
    return HTMLResponse(html)


@app.get("/sample-files/{file_path:path}")
def sample_file(file_path: str):
    target = (samples_dir / file_path).resolve()
    if not str(target).startswith(str(samples_dir.resolve())) or not target.is_file():
        raise HTTPException(status_code=404, detail="Sample file not found")
    return FileResponse(target)


@app.get("/api/scenarios")
def get_scenarios():
    return {"scenarios": list_scenarios()}


@app.post("/api/scenarios/{scenario_id}")
def load_scenario(scenario_id: str):
    dataset, source = load_scenario_dataset(samples_dir, scenario_id, state.default_dataset)
    state.set_dataset(dataset, source)
    AuditAgent.log(
        issue="Scenario",
        decision="loaded",
        action="preset activation",
        result="Scenario dataset activated.",
        details=[f"Scenario ID: {scenario_id}", f"Source: {source}"],
    )
    return build_response()


@app.get("/api/dataset")
def get_dataset():
    state.reset_to_default()
    return build_response()


@app.post("/api/upload")
async def upload_dataset(files: list[UploadFile] = File(...)):
    dataset, source = await build_dataset_from_uploads(files)
    state.set_dataset(dataset, source)
    AuditAgent.log(
        issue="Dataset",
        decision="uploaded",
        action="file intake",
        result="Upload accepted and dataset activated.",
        details=[f"Source: {source}"],
    )
    return build_response()


@app.post("/api/analyze")
def analyze(payload: AnalysisRequest):
    return run_analysis(auto_mode=payload.auto_mode)


@app.post("/api/auto-approve")
def auto_approve():
    return auto_approve_remaining()


@app.post("/api/issues/{issue_id}")
def act_on_issue(issue_id: str, payload: ActionRequest):
    try:
        if payload.action == "approve":
            approve_issue(issue_id)
        else:
            reject_issue(issue_id)
    except StopIteration as exc:
        raise HTTPException(status_code=404, detail="Issue not found") from exc

    return build_response()
