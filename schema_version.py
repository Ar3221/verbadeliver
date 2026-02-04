# schema_version.py
from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from database import Base, SessionLocal

class SchemaVersion(Base):
    __tablename__ = "schema_versions"
    
    id = Column(Integer, primary_key=True)
    version = Column(String(20), nullable=False)
    description = Column(String(200))
    applied_at = Column(DateTime, default=datetime.utcnow)

def get_current_schema_version():
    """Get the current schema version"""
    db = SessionLocal()
    try:
        latest = db.query(SchemaVersion).order_by(SchemaVersion.id.desc()).first()
        return latest.version if latest else "0.0"
    finally:
        db.close()

def set_schema_version(version, description):
    """Set new schema version"""
    db = SessionLocal()
    try:
        new_version = SchemaVersion(
            version=version,
            description=description
        )
        db.add(new_version)
        db.commit()
        print(f"✅ Schema updated to version {version}")
    finally:
        db.close()
