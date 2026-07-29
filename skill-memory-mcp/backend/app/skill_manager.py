import os
import shutil
from pathlib import Path
from sqlalchemy.orm import Session
from .models import Skill, SkillVersion, SkillMetric
from .config import settings
from .embeddings import add_skill_to_index

def _slugify(text: str) -> str:
    return text.lower().replace(" ", "-").replace("/", "-")

def create_skill_markdown(name: str, description: str, when_to_use: str, requirements: str, steps: str, examples: str, pitfalls: str) -> str:
    return f"""# {name}

## Description
{description}

## When to use
{when_to_use}

## Requirements
{requirements}

## Procedure
{steps}

## Examples
{examples}

## Common mistakes / Pitfalls
{pitfalls}
"""

def create_skill_file(skill_name: str, content: str) -> tuple[str, str]:
    slug = _slugify(skill_name)
    skill_dir = Path(settings.SKILLS_DIR) / slug
    skill_dir.mkdir(parents=True, exist_ok=True)

    file_path = skill_dir / "SKILL.md"
    with open(file_path, "w") as f:
        f.write(content)

    # Initial version
    versions_dir = skill_dir / "versions"
    versions_dir.mkdir(parents=True, exist_ok=True)
    with open(versions_dir / "v1.md", "w") as f:
        f.write(content)

    return str(file_path), slug

def update_skill_file(skill_path: str, new_content: str, version_number: int):
    file_path = Path(skill_path)
    if not file_path.exists():
        raise FileNotFoundError(f"Skill file not found at {skill_path}")

    skill_dir = file_path.parent

    # Save new content
    with open(file_path, "w") as f:
        f.write(new_content)

    # Save version
    versions_dir = skill_dir / "versions"
    versions_dir.mkdir(parents=True, exist_ok=True)
    with open(versions_dir / f"v{version_number}.md", "w") as f:
        f.write(new_content)

def create_skill(db: Session, name: str, description: str, when_to_use: str, requirements: str, steps: str, examples: str, pitfalls: str):
    content = create_skill_markdown(name, description, when_to_use, requirements, steps, examples, pitfalls)

    # Create file
    file_path, slug = create_skill_file(name, content)

    # Create DB entry
    db_skill = Skill(name=name, path=file_path, description=description, active=True)
    db.add(db_skill)
    db.commit()
    db.refresh(db_skill)

    # Create DB version entry
    db_version = SkillVersion(skill_id=db_skill.id, version=1, content=content)
    db.add(db_version)

    # Create DB metric entry
    db_metric = SkillMetric(skill_id=db_skill.id)
    db.add(db_metric)

    db.commit()

    # Add to embeddings
    metadata = {
        "name": name,
        "active": True
    }
    add_skill_to_index(str(db_skill.id), content, metadata)

    return db_skill

def update_skill(db: Session, skill_id: int, updates: dict):
    db_skill = db.query(Skill).filter(Skill.id == skill_id).first()
    if not db_skill:
        return None

    # Get current latest version number
    latest_version = db.query(SkillVersion).filter(SkillVersion.skill_id == skill_id).order_by(SkillVersion.version.desc()).first()
    next_version_num = (latest_version.version + 1) if latest_version else 1

    # We rebuild content from updates
    content = create_skill_markdown(
        name=updates.get("name", db_skill.name),
        description=updates.get("description", db_skill.description),
        when_to_use=updates.get("when_to_use", ""),
        requirements=updates.get("requirements", ""),
        steps=updates.get("steps", ""),
        examples=updates.get("examples", ""),
        pitfalls=updates.get("pitfalls", "")
    )

    # Update files
    update_skill_file(db_skill.path, content, next_version_num)

    # Update DB skill
    if "name" in updates:
        db_skill.name = updates["name"]
    if "description" in updates:
        db_skill.description = updates["description"]

    # Create new version entry
    db_version = SkillVersion(skill_id=db_skill.id, version=next_version_num, content=content)
    db.add(db_version)

    db.commit()
    db.refresh(db_skill)

    # Update embeddings
    metadata = {
        "name": db_skill.name,
        "active": db_skill.active
    }
    add_skill_to_index(str(db_skill.id), content, metadata)

    return db_skill
