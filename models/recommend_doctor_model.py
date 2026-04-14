from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from database import Base

class RecommendDoctor(Base):
    __tablename__ = "recommend_doctor"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), comment="医生姓名")
    hospital = Column(String(100), comment="医院")
    title = Column(String(50), comment="职称")
    content = Column(Text, comment="推荐理由")
    status = Column(Integer, default=0, comment="0待审核 1通过 2拒绝")
    create_time = Column(DateTime, default=datetime.now)