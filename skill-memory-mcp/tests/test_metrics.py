import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.app.models import Base, Skill, SkillMetric
from backend.app.metrics import record_skill_result, process_auto_deactivation
from backend.app.config import settings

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

def test_record_skill_result(db_session):
    # Setup test data
    skill = Skill(name="Metrics Test Skill", path="/fake/path", active=True)
    db_session.add(skill)
    db_session.commit()
    db_session.refresh(skill)

    metric = SkillMetric(skill_id=skill.id)
    db_session.add(metric)
    db_session.commit()

    # Record success
    updated_metric = record_skill_result(db_session, skill.id, success=True)
    assert updated_metric.times_used == 1
    assert updated_metric.success_count == 1
    assert updated_metric.success_rate == 1.0

    # Record failure
    updated_metric = record_skill_result(db_session, skill.id, success=False)
    assert updated_metric.times_used == 2
    assert updated_metric.failure_count == 1
    assert updated_metric.success_rate == 0.5

def test_auto_deactivation(db_session):
    skill = Skill(name="Auto Deactivate Test", path="/fake/path2", active=True)
    db_session.add(skill)
    db_session.commit()
    db_session.refresh(skill)

    metric = SkillMetric(skill_id=skill.id)
    db_session.add(metric)
    db_session.commit()

    # Override settings for test
    old_min_uses = settings.MIN_USES_FOR_DEACTIVATION
    settings.MIN_USES_FOR_DEACTIVATION = 2

    try:
        # 1 success, 2 failures -> 3 uses, 33% success rate (below 50%)
        record_skill_result(db_session, skill.id, success=True)
        record_skill_result(db_session, skill.id, success=False)
        record_skill_result(db_session, skill.id, success=False)

        # record_skill_result already deactivates it.
        # Let's reset it to True to test the background job specifically
        skill.active = True
        db_session.commit()

        # Manually trigger process to ensure it works
        deactivated = process_auto_deactivation(db_session)
        assert skill.id in deactivated

        db_session.refresh(skill)
        assert skill.active == False
    finally:
        # Restore settings
        settings.MIN_USES_FOR_DEACTIVATION = old_min_uses
