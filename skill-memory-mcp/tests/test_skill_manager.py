import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.app.models import Base, Skill, SkillVersion, SkillMetric
from backend.app.skill_manager import create_skill, update_skill, _slugify
from backend.app.config import settings

# In-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

def test_slugify():
    assert _slugify("Odoo Migration Debugging") == "odoo-migration-debugging"
    assert _slugify("Python / Debugging") == "python---debugging"

def test_create_and_update_skill(db_session):
    # Ensure skills directory exists for testing
    os.makedirs(settings.SKILLS_DIR, exist_ok=True)

    skill = create_skill(
        db=db_session,
        name="Test Skill",
        description="A test description",
        when_to_use="Always",
        requirements="None",
        steps="1. Test",
        examples="Test example",
        pitfalls="None"
    )

    assert skill.id is not None
    assert skill.name == "Test Skill"
    assert skill.active == True

    # Check versions
    versions = db_session.query(SkillVersion).filter(SkillVersion.skill_id == skill.id).all()
    assert len(versions) == 1
    assert versions[0].version == 1

    # Check metrics
    metric = db_session.query(SkillMetric).filter(SkillMetric.skill_id == skill.id).first()
    assert metric is not None
    assert metric.times_used == 0

    # Update skill
    updated_skill = update_skill(
        db=db_session,
        skill_id=skill.id,
        updates={"description": "Updated description"}
    )

    assert updated_skill.description == "Updated description"

    # Check versions again
    versions = db_session.query(SkillVersion).filter(SkillVersion.skill_id == skill.id).order_by(SkillVersion.version).all()
    assert len(versions) == 2
    assert versions[-1].version == 2
