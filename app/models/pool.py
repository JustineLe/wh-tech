from sqlalchemy import Column, Integer, String
from sqlalchemy.dialects.postgresql import JSONB
from app.db.base import Base

class Pool(Base):
    __tablename__ = "pools"

    poolID = Column(Integer, primary_key=True, index=True)
    poolValues = Column(JSONB, nullable=False)
