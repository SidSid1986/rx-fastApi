from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.knowledge_model import Knowledge
from pydantic import BaseModel
from datetime import datetime

knowledge_router = APIRouter(prefix="/knowledge", tags=["健康知识"])

# ======================
# 请求体模型
# ======================
class KnowledgeCreate(BaseModel):
    title: str
    desc: str = None
    content: str = None
    image: str = None

class KnowledgeUpdate(BaseModel):
    title: str = None
    desc: str = None
    content: str = None
    image: str = None

# ======================
# 1. 列表接口
# ======================
@knowledge_router.get("/list")
def get_list(db: Session = Depends(get_db)):
    data = db.query(Knowledge).order_by(Knowledge.id.desc()).all()
    res = []
    for item in data:
        res.append({
            "id": item.id,
            "title": item.title,
            "desc": item.description,  # 映射给前端
            "image": item.image,
            "create_time": item.create_time
        })
    return {"code": 200, "msg": "成功", "data": res}
# ======================
# 2. 详情接口
# ======================
@knowledge_router.get("/detail/{id}")
def get_detail(id: int, db: Session = Depends(get_db)):
    item = db.query(Knowledge).filter(Knowledge.id == id).first()
    if not item:
        raise HTTPException(status_code=404)
    return {
        "code": 200,
        "msg": "成功",
        "data": {
            "id": item.id,
            "title": item.title,
            "desc": item.description,
            "content": item.content,
            "image": item.image
        }
    }

# ======================
# 3. 添加
# ======================
@knowledge_router.post("/add")
def add_knowledge(req: KnowledgeCreate, db: Session = Depends(get_db)):
    new_item = Knowledge(
        title=req.title,
        desc=req.desc,
        content=req.content,
        image=req.image
    )
    db.add(new_item)
    db.commit()
    return {"code": 200, "msg": "添加成功"}

# ======================
# 4. 修改
# ======================
@knowledge_router.post("/update/{id}")
def update_knowledge(id: int, req: KnowledgeUpdate, db: Session = Depends(get_db)):
    item = db.query(Knowledge).filter(Knowledge.id == id).first()
    if not item:
        raise HTTPException(status_code=404)

    if req.title: item.title = req.title
    if req.desc: item.desc = req.desc
    if req.content: item.content = req.content
    if req.image: item.image = req.image

    db.commit()
    return {"code": 200, "msg": "修改成功"}

# ======================
# 5. 删除
# ======================
@knowledge_router.post("/delete/{id}")
def delete_knowledge(id: int, db: Session = Depends(get_db)):
    item = db.query(Knowledge).filter(Knowledge.id == id).first()
    if not item:
        raise HTTPException(status_code=404)
    db.delete(item)
    db.commit()
    return {"code": 200, "msg": "删除成功"}