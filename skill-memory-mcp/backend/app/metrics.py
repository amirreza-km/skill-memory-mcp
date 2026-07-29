from sqlalchemy.orm import Session
from .models import Skill, SkillMetric
from .config import settings
from .embeddings import deactivate_skill_in_index

def record_skill_result(db: Session, skill_id: int, success: bool, feedback: str = ""):
    metric = db.query(SkillMetric).filter(SkillMetric.skill_id == skill_id).first()
    if not metric:
        return None

    metric.times_used += 1
    if success:
        metric.success_count += 1
    else:
        metric.failure_count += 1

    metric.success_rate = metric.success_count / metric.times_used

    db.commit()
    db.refresh(metric)

    # Auto-deactivation logic
    if metric.times_used >= settings.MIN_USES_FOR_DEACTIVATION and metric.success_rate < settings.MIN_SUCCESS_RATE_THRESHOLD:
        skill = db.query(Skill).filter(Skill.id == skill_id).first()
        if skill and skill.active:
            skill.active = False
            db.commit()
            deactivate_skill_in_index(str(skill_id))

    return metric

def process_auto_deactivation(db: Session):
    """Background job or explicit call to deactivate skills."""
    skills = db.query(Skill).filter(Skill.active == True).all()
    deactivated = []

    for skill in skills:
        metric = db.query(SkillMetric).filter(SkillMetric.skill_id == skill.id).first()
        if metric and metric.times_used >= settings.MIN_USES_FOR_DEACTIVATION and metric.success_rate < settings.MIN_SUCCESS_RATE_THRESHOLD:
            skill.active = False
            db.commit()
            deactivate_skill_in_index(str(skill.id))
            deactivated.append(skill.id)

    return deactivated
