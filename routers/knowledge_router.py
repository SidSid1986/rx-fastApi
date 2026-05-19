from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_
from database import get_db
from models.knowledge_model import Knowledge
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

knowledge_router = APIRouter(prefix="/knowledge", tags=["健康知识"])

# 时间格式化（去掉T，正常显示）
def format_time(dt: datetime):
    if not dt:
        return ""
    return dt.strftime("%Y-%m-%d %H:%M:%S")

# ======================
# 请求体模型（统一用 save）
# ======================
class KnowledgeSaveRequest(BaseModel):
    id: Optional[int] = None
    title: str
    desc: Optional[str] = None
    content: Optional[str] = None
    image: Optional[str] = None

# ======================
# 1. 列表（分页+搜索，admin用）
# ======================
@knowledge_router.get("/list")
def get_list(
    keyword: Optional[str] = None,
    page: int = 1,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    query = db.query(Knowledge).order_by(Knowledge.id.desc())

    if keyword:
        query = query.filter(
            or_(
                Knowledge.title.like(f"%{keyword}%"),
                Knowledge.description.like(f"%{keyword}%")
            )
        )

    total = query.count()
    skip = (page - 1) * limit
    data = query.offset(skip).limit(limit).all()

    res = []
    for item in data:
        res.append({
            "id": item.id,
            "title": item.title,
            "desc": item.description,
            "image": item.image,
            "author": item.author,
            "view_count": item.view_count,
            "create_time": format_time(item.create_time)  # 时间格式化
        })
    return {"code": 200, "msg": "成功", "data": res, "total": total}

# ======================
# 2. 详情（已修复：返回create_time，去掉T）
# ======================
@knowledge_router.get("/detail")
def get_detail(id: int, db: Session = Depends(get_db)):
    item = db.query(Knowledge).filter(Knowledge.id == id).first()
    if not item:
        raise HTTPException(status_code=404)
    return {
        "code": 200,
        "data": {
            "id": item.id,
            "title": item.title,
            "desc": item.description,
            "content": item.content,
            "image": item.image,
            "create_time": format_time(item.create_time)  # 这里加上了！
        }
    }

# ======================
# 3. 新增/修改（统一save）
# ======================
@knowledge_router.post("/save")
def save_knowledge(req: KnowledgeSaveRequest, db: Session = Depends(get_db)):
    if req.id:
        item = db.query(Knowledge).filter(Knowledge.id == req.id).first()
        if not item:
            raise HTTPException(status_code=404)
        item.title = req.title
        item.description = req.desc
        item.content = req.content
        item.image = req.image
        # 编辑也更新时间
        item.create_time = datetime.now()
    else:
        # 新增自动写入时间
        item = Knowledge(
            title=req.title,
            description=req.desc,
            content=req.content,
            image=req.image,
            create_time=datetime.now()
        )
        db.add(item)
    db.commit()
    return {"code": 200, "msg": "保存成功"}

# ======================
# 4. 删除
# ======================
@knowledge_router.post("/delete")
def delete_knowledge(id: int, db: Session = Depends(get_db)):
    item = db.query(Knowledge).filter(Knowledge.id == id).first()
    if not item:
        raise HTTPException(status_code=404)
    db.delete(item)
    db.commit()
    return {"code": 200, "msg": "删除成功"}