from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.function_model import Function
from datetime import datetime
from pydantic import BaseModel, Field

function_router = APIRouter(prefix="/function", tags=["首页功能入口管理"])


# ====================== 请求模型 ======================
class FunctionSaveRequest(BaseModel):
    id: Optional[int] = Field(None, description="ID，新增不传，修改传")
    name: str = Field(..., description="功能名称")
    icon: str = Field(..., description="u-icon 图标名称")
    path: str = Field(..., description="小程序跳转路径")
    sort: int = Field(1, description="排序序号")


# ====================== 接口 ======================

# 1. 获取功能列表（首页使用）
@function_router.get("/list", summary="获取功能入口列表")
def get_function_list(db: Session = Depends(get_db)):
    functions = db.query(Function).order_by(Function.sort.asc()).all()
    return {
        "code": 200,
        "msg": "获取成功",
        "data": functions
    }


# 2. 统一保存：新增 / 修改 共用 save
@function_router.post("/save", summary="新增或修改功能入口")
def save_function(
        request: FunctionSaveRequest,
        db: Session = Depends(get_db)
):
    # 修改
    if request.id:
        func = db.query(Function).filter(Function.id == request.id).first()
        if not func:
            raise HTTPException(status_code=404, detail="功能入口不存在")

        func.name = request.name
        func.icon = request.icon
        func.path = request.path
        func.sort = request.sort

    # 新增
    else:
        func = Function(
            name=request.name,
            icon=request.icon,
            path=request.path,
            sort=request.sort
        )
        db.add(func)

    try:
        db.commit()
        db.refresh(func)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"保存失败：{str(e)}")

    return {
        "code": 200,
        "msg": "保存成功",
        "data": func
    }


# 3. 删除功能入口
@function_router.post("/delete", summary="删除功能入口")
def delete_function(id: int, db: Session = Depends(get_db)):
    func = db.query(Function).filter(Function.id == id).first()
    if not func:
        raise HTTPException(status_code=404, detail="功能入口不存在")

    db.delete(func)
    db.commit()
    return {
        "code": 200,
        "msg": "删除成功"
    }