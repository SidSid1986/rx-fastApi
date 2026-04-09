from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from database import Base


# ====================== 4. 乳腺健康知识 Knowledge ======================
class Knowledge(Base):
    __tablename__ = "knowledge"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    # 文章标题
    title = Column(String(200), nullable=False, comment="知识文章标题")
    # 简介
    desc = Column(Text, nullable=True, comment="文章简介")
    # 封面图
    image = Column(String(500), nullable=True, comment="文章封面图片")
    # 文章详情内容（富文本）
    content = Column(Text, nullable=True, comment="文章详细内容")
    # 创建时间
    create_time = Column(DateTime, default=datetime.now, comment="发布时间")

    def __repr__(self):
        return f"<Knowledge(id={self.id}, title={self.title})>"