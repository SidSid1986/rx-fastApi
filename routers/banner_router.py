import os
import uuid
import shutil
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from database import get_db
from models.banner_model import Banner
from datetime import datetime
from pydantic import BaseModel, Field

banner_router = APIRouter(prefix="/banner", tags=["轮播图管理"])

# 上传图片配置
BANNER_UPLOAD_DIR = "static/uploads/banner"
os.makedirs(BANNER_UPLOAD_DIR, exist_ok=True)


# ====================== 请求模型 ======================
class BannerSaveRequest(BaseModel):
    id: Optional[int] = Field(None, description="ID，新增不传，修改传")
    image: str = Field(..., description="轮播图URL")
    sort: int = Field(1, description="排序号")


# ====================== 接口 ======================

# 1. 获取所有轮播图（按 sort 正序）
@banner_router.get("/list", summary="获取轮播图列表")
def get_banner_list(db: Session = Depends(get_db)):
    banners = db.query(Banner).order_by(Banner.sort.asc()).all()
    return {
        "code": 200,
        "msg": "获取成功",
        "data": banners
    }


# 2. 保存（新增/修改 统一用 save）
@banner_router.post("/save", summary="新增或修改轮播图")
def save_banner(
        request: BannerSaveRequest,
        db: Session = Depends(get_db)
):
    # 如果传了 id → 修改
    if request.id:
        banner = db.query(Banner).filter(Banner.id == request.id).first()
        if not banner:
            raise HTTPException(status_code=404, detail="轮播图不存在")

        banner.image = request.image
        banner.sort = request.sort
    else:
        # 没传 id → 新增
        banner = Banner(
            image=request.image,
            sort=request.sort,
            create_time=datetime.now()
        )
        db.add(banner)

    try:
        db.commit()
        db.refresh(banner)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"保存失败：{str(e)}")

    return {
        "code": 200,
        "msg": "保存成功",
        "data": banner
    }


# 3. 删除轮播图
@banner_router.post("/delete", summary="删除轮播图")
def delete_banner(id: int, db: Session = Depends(get_db)):
    banner = db.query(Banner).filter(Banner.id == id).first()
    if not banner:
        raise HTTPException(status_code=404, detail="轮播图不存在")

    db.delete(banner)
    db.commit()
    return {
        "code": 200,
        "msg": "删除成功"
    }


# 4. 上传轮播图图片（和你 about 模板完全一致）
@banner_router.post("/upload_image", summary="上传轮播图图片")
async def upload_banner_image(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="只能上传图片")

    original = file.filename
    ext = original.rsplit(".", 1)[1].lower() if "." in original else "jpg"
    allowed = ["jpg", "jpeg", "png", "gif", "webp"]
    if ext not in allowed:
        raise HTTPException(status_code=400, detail="不支持的图片格式")

    filename = f"{uuid.uuid4()}.{ext}"
    path = os.path.join(BANNER_UPLOAD_DIR, filename)

    try:
        with open(path, "wb") as f:
            shutil.copyfileobj(file.file, f)
    except:
        raise HTTPException(status_code=500, detail="图片保存失败")

    image_url = f"/static/uploads/banner/{filename}"

    return {
        "code": 200,
        "msg": "上传成功",
        "data": {"url": image_url}
    }