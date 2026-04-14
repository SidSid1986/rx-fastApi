from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from database import Base

class Knowledge(Base):
    __tablename__ = "knowledge"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    description = Column(String(500), nullable=True)
    content = Column(Text, nullable=True)
    image = Column(String(500), nullable=True)
    # 我现在正式把这两个字段加进去
    author = Column(String(50), default="健康顾问")
    view_count = Column(Integer, default=0)
    create_time = Column(DateTime, default=datetime.now)

    def __repr__(self):
        return f"<Knowledge {self.id} {self.title}>"