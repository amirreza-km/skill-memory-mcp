import json
import asyncio
from typing import List, Dict, Any, Optional
from fastmcp import FastMCP
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from .database import SessionLocal, engine, Base
from .models import Skill, SkillMetric, SkillVersion
from .skill_manager import create_skill as sm_create_skill, update_skill as sm_update_skill
from .embeddings import search_similar_skills
from .metrics import record_skill_result as sm_record_skill_result
from .reflection import reflection_engine

# Ensure DB is created
Base.metadata.create_all(bind=engine)

# Initialize FastMCP Server
mcp = FastMCP("skill-memory-mcp")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Search Skills ---

@mcp.tool()
async def search_skills(task_description: str) -> str:
    """Find relevant skills before solving a task."""
    def _search_skills_sync():
        matches = search_similar_skills(task_description, n_results=5)

        if not matches:
            return json.dumps([])

        db = next(get_db())
        results = []

        for match in matches:
            skill_id = int(match["skill_id"])
            skill = db.query(Skill).filter(Skill.id == skill_id, Skill.active == True).first()
            if not skill:
                continue

            metric = db.query(SkillMetric).filter(SkillMetric.skill_id == skill_id).first()
            version = db.query(SkillVersion).filter(SkillVersion.skill_id == skill_id).order_by(SkillVersion.version.desc()).first()

            results.append({
                "id": skill.id,
                "name": skill.name,
                "confidence": match["confidence"],
                "success_rate": metric.success_rate if metric else 0.0,
                "uses": metric.times_used if metric else 0,
                "instructions": version.content if version else ""
            })

        # Rank by a composite score: confidence + success_rate + small boost for usage
        results.sort(key=lambda x: (x["confidence"] * 0.5) + (x["success_rate"] * 0.4) + (min(x["uses"], 100) / 100 * 0.1), reverse=True)

        return json.dumps(results, indent=2)

    return await asyncio.to_thread(_search_skills_sync)

# --- Create Skill ---

@mcp.tool()
async def create_skill(
    name: str,
    description: str,
    when_to_use: str,
    requirements: str,
    steps: str,
    examples: str,
    pitfalls: str
) -> str:
    """Create a new reusable skill."""
    def _create_skill_sync():
        db = next(get_db())
        try:
            skill = sm_create_skill(
                db=db,
                name=name,
                description=description,
                when_to_use=when_to_use,
                requirements=requirements,
                steps=steps,
                examples=examples,
                pitfalls=pitfalls
            )
            return json.dumps({
                "status": "success",
                "message": f"Skill '{skill.name}' created successfully.",
                "skill_id": skill.id
            })
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)})

    return await asyncio.to_thread(_create_skill_sync)

# --- Update Skill ---

@mcp.tool()
async def update_skill(
    skill_id: int,
    name: Optional[str] = None,
    description: Optional[str] = None,
    when_to_use: Optional[str] = None,
    requirements: Optional[str] = None,
    steps: Optional[str] = None,
    examples: Optional[str] = None,
    pitfalls: Optional[str] = None
) -> str:
    """Improve existing skills without overwriting history."""
    updates = {}
    if name: updates["name"] = name
    if description: updates["description"] = description
    if when_to_use: updates["when_to_use"] = when_to_use
    if requirements: updates["requirements"] = requirements
    if steps: updates["steps"] = steps
    if examples: updates["examples"] = examples
    if pitfalls: updates["pitfalls"] = pitfalls

    def _update_skill_sync():
        db = next(get_db())
        try:
            skill = sm_update_skill(db, skill_id, updates)
            if skill:
                return json.dumps({
                    "status": "success",
                    "message": f"Skill '{skill.name}' updated successfully."
                })
            else:
                return json.dumps({"status": "error", "message": "Skill not found."})
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)})

    return await asyncio.to_thread(_update_skill_sync)

# --- Reflect Session ---

@mcp.tool()
async def reflect_session(
    problem: str,
    solution: str,
    files_changed: str,
    commands_used: str,
    user_feedback: str
) -> str:
    """Analyze completed work and decide to create/update skills or ignore."""
    def _reflect_session_sync():
        result = reflection_engine.reflect(
            problem=problem,
            solution=solution,
            files_changed=files_changed,
            commands_used=commands_used,
            user_feedback=user_feedback
        )
        return json.dumps(result, indent=2)

    return await asyncio.to_thread(_reflect_session_sync)

# --- Record Skill Result ---

@mcp.tool()
async def record_skill_result(
    skill_id: int,
    success: bool,
    feedback: str = ""
) -> str:
    """Track skill usage and calculate success rate."""
    def _record_skill_result_sync():
        db = next(get_db())
        try:
            metric = sm_record_skill_result(db, skill_id, success, feedback)
            if metric:
                return json.dumps({
                    "status": "success",
                    "message": f"Skill usage recorded. New success rate: {metric.success_rate:.2f}",
                    "times_used": metric.times_used
                })
            else:
                return json.dumps({"status": "error", "message": "Skill not found."})
        except Exception as e:
            return json.dumps({"status": "error", "message": str(e)})

    return await asyncio.to_thread(_record_skill_result_sync)

if __name__ == "__main__":
    mcp.run(transport='sse', port=8000)
