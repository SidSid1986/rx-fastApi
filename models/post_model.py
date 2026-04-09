from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from database import Base

# ====================== 5. 社区帖子 Post ======================
class Post(Base):
    __tablename__ = "post"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    # 用户名
    username = Column(String(100), nullable=False, comment="发帖用户昵称")
    # 用户头像
    avatar = Column(String(500), nullable=True, comment="用户头像")
    # 发布时间展示文字
    time = Column(String(100), nullable=True, comment="发布时间展示")
    # 帖子内容
    content = Column(Text, nullable=False, comment="帖子正文内容")
    # 点赞数
    likes = Column(Integer, default=0, comment="点赞数量")
    # 评论数
    comments = Column(Integer, default=0, comment="评论数量")
    # 真实发布时间
    create_time = Column(DateTime, default=datetime.now, comment="发布时间")

    def __repr__(self):
        return f"<Post(id={self.id}, username={self.username}, likes={self.likes})>"