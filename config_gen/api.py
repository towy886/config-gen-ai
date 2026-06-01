"""FastAPI Web接口"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import os
from dotenv import load_dotenv

from config_gen.generator import ConfigGenerator, ConfigRequest, ConfigResponse
from config_gen.validators import ConfigValidator

load_dotenv()

app = FastAPI(
    title="ConfigGen AI",
    description="自然语言转配置文件生成器API",
    version="0.1.0"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化生成器
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("未找到OPENAI_API_KEY环境变量")

generator = ConfigGenerator(api_key=api_key)


class GenerateRequest(BaseModel):
    """生成请求模型"""
    description: str
    config_type: str
    language: str = "zh"


class ValidateRequest(BaseModel):
    """验证请求模型"""
    config: str
    config_type: str


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "ConfigGen AI API",
        "version": "0.1.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health():
    """健康检查"""
    return {"status": "healthy"}


@app.post("/generate", response_model=ConfigResponse)
async def generate_config(request: GenerateRequest):
    """生成配置文件
    
    Args:
        request: 生成请求
        
    Returns:
        ConfigResponse: 生成的配置和说明
    """
    valid_types = ["docker-compose", "kubernetes", "nginx", "apache", "terraform", "dockerfile"]
    
    if request.config_type not in valid_types:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的配置类型。支持的类型: {', '.join(valid_types)}"
        )
    
    try:
        config_request = ConfigRequest(
            description=request.description,
            config_type=request.config_type,
            language=request.language
        )
        response = generator.generate(config_request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/validate")
async def validate_config(request: ValidateRequest):
    """验证配置文件
    
    Args:
        request: 验证请求
        
    Returns:
        dict: 验证结果
    """
    try:
        is_valid, errors = ConfigValidator.validate(request.config_type, request.config)
        return {
            "valid": is_valid,
            "errors": errors
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/types")
async def list_types():
    """列出支持的配置类型"""
    return {
        "types": [
            {"id": "docker-compose", "name": "Docker Compose", "description": "Docker Compose配置文件"},
            {"id": "kubernetes", "name": "Kubernetes", "description": "Kubernetes YAML配置"},
            {"id": "nginx", "name": "Nginx", "description": "Nginx配置文件"},
            {"id": "apache", "name": "Apache", "description": "Apache配置文件"},
            {"id": "terraform", "name": "Terraform", "description": "Terraform配置"},
            {"id": "dockerfile", "name": "Dockerfile", "description": "Docker镜像构建文件"}
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
