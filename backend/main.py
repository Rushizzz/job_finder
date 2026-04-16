from fastapi import FastAPI, BackgroundTasks, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import asyncio
import json
import os
from crawler import run_spider, stop_spider

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_PATH = "db.json"

def load_db():
    if os.path.exists(DB_PATH):
        try:
            with open(DB_PATH, "r", encoding='utf-8') as f:
                return json.load(f)
        except:
            return {"jobs": []}
    return {"jobs": []}

def save_db(data):
    with open(DB_PATH, "w", encoding='utf-8') as f:
        json.dump(data, f, indent=2)

class SearchQuery(BaseModel):
    location: str
    language: str
    experience: str

crawler_task = None
crawler_status = {"running": False, "message": "Idle"}

@app.get("/api/status")
def get_status():
    db = load_db()
    return {"status": crawler_status, "jobs": db["jobs"]}

@app.post("/api/start")
async def start_search(query: SearchQuery):
    global crawler_task
    if crawler_status["running"]:
        return {"status": "already running"}
    
    db = load_db()
    for j in db["jobs"]:
        if j.get("status", "active") == "active":
            j["status"] = "hidden"
    save_db(db)

    crawler_status["running"] = True
    crawler_status["message"] = "Initializing crawler..."
    
    crawler_task = asyncio.create_task(run_spider(query.location, query.language, query.experience, crawler_status, DB_PATH))
    return {"status": "started"}

@app.post("/api/stop")
async def stop_search():
    if crawler_status["running"]:
        crawler_status["message"] = "Stopping..."
        await stop_spider()
        crawler_status["running"] = False
    return {"status": "stopped"}

class ToggleApply(BaseModel):
    link: str
    applied: bool

@app.post("/api/apply")
def toggle_apply(req: ToggleApply):
    db = load_db()
    for j in db["jobs"]:
        if j.get("link") == req.link:
            j["applied"] = req.applied
    save_db(db)
    return {"status": "updated"}

class UpdateStatus(BaseModel):
    link: str
    status: str

@app.post("/api/update_status")
def update_status(req: UpdateStatus):
    db = load_db()
    for j in db["jobs"]:
        if j.get("link") == req.link:
            j["status"] = req.status
    save_db(db)
    return {"status": "updated"}

class ClearTabRequest(BaseModel):
    tab: str

@app.post("/api/clear_tab")
def clear_tab(req: ClearTabRequest):
    db = load_db()
    for j in db["jobs"]:
        current_status = j.get("status", "active")
        if req.tab == "active" and current_status == "active":
            j["status"] = "hidden"
        elif req.tab == "saved" and current_status == "saved":
            j["status"] = "hidden"
    save_db(db)
    return {"status": "cleared"}
