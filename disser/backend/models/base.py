from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class BaseResponse(BaseModel):
    """Базовый класс для ответов API"""
    success: bool = True
    message: Optional[str] = None
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())


class ErrorResponse(BaseModel):
    """Ответ с ошибкой"""
    success: bool = False
    error: str
    code: Optional[str] = None
    details: Optional[Dict[str, Any]] = None


class PaginationInfo(BaseModel):
    """Информация о пагинации"""
    page: int = 1
    limit: int = 50
    total: int = 0
    pages: int = 0
