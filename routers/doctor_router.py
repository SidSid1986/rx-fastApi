import json
import os
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from database import get_db
from models.doctor_model import Doctor
from datetime import datetime
from pydantic import BaseModel, Field

doctor_router = APIRouter(prefix="/doctor", tags=["名医管理"])

DOCTOR_UPLOAD_DIR = "static/uploads/doctor"
os.makedirs(DOCTOR_UPLOAD_DIR, exist_ok=True)


# 安全解析 JSON 背景
def parse_background(json_str):
    try:
        if not json_str:
            return []
        return json.loads(json_str)
    except:
        return []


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


# ====================== 接口 ======================

@doctor_router.get("/list", summary="获取医生列表")
def get_doctor_list(db: Session = Depends(get_db)):
    doctors = db.query(Doctor).order_by(Doctor.create_time.desc()).all()

    # 🔥 手动格式化，彻底不返回 reviews
    data = []
    for d in doctors:
        data.append({
            "id": d.id,
            "name": d.name,
            "title": d.title,
            "hospital": d.hospital,
            "avatar": d.avatar,
            "department": d.department,
            "online": d.online,
            "tags": d.tags,
            "experience": d.experience,
            "patients": d.patients,
            "rating": float(d.rating),
            "response_time": d.response_time,
            "consult_price": d.consult_price,
            "desc": d.desc,
            "introduction": d.introduction,
            "background": d.background,
            "create_time": d.create_time.isoformat()
        })

    return {
        "code": 200,
        "msg": "获取成功",
        "data": data
    }


@doctor_router.get("/detail", summary="获取医生详情（含评价）")
def get_doctor_detail(id: int, db: Session = Depends(get_db)):
    doctor = db.query(Doctor).filter(Doctor.id == id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="医生不存在")

    return {
        "code": 200,
        "msg": "获取成功",
        "data": {
            "id": doctor.id,
            "name": doctor.name,
            "title": doctor.title,
            "hospital": doctor.hospital,
            "avatar": doctor.avatar,
            "tags": doctor.tags,
            "rating": float(doctor.rating),
            "desc": doctor.desc,
            "introduction": doctor.introduction,
            "background": parse_background(doctor.background), # 自动转数组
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


@doctor_router.post("/save", summary="新增或修改医生信息")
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
        "data": doctor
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
async def upload_doctor_avatar(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="只能上传图片")

    original = file.filename
    ext = original.rsplit(".", 1)[1].lower() if "." in original else "jpg"
    allowed = ["jpg", "jpeg", "png", "gif", "webp"]
    if ext not in allowed:
        raise HTTPException(status_code=400, detail="不支持的图片格式")

    filename = f"{uuid.uuid4()}.{ext}"
    path = os.path.join(DOCTOR_UPLOAD_DIR, filename)

    try:
        with open(path, "wb") as f:
            shutil.copyfileobj(file.file, f)
    except:
        raise HTTPException(status_code=500, detail="头像保存失败")

    avatar_url = f"/static/uploads/doctor/{filename}"
    return {
        "code": 200,
        "msg": "上传成功",
        "data": {"url": avatar_url}
    }