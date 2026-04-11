from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, DECIMAL
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class Doctor(Base):
    __tablename__ = "doctor"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment="医生姓名")
    title = Column(String(200), nullable=True, comment="职称")
    hospital = Column(String(200), nullable=True, comment="所在医院")
    avatar = Column(String(500), nullable=True, comment="头像URL")
    department = Column(String(50), nullable=True, comment="科室编码")
    online = Column(Boolean, default=False, comment="是否在线")
    tags = Column(String(500), nullable=True, comment="擅长标签，逗号分隔")

    experience = Column(Integer, default=0, comment="从业年限")
    patients = Column(Integer, default=0, comment="服务患者数")
    rating = Column(DECIMAL(2, 1), default=4.5, comment="评分")
    response_time = Column(Integer, default=15, comment="平均回复时间")
    consult_price = Column(Integer, default=198, comment="咨询价格")

    desc = Column(Text, nullable=True, comment="简介")
    introduction = Column(Text, nullable=True, comment="详细介绍")
    background = Column(Text, nullable=True, comment="专业背景JSON")

    create_time = Column(DateTime, default=datetime.now, comment="创建时间")

    reviews = relationship("Review", back_populates="doctor", lazy="select")

    def __repr__(self):
        return f"<Doctor(id={self.id}, name={self.name})>"