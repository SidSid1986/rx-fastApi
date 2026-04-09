from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from database import Base

# ====================== 1. 首页轮播图 Banner ======================
class Banner(Base):
    __tablename__ = "banner"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    # 轮播图图片地址
    image = Column(String(500), nullable=False, comment="轮播图图片URL")
    # 排序（越小越靠前）
    sort = Column(Integer, default=1, comment="排序序号")
    # 创建时间
    create_time = Column(DateTime, default=datetime.now, comment="创建时间")

    def __repr__(self):
        return f"<Banner(id={self.id}, image={self.image})>"










