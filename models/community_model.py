from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from database import Base

# 社区帖子
class CommunityPost(Base):
    __tablename__ = "community_post"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(100), nullable=False, comment="用户名")
    avatar = Column(String(500), nullable=True, comment="头像")
    title = Column(String(200), comment="标题")
    content = Column(Text, nullable=False, comment="内容")
    create_time = Column(DateTime, default=datetime.now)

# 社区评论 / 回帖
class CommunityComment(Base):
    __tablename__ = "community_comment"

    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer, nullable=False, comment="帖子ID")
    username = Column(String(100), nullable=False, comment="回复人")
    avatar = Column(String(500), nullable=True, comment="回复人头像")
    content = Column(Text, nullable=False, comment="回复内容")
    create_time = Column(DateTime, default=datetime.now)