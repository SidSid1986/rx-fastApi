from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.recommend_doctor_model import RecommendDoctor
from pydantic import BaseModel

recommend_doctor_router = APIRouter(prefix="/recommend-doctor", tags=["推荐医生"])

# 提交表单（选填修复）
class CreateForm(BaseModel):
    name: str                      # 必填
    hospital: str | None = None    # 选填
    title: str | None = None       # 选填
    content: str                   # 必填

# 1. 提交推荐
@recommend_doctor_router.post("/add")
def add(req: CreateForm, db: Session = Depends(get_db)):
    item = RecommendDoctor(
        name=req.name,
        hospital=req.hospital,
        title=req.title,
        content=req.content,
        status=0  # 0=审核中 1=已通过
    )
    db.add(item)
    db.commit()
    return {"code": 200, "msg": "提交成功"}

# 2. 推荐医生列表（前端页面用）
@recommend_doctor_router.get("/list")
def get_list(db: Session = Depends(get_db)):
    # 按时间倒序，最新的在前面
    list = db.query(RecommendDoctor).order_by(RecommendDoctor.id.desc()).all()
    return {"code": 200, "data": list}