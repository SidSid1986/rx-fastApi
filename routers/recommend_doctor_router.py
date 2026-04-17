from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_
from database import get_db
from models.recommend_doctor_model import RecommendDoctor
from models.doctor_model import Doctor  # 引入正式医生表
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

recommend_doctor_router = APIRouter(prefix="/recommend-doctor", tags=["推荐医生"])


# 提交表单
class CreateForm(BaseModel):
    name: str
    hospital: str | None = None
    title: str | None = None
    content: str


# 后台保存
class DoctorSaveRequest(BaseModel):
    id: Optional[int] = None
    name: str
    hospital: Optional[str] = None
    title: Optional[str] = None
    content: str
    status: Optional[int] = 0


# 1. 提交推荐（小程序）
@recommend_doctor_router.post("/add")
def add(req: CreateForm, db: Session = Depends(get_db)):
    item = RecommendDoctor(
        name=req.name,
        hospital=req.hospital,
        title=req.title,
        content=req.content,
        status=0
    )
    db.add(item)
    db.commit()
    return {"code": 200, "msg": "提交成功"}


# 2. 列表（小程序）
@recommend_doctor_router.get("/list")
def get_list(db: Session = Depends(get_db)):
    data = db.query(RecommendDoctor).order_by(RecommendDoctor.id.desc()).all()
    return {"code": 200, "data": data}


# 3. 后台列表（搜索+分页）
@recommend_doctor_router.get("/admin/list")
def admin_list(
        keyword: Optional[str] = None,
        page: int = 1,
        limit: int = 10,
        db: Session = Depends(get_db)
):
    query = db.query(RecommendDoctor).order_by(RecommendDoctor.id.desc())
    if keyword:
        query = query.filter(
            or_(
                RecommendDoctor.name.like(f"%{keyword}%"),
                RecommendDoctor.hospital.like(f"%{keyword}%"),
                RecommendDoctor.title.like(f"%{keyword}%")
            )
        )
    total = query.count()
    skip = (page - 1) * limit
    items = query.offset(skip).limit(limit).all()
    return {"code": 200, "data": items, "total": total}


# 4. 保存/审核（核心：审核通过 → 自动加入正式医生）
@recommend_doctor_router.post("/admin/save")
def admin_save(req: DoctorSaveRequest, db: Session = Depends(get_db)):
    if req.id:
        item = db.query(RecommendDoctor).filter(RecommendDoctor.id == req.id).first()
        if not item:
            raise HTTPException(status_code=404)

        old_status = item.status
        item.name = req.name
        item.hospital = req.hospital
        item.title = req.title
        item.content = req.content
        item.status = req.status

        # ====================== 【关键】审核通过 → 自动进正式医生表 ======================
        if req.status == 1 and old_status != 1:
            # 检查是否已存在
            exist = db.query(Doctor).filter(Doctor.name == req.name).first()
            if not exist:
                new_doc = Doctor(
                    name=req.name,
                    title=req.title,
                    hospital=req.hospital,
                    desc=req.content,
                    online=False
                )
                db.add(new_doc)
    else:
        item = RecommendDoctor(
            name=req.name,
            hospital=req.hospital,
            title=req.title,
            content=req.content,
            status=req.status,
            create_time=datetime.now()
        )
        db.add(item)

    db.commit()
    return {"code": 200, "msg": "保存成功"}


# 5. 删除
@recommend_doctor_router.post("/admin/delete")
def admin_delete(id: int, db: Session = Depends(get_db)):
    item = db.query(RecommendDoctor).filter(RecommendDoctor.id == id).first()
    if not item:
        raise HTTPException(status_code=404)
    db.delete(item)
    db.commit()
    return {"code": 200, "msg": "删除成功"}