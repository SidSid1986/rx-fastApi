from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_
from database import get_db
from models.community_model import CommunityPost, CommunityComment
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

community_router = APIRouter(prefix="/community", tags=["交流社区"])


# ====================== 帖子 ======================
class PostCreate(BaseModel):
    id: Optional[int] = None
    username: str
    avatar: str | None = None
    title: str | None = None
    content: str


# 格式化时间函数
def format_time(dt: datetime):
    if not dt:
        return None
    return dt.strftime("%Y-%m-%d %H:%M:%S")


# 列表（带分页+搜索，给admin用）
@community_router.get("/list")
def list_post(
        keyword: Optional[str] = None,
        page: int = 1,
        limit: int = 10,
        db: Session = Depends(get_db)
):
    query = db.query(CommunityPost).order_by(CommunityPost.id.desc())

    if keyword:
        query = query.filter(
            or_(
                CommunityPost.title.like(f"%{keyword}%"),
                CommunityPost.content.like(f"%{keyword}%"),
                CommunityPost.username.like(f"%{keyword}%")
            )
        )

    total = query.count()
    skip = (page - 1) * limit
    posts = query.offset(skip).limit(limit).all()

    # 格式化时间
    result = []
    for p in posts:
        item = {
            "id": p.id,
            "username": p.username,
            "avatar": p.avatar,
            "title": p.title,
            "content": p.content,
            "create_time": format_time(p.create_time)
        }
        result.append(item)

    return {
        "code": 200,
        "data": result,
        "total": total
    }


# 保存（新增+修改）
@community_router.post("/save")
def save_post(req: PostCreate, db: Session = Depends(get_db)):
    if req.id:
        post = db.query(CommunityPost).filter(CommunityPost.id == req.id).first()
        if not post:
            raise HTTPException(status_code=404, detail="帖子不存在")
        post.username = req.username
        post.avatar = req.avatar
        post.title = req.title
        post.content = req.content
    else:
        post = CommunityPost(
            username=req.username,
            avatar=req.avatar,
            title=req.title,
            content=req.content,
            create_time=datetime.now()
        )
        db.add(post)
    db.commit()
    return {"code": 200, "msg": "保存成功"}


# 删除
@community_router.post("/delete")
def delete_post(id: int, db: Session = Depends(get_db)):
    post = db.query(CommunityPost).filter(CommunityPost.id == id).first()
    if not post:
        raise HTTPException(status_code=404, detail="不存在")

    # 删除帖子时同时删除评论
    db.query(CommunityComment).filter(CommunityComment.post_id == id).delete()
    db.delete(post)
    db.commit()
    return {"code": 200, "msg": "删除成功"}


# 详情
@community_router.get("/detail")
def detail_post(id: int, db: Session = Depends(get_db)):
    post = db.query(CommunityPost).filter(CommunityPost.id == id).first()
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")

    comments = db.query(CommunityComment).filter(CommunityComment.post_id == id).order_by(
        CommunityComment.id.asc()).all()

    # 格式化帖子时间
    post_data = {
        "id": post.id,
        "username": post.username,
        "avatar": post.avatar,
        "title": post.title,
        "content": post.content,
        "create_time": format_time(post.create_time)
    }

    # 格式化评论时间
    comment_list = []
    for c in comments:
        comment_list.append({
            "id": c.id,
            "post_id": c.post_id,
            "username": c.username,
            "avatar": c.avatar,
            "content": c.content,
            "create_time": format_time(c.create_time)
        })

    return {
        "code": 200,
        "data": {
            "post": post_data,
            "comments": comment_list
        }
    }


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
        content=req.content,
        create_time=datetime.now()
    )
    db.add(c)
    db.commit()
    return {"code": 200, "msg": "回复成功"}


# ====================== 【后台必备】获取评论列表 ======================
@community_router.get("/comment/list")
def comment_list(post_id: int, db: Session = Depends(get_db)):
    comments = db.query(CommunityComment) \
        .filter(CommunityComment.post_id == post_id) \
        .order_by(CommunityComment.id.asc()).all()

    # 格式化时间
    result = []
    for c in comments:
        item = {
            "id": c.id,
            "post_id": c.post_id,
            "username": c.username,
            "avatar": c.avatar,
            "content": c.content,
            "create_time": format_time(c.create_time)
        }
        result.append(item)

    return {"code": 200, "data": result}


# ====================== 【后台必备】删除评论 ======================
@community_router.post("/comment/delete")
def comment_delete(id: int, db: Session = Depends(get_db)):
    c = db.query(CommunityComment).filter(CommunityComment.id == id).first()
    if not c:
        raise HTTPException(status_code=404, detail="评论不存在")
    db.delete(c)
    db.commit()
    return {"code": 200, "msg": "删除评论成功"}