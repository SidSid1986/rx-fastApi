import os
import uuid
import shutil
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from database import get_db
from models.post_model import Post
from datetime import datetime
from pydantic import BaseModel, Field

post_router = APIRouter(prefix="/post", tags=["交流社区帖子管理"])

# 社区用户头像上传目录
POST_UPLOAD_DIR = "static/uploads/post"
os.makedirs(POST_UPLOAD_DIR, exist_ok=True)


# ====================== 请求模型 ======================
class PostSaveRequest(BaseModel):
    id: Optional[int] = Field(None, description="ID，新增不传，修改传")
    username: str = Field(..., description="用户昵称")
    avatar: Optional[str] = Field("", description="用户头像URL")
    time: Optional[str] = Field("", description="显示发布时间")
    content: str = Field(..., description="帖子内容")
    likes: Optional[int] = Field(0, description="点赞数")
    comments: Optional[int] = Field(0, description="评论数")


# ====================== 接口 ======================

# 1. 获取帖子列表（首页使用）
@post_router.get("/list", summary="获取社区帖子列表")
def get_post_list(db: Session = Depends(get_db)):
    posts = db.query(Post).order_by(Post.create_time.desc()).all()
    return {
        "code": 200,
        "msg": "获取成功",
        "data": posts
    }


# 2. 获取帖子详情
@post_router.get("/detail", summary="获取帖子详情")
def get_post_detail(id: int, db: Session = Depends(get_db)):
    post = db.query(Post).filter(Post.id == id).first()
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")

    return {
        "code": 200,
        "msg": "获取成功",
        "data": post
    }


# 3. 统一保存：新增 / 修改 共用 save
@post_router.post("/save", summary="新增或修改社区帖子")
def save_post(
        request: PostSaveRequest,
        db: Session = Depends(get_db)
):
    # 修改
    if request.id:
        post = db.query(Post).filter(Post.id == request.id).first()
        if not post:
            raise HTTPException(status_code=404, detail="帖子不存在")

        post.username = request.username
        post.avatar = request.avatar
        post.time = request.time
        post.content = request.content
        post.likes = request.likes
        post.comments = request.comments

    # 新增
    else:
        post = Post(
            username=request.username,
            avatar=request.avatar,
            time=request.time,
            content=request.content,
            likes=request.likes,
            comments=request.comments,
            create_time=datetime.now()
        )
        db.add(post)

    try:
        db.commit()
        db.refresh(post)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"保存失败：{str(e)}")

    return {
        "code": 200,
        "msg": "保存成功",
        "data": post
    }


# 4. 删除帖子
@post_router.post("/delete", summary="删除社区帖子")
def delete_post(id: int, db: Session = Depends(get_db)):
    post = db.query(Post).filter(Post.id == id).first()
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")

    db.delete(post)
    db.commit()
    return {
        "code": 200,
        "msg": "删除成功"
    }


# 5. 上传用户头像
@post_router.post("/upload_avatar", summary="上传发帖用户头像")
async def upload_post_avatar(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="只能上传图片")

    original = file.filename
    ext = original.rsplit(".", 1)[1].lower() if "." in original else "jpg"
    allowed = ["jpg", "jpeg", "png", "gif", "webp"]
    if ext not in allowed:
        raise HTTPException(status_code=400, detail="不支持的图片格式")

    filename = f"{uuid.uuid4()}.{ext}"
    path = os.path.join(POST_UPLOAD_DIR, filename)

    try:
        with open(path, "wb") as f:
            shutil.copyfileobj(file.file, f)
    except:
        raise HTTPException(status_code=500, detail="头像保存失败")

    avatar_url = f"/static/uploads/post/{filename}"

    return {
        "code": 200,
        "msg": "上传成功",
        "data": {"url": avatar_url}
    }


# 6. 点赞接口（小程序必备）
@post_router.post("/like", summary="帖子点赞 +1")
def like_post(id: int, db: Session = Depends(get_db)):
    post = db.query(Post).filter(Post.id == id).first()
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")

    post.likes += 1
    db.commit()
    return {
        "code": 200,
        "msg": "点赞成功",
        "data": {"likes": post.likes}
    }