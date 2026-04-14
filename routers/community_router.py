from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.community_model import CommunityPost, CommunityComment
from pydantic import BaseModel
from datetime import datetime

community_router = APIRouter(prefix="/community", tags=["交流社区"])

# ====================== 帖子 ======================
class PostCreate(BaseModel):
    username: str
    avatar: str | None = None
    title: str | None = None
    content: str

# 列表
@community_router.get("/post/list")
def list_post(db: Session = Depends(get_db)):
    posts = db.query(CommunityPost).order_by(CommunityPost.id.desc()).all()
    return {"code": 200, "data": posts}

# 详情
@community_router.get("/post/detail")
def detail_post(id: int, db: Session = Depends(get_db)):
    post = db.query(CommunityPost).filter(CommunityPost.id == id).first()
    if not post:
        raise HTTPException(status_code=404)
    comments = db.query(CommunityComment).filter(CommunityComment.post_id == id).order_by(CommunityComment.id.asc()).all()
    return {"code": 200, "data": {"post": post, "comments": comments}}

# 发布
@community_router.post("/post/add")
def add_post(req: PostCreate, db: Session = Depends(get_db)):
    post = CommunityPost(
        username=req.username,
        avatar=req.avatar,
        title=req.title,
        content=req.content
    )
    db.add(post)
    db.commit()
    return {"code": 200, "msg": "发布成功"}

# ====================== 评论/回帖 ======================
class CommentCreate(BaseModel):
    post_id: int
    username: str
    avatar: str | None = None
    content: str

@community_router.post("/comment/add")
def add_comment(req: CommentCreate, db: Session = Depends(get_db)):
    c = CommunityComment(
        post_id=req.post_id,
        username=req.username,
        avatar=req.avatar,
        content=req.content
    )
    db.add(c)
    db.commit()
    return {"code": 200, "msg": "回复成功"}