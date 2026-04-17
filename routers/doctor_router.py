import os
import uuid
import json
import shutil
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import or_
from database import get_db
from models.doctor_model import Doctor
from datetime import datetime
from pydantic import BaseModel, Field

doctor_router = APIRouter(prefix="/doctor", tags=["名医管理"])

DOCTOR_UPLOAD_DIR = "static/uploads/doctor"
os.makedirs(DOCTOR_UPLOAD_DIR, exist_ok=True)


# ====================== 请求模型 ======================
class DoctorSaveRequest(BaseModel):
    id: Optional[int] = Field(None, description="ID，新增不传，修改传")
    name: str = Field(..., description="医生姓名")
    title: Optional[str] = Field("", description="职称")
    hospital: Optional[str] = Field("", description="医院")
    avatar: Optional[str] = Field("", description="头像URL")
    department: Optional[str] = Field("", description="科室编码")
    online: Optional[bool] = Field(False, description="是否在线")
    tags: Optional[str] = Field("", description="擅长标签，逗号分隔")
    experience: Optional[int] = Field(0, description="从业年限")
    patients: Optional[int] = Field(0, description="服务患者数")
    rating: Optional[float] = Field(4.5, description="评分")
    response_time: Optional[int] = Field(15, description="平均回复时间")
    consult_price: Optional[int] = Field(198, description="咨询价格")
    desc: Optional[str] = Field("", description="简介")
    introduction: Optional[str] = Field("", description="详细介绍")
    background: Optional[str] = Field("", description="专业背景JSON")


# 安全解析JSON
def safe_json(s):
    try:
        return json.loads(s) if s else []
    except:
        return []


# ====================== 接口 =====================
@doctor_router.get("/list", summary="获取医生列表（分页+搜索+科室）")
def get_doctor_list(
    keyword: Optional[str] = None,
    department: Optional[str] = None,  # 科室筛选
    page: int = 1,                      # 页码，默认第1页
    limit: int = 5,                     # 每页5条（前端上拉加载用）
    db: Session = Depends(get_db)
):
    query = db.query(Doctor).order_by(Doctor.create_time.desc())

    # 1. 关键词搜索（姓名/职称/医院）
    if keyword:
        query = query.filter(
            or_(
                Doctor.name.like(f"%{keyword}%"),
                Doctor.title.like(f"%{keyword}%"),
                Doctor.hospital.like(f"%{keyword}%")
            )
        )

    # 2. 科室筛选（精准匹配）
    if department:
        query = query.filter(Doctor.department == department)

    # 3. 分页计算
    total = query.count()          # 总条数
    skip = (page - 1) * limit      # 跳过多少条
    doctors = query.offset(skip).limit(limit).all()

    data = []
    for d in doctors:
        tag_list = [{"name": t.strip()} for t in d.tags.split(",")] if d.tags else []

        data.append({
            "id": d.id,
            "name": d.name,
            "title": d.title,
            "hospital": d.hospital,
            "avatar": d.avatar,
            "department": d.department,
            "online": d.online,
            "tags": tag_list,
            "experience": d.experience,
            "patients": d.patients,
            "rating": float(d.rating),
            "response_time": d.response_time,
            "consult_price": d.consult_price,
            "desc": d.desc,
            "introduction": d.introduction,
            "background": safe_json(d.background),
            "create_time": d.create_time.isoformat()
        })

    return {
        "code": 200,
        "msg": "获取成功",
        "data": data,
        "total": total,        # 总条数
        "page": page,          # 当前页
        "limit": limit,        # 每页条数
        "pages": total // limit + (1 if total % limit > 0 else 0) # 总页数
    }
# ====================== 追加：医生详情接口 ======================
@doctor_router.get("/detail", summary="医生详情（含评价）")
def get_doctor_detail(id: int, db: Session = Depends(get_db)):
    doctor = db.query(Doctor).filter(Doctor.id == id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="医生不存在")

    # 标签转数组
    tag_list = []
    if doctor.tags:
        tag_list = [{"name": t.strip()} for t in doctor.tags.split(",")]

    return {
        "code": 200,
        "msg": "获取成功",
        "data": {
            "id": doctor.id,
            "name": doctor.name,
            "title": doctor.title,
            "hospital": doctor.hospital,
            "avatar": doctor.avatar,
            "department": doctor.department,
            "online": doctor.online,
            "tags": tag_list,
            "experience": doctor.experience,
            "patients": doctor.patients,
            "rating": float(doctor.rating),
            "response_time": doctor.response_time,
            "consult_price": doctor.consult_price,
            "desc": doctor.desc,
            "introduction": doctor.introduction,
            "background": safe_json(doctor.background),
            "create_time": doctor.create_time.isoformat(),
            "reviews": [
                {
                    "id": r.id,
                    "name": r.name,
                    "avatar": r.avatar,
                    "rating": float(r.rating),
                    "content": r.content,
                    "create_time": r.create_time
                } for r in doctor.reviews
            ]
        }
    }


@doctor_router.post("/save", summary="新增/修改医生")
def save_doctor(
    request: DoctorSaveRequest,
    db: Session = Depends(get_db)
):
    if request.id:
        doctor = db.query(Doctor).filter(Doctor.id == request.id).first()
        if not doctor:
            raise HTTPException(status_code=404, detail="医生不存在")

        doctor.name = request.name
        doctor.title = request.title
        doctor.hospital = request.hospital
        doctor.avatar = request.avatar
        doctor.department = request.department
        doctor.online = request.online
        doctor.tags = request.tags
        doctor.experience = request.experience
        doctor.patients = request.patients
        doctor.rating = request.rating
        doctor.response_time = request.response_time
        doctor.consult_price = request.consult_price
        doctor.desc = request.desc
        doctor.introduction = request.introduction
        doctor.background = request.background

    else:
        doctor = Doctor(
            name=request.name,
            title=request.title,
            hospital=request.hospital,
            avatar=request.avatar,
            department=request.department,
            online=request.online,
            tags=request.tags,
            experience=request.experience,
            patients=request.patients,
            rating=request.rating,
            response_time=request.response_time,
            consult_price=request.consult_price,
            desc=request.desc,
            introduction=request.introduction,
            background=request.background,
            create_time=datetime.now()
        )
        db.add(doctor)

    try:
        db.commit()
        db.refresh(doctor)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"保存失败：{str(e)}")

    return {
        "code": 200,
        "msg": "保存成功",
        "data": doctor.id
    }


@doctor_router.post("/delete", summary="删除医生")
def delete_doctor(id: int, db: Session = Depends(get_db)):
    doctor = db.query(Doctor).filter(Doctor.id == id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="医生不存在")

    db.delete(doctor)
    db.commit()
    return {
        "code": 200,
        "msg": "删除成功"
    }


@doctor_router.post("/upload_avatar", summary="上传医生头像")
def upload_avatar(file: UploadFile = File(...)):
    try:
        ext = os.path.splitext(file.filename)[-1]
        filename = f"{uuid.uuid4()}{ext}"
        save_path = os.path.join(DOCTOR_UPLOAD_DIR, filename)

        with open(save_path, "wb") as f:
            shutil.copyfileobj(file.file, f)

        url = f"/static/uploads/doctor/{filename}"
        return {
            "code": 200,
            "msg": "上传成功",
            "data": {"url": url}
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"上传失败：{str(e)}")


# ====================== 新增：提交评价 ======================
from pydantic import BaseModel
from models.review_model import Review
from datetime import datetime

class ReviewCreateRequest(BaseModel):
    doctor_id: int
    rating: float
    content: str

@doctor_router.post("/add_review", summary="提交医生评价")
def add_review(
    request: ReviewCreateRequest,
    db: Session = Depends(get_db)
):
    doctor = db.query(Doctor).filter(Doctor.id == request.doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="医生不存在")

    review = Review(
        doctor_id=request.doctor_id,
        name="患者",
        avatar="/static/default-avatar.png",
        rating=request.rating,
        content=request.content,
        create_time=datetime.now().strftime("%Y-%m-%d %H:%M")
    )
    db.add(review)
    db.commit()
    return {"code":200, "msg":"评价成功"}