"""
历史记录路由
提供历史记录管理接口（暂时为占位实现）
"""

from fastapi import APIRouter

router = APIRouter()


@router.get("/history", summary="获取历史记录列表")
async def get_history():
    """
    获取历史记录列表
    
    TODO: 实现历史记录持久化
    """
    return {"message": "历史记录功能待实现", "records": []}


@router.post("/history", summary="保存历史记录")
async def save_history(record: dict):
    """
    保存历史记录
    
    TODO: 实现历史记录保存
    """
    return {"message": "保存成功", "id": 1}


@router.delete("/history/{record_id}", summary="删除历史记录")
async def delete_history(record_id: int):
    """
    删除历史记录
    
    TODO: 实现历史记录删除
    """
    return {"message": "删除成功"}
