from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from database import Base


# ====================== 2. 首页功能入口 Function ======================
class Function(Base):
    __tablename__ = "function"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    # 功能名称：名医咨询 / 健康知识
    name = Column(String(100), nullable=False, comment="功能名称")
    # 图标名称：u-icon 用的 name
    icon = Column(String(100), nullable=False, comment="图标标识")
    # 跳转页面路径
    path = Column(String(500), nullable=False, comment="小程序跳转路径")
    # 排序
    sort = Column(Integer, default=1, comment="排序序号")

    def __repr__(self):
        return f"<Function(id={self.id}, name={self.name})>"





