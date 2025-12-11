from fastapi import FastAPI, HTTPException, Depends, Header
from pydantic import BaseModel
from typing import Optional, Union, List, Dict, Any

app = FastAPI(title="Simple API Service", version="1.0.0")

# 请求数据模型
class RequestData(BaseModel):
    name: str
    query: str

# 响应数据模型 - data字段支持JSON对象
class ResponseData(BaseModel):
    status: str
    message: str
    data: Optional[Dict[str, Any]] = None  # 单个JSON对象

# Token验证函数
def verify_token(authorization: Optional[str] = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization header missing")
    
    # 简单的token验证 - 检查是否以"Bearer "开头
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization format")
    
    token = authorization.replace("Bearer ", "")
    
    # 这里可以添加更复杂的token验证逻辑
    # 现在只是简单地检查token是否为空
    if not token:
        raise HTTPException(status_code=401, detail="Token is empty")
    
    # 为了演示，我们接受任何非空token
    return token

# 不需要验证的POST接口
@app.post("/api/public", response_model=ResponseData)
async def public_endpoint(request_data: RequestData):
    """不需要token验证的公共接口"""
    
    # 构建返回的单个JSON对象，使用简洁的变量名
    response_data = {
        "name": request_data.name,
        "query": request_data.query,
        "processed_name": f"processed_{request_data.name}",
        "processed_query": request_data.query.upper(),
        "timestamp": "2024-01-01T12:00:00Z",
        "endpoint": "public"
    }
    
    return ResponseData(
        status="success",
        message="Public endpoint accessed successfully",
        data=response_data  # 直接返回单个JSON对象
    )

# 需要验证的POST接口
@app.post("/api/protected", response_model=ResponseData)
async def protected_endpoint(
    request_data: RequestData, 
    token: str = Depends(verify_token)
):
    """需要token验证的受保护接口"""
    
    # 构建返回的单个JSON对象，使用简洁的变量名
    response_data = {
        "name": request_data.name,
        "query": request_data.query,
        "processed_name": f"secure_{request_data.name}",
        "processed_query": request_data.query.upper(),
        "timestamp": "2024-01-01T12:00:00Z",
        "endpoint": "protected",
        "access_level": "authenticated",
        "token_preview": token[:10] + "..."
    }
    
    return ResponseData(
        status="success",
        message=f"Protected endpoint accessed with token: {token[:10]}...",
        data=response_data  # 直接返回单个JSON对象
    )

# 健康检查接口
@app.get("/health")
async def health_check():
    """健康检查接口"""
    return {"status": "healthy", "service": "Simple API Service"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)