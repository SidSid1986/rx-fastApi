import os
import uuid
import shutil
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from database import get_db
from models.knowledge_model import Knowledge
from datetime import datetime
from pydantic import BaseModel, Field

knowledge_router = APIRouter(prefix="/knowledge", tags=["乳腺健康知识管理"])

# 知识封面图 + 富文本图片上传目录
KNOWLEDGE_UPLOAD_DIR = "static/uploads/knowledge"
os.makedirs(KNOWLEDGE_UPLOAD_DIR, exist_ok=True)


# ====================== 请求模型 ======================
class KnowledgeSaveRequest(BaseModel):
    id: Optional[int] = Field(None, description="ID，新增不传，修改传")
    title: str = Field(..., description="文章标题")
    desc: Optional[str] = Field("", description="文章简介")
    image: Optional[str] = Field("", description="封面图片URL")
    content: Optional[str] = Field("", description="富文本内容")


# ====================== 接口 ======================

# 1. 获取知识列表（首页使用）
@knowledge_router.get("/list", summary="获取健康知识列表")
def get_knowledge_list(db: Session = Depends(get_db)):
    knowledge_list = db.query(Knowledge).order_by(Knowledge.create_time.desc()).all()
    return {
        "code": 200,
        "msg": "获取成功",
        "data": knowledge_list
    }


# 2. 获取单篇知识详情
@knowledge_router.get("/detail", summary="获取知识详情")
def get_knowledge_detail(id: int, db: Session = Depends(get_db)):
    knowledge = db.query(Knowledge).filter(Knowledge.id == id).first()
    if not knowledge:
        raise HTTPException(status_code=404, detail="文章不存在")

    return {
        "code": 200,
        "msg": "获取成功",
        "data": knowledge
    }


# 3. 统一保存：新增 / 修改 共用 save
@knowledge_router.post("/save", summary="新增或修改健康知识")
def save_knowledge(
        request: KnowledgeSaveRequest,
        db: Session = Depends(get_db)
):
    # 修改
    if request.id:
        knowledge = db.query(Knowledge).filter(Knowledge.id == request.id).first()
        if not knowledge:
            raise HTTPException(status_code=404, detail="文章不存在")

        knowledge.title = request.title
        knowledge.desc = request.desc
        knowledge.image = request.image
        knowledge.content = request.content

    # 新增
    else:
        knowledge = Knowledge(
            title=request.title,
            desc=request.desc,
            image=request.image,
            content=request.content,
            create_time=datetime.now()
        )
        db.add(knowledge)

    try:
        db.commit()
        db.refresh(knowledge)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"保存失败：{str(e)}")

    return {
        "code": 200,
        "msg": "保存成功",
        "data": knowledge
    }


# 4. 删除知识文章
@knowledge_router.post("/delete", summary="删除健康知识")
def delete_knowledge(id: int, db: Session = Depends(get_db)):
    knowledge = db.query(Knowledge).filter(Knowledge.id == id).first()
    if not knowledge:
        raise HTTPException(status_code=404, detail="文章不存在")

    db.delete(knowledge)
    db.commit()
    return {
        "code": 200,
        "msg": "删除成功"
    }


# 5. 上传封面图 / 富文本图片
@knowledge_router.post("/upload_image", summary="上传知识图片（封面/富文本）")
async def upload_knowledge_image(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="只能上传图片")

    original = file.filename
    ext = original.rsplit(".", 1)[1].lower() if "." in original else "jpg"
    allowed = ["jpg", "jpeg", "png", "gif", "webp"]
    if ext not in allowed:
        raise HTTPException(status_code=400, detail="不支持的图片格式")

    filename = f"{uuid.uuid4()}.{ext}"
    path = os.path.join(KNOWLEDGE_UPLOAD_DIR, filename)

    try:
        with open(path, "wb") as f:
            shutil.copyfileobj(file.file, f)
    except:
        raise HTTPException(status_code=500, detail="图片保存失败")

    image_url = f"/static/uploads/knowledge/{filename}"

    return {
        "code": 200,
        "msg": "上传成功",
        "data": {"url": image_url}
    }