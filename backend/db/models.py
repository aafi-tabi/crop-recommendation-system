from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Unicode
from sqlalchemy import text as sql_text
from db.database import Base


class User(Base):
    __tablename__ = "tbl_Users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)


class SoilData(Base):
    __tablename__ = "tbl_SoilData"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("tbl_Users.id"), nullable=False)
    n = Column(Float, nullable=False)
    p = Column(Float, nullable=False)
    k = Column(Float, nullable=False)
    ph = Column(Float, nullable=False)
    temperature = Column(Float, nullable=False)
    humidity = Column(Float, nullable=False)
    rainfall = Column(Float, nullable=False)


class Recommendation(Base):
    __tablename__ = "tbl_Recommendations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    soil_id = Column(Integer, ForeignKey("tbl_SoilData.id"), nullable=False, unique=True)
    created_at = Column(DateTime, nullable=False, server_default=sql_text("SYSUTCDATETIME()"))


class Crop(Base):
    __tablename__ = "tbl_Crops"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Unicode, nullable=False, server_default=sql_text("N''"))


class RecommendationCrop(Base):
    __tablename__ = "tbl_RecommendationCrops"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recommendation_id = Column(Integer, ForeignKey("tbl_Recommendations.id"), nullable=False)
    crop_id = Column(Integer, ForeignKey("tbl_Crops.id"), nullable=False)
    score = Column(Float, nullable=False)


class Advice(Base):
    __tablename__ = "tbl_Advice"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recommendation_id = Column(Integer, ForeignKey("tbl_Recommendations.id"), nullable=False)
    expert_id = Column(Integer, ForeignKey("tbl_Users.id"), nullable=False)
    text = Column(Unicode(2000), nullable=False)
    created_at = Column(DateTime, nullable=False, server_default=sql_text("SYSUTCDATETIME()"))