# models/review_model.py
from sqlalchemy import Column, Integer, String, Text, DECIMAL, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Review(Base):
    __tablename__ = "review"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    doctor_id = Column(Integer, ForeignKey("doctor.id"), nullable=False, comment="医生ID")

    name = Column(String(100), nullable=True, comment="患者姓名")
    avatar = Column(String(500), nullable=True, comment="患者头像")
    rating = Column(DECIMAL(2,1), nullable=False, comment="评分")
    content = Column(Text, nullable=True, comment="评价内容")
    create_time = Column(String(50), nullable=True, comment="时间")

    # 关键：必须写 doctor，反向关联 Doctor
    doctor = relationship("Doctor", back_populates="reviews")

    def __repr__(self):
        return f"<Review(id={self.id}, doctor_id={self.doctor_id})>"