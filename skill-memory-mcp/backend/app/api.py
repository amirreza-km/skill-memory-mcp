from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from .database import engine, Base, get_db
from .models import Skill, SkillMetric, SkillVersion
from .metrics import process_auto_deactivation

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Skill Memory MCP API")

# Setup CORS for the React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/dashboard")
def get_dashboard_stats(db: Session = Depends(get_db)):
    skills = db.query(Skill).all()
    total_skills = len(skills)
    active_skills = sum(1 for s in skills if s.active)
    inactive_skills = total_skills - active_skills

    metrics = db.query(SkillMetric).all()
    avg_success_rate = sum(m.success_rate for m in metrics) / len(metrics) if metrics else 0.0

    # Most used skills
    most_used = db.query(Skill, SkillMetric).join(SkillMetric).order_by(SkillMetric.times_used.desc()).limit(5).all()
    most_used_data = [{"id": s.id, "name": s.name, "uses": m.times_used, "success_rate": m.success_rate} for s, m in most_used]

    return {
        "total_skills": total_skills,
        "active_skills": active_skills,
        "inactive_skills": inactive_skills,
        "avg_success_rate": avg_success_rate,
        "most_used": most_used_data
    }

@app.get("/api/skills")
def list_skills(db: Session = Depends(get_db)):
    results = db.query(Skill, SkillMetric).join(SkillMetric).all()
    return [
        {
            "id": skill.id,
            "name": skill.name,
            "description": skill.description,
            "active": skill.active,
            "updated_at": skill.updated_at,
            "uses": metric.times_used,
            "success_rate": metric.success_rate
        }
        for skill, metric in results
    ]

@app.get("/api/skills/{skill_id}")
def get_skill(skill_id: int, db: Session = Depends(get_db)):
    skill = db.query(Skill).filter(Skill.id == skill_id).first()
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")

    metric = db.query(SkillMetric).filter(SkillMetric.skill_id == skill_id).first()
    versions = db.query(SkillVersion).filter(SkillVersion.skill_id == skill_id).order_by(SkillVersion.version.desc()).all()

    latest_content = versions[0].content if versions else ""

    return {
        "id": skill.id,
        "name": skill.name,
        "description": skill.description,
        "active": skill.active,
        "created_at": skill.created_at,
        "updated_at": skill.updated_at,
        "content": latest_content,
        "uses": metric.times_used if metric else 0,
        "success_rate": metric.success_rate if metric else 0.0,
        "versions": [{"version": v.version, "created_at": v.created_at} for v in versions]
    }

@app.post("/api/skills/{skill_id}/toggle")
def toggle_skill_status(skill_id: int, db: Session = Depends(get_db)):
    skill = db.query(Skill).filter(Skill.id == skill_id).first()
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")

    skill.active = not skill.active
    db.commit()

    # Update embeddings metadata
    from .embeddings import activate_skill_in_index, deactivate_skill_in_index
    if skill.active:
        activate_skill_in_index(str(skill.id))
    else:
        deactivate_skill_in_index(str(skill.id))

    return {"id": skill.id, "active": skill.active}

@app.post("/api/jobs/auto-deactivate")
def run_auto_deactivation(db: Session = Depends(get_db)):
    deactivated_ids = process_auto_deactivation(db)
    return {"status": "success", "deactivated_count": len(deactivated_ids), "deactivated_ids": deactivated_ids}
