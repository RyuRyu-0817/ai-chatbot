from .base import SessionLocal

"""
リクエストさばくときにリクエストごとのdb空間を提供
"""

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
