from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from database import Base

class Knowledge(Base):
    __tablename__ = "knowledge"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    description = Column(String(500), nullable=True)  # 不用desc！
    content = Column(Text, nullable=True)
    image = Column(String(500), nullable=True)
    create_time = Column(DateTime, default=datetime.now)

    def __repr__(self):
        return f"<Knowledge {self.id} {self.title}>"