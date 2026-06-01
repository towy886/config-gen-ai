"""配置文件生成器核心模块"""

from typing import Dict, Optional
import openai
from pydantic import BaseModel


class ConfigRequest(BaseModel):
    """配置生成请求"""
    description: str
    config_type: str  # docker-compose, kubernetes, nginx, apache, terraform, dockerfile
    language: str = "zh"  # zh or en


class ConfigResponse(BaseModel):
    """配置生成响应"""
    config: str
    config_type: str
    explanation: str


class ConfigGenerator:
    """配置文件生成器"""
    
    def __init__(self, api_key: str):
        """初始化生成器
        
        Args:
            api_key: OpenAI API密钥
        """
        self.client = openai.OpenAI(api_key=api_key)
    
    def generate(self, request: ConfigRequest) -> ConfigResponse:
        """生成配置文件
        
        Args:
            request: 配置生成请求
            
        Returns:
            ConfigResponse: 生成的配置和说明
        """
        prompt = self._build_prompt(request)
        
        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[
                {
                    "role": "system",
                    "content": "你是一个专业的配置文件生成助手。根据用户的自然语言描述，生成准确、规范的配置文件。"
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.3,
        )
        
        content = response.choices[0].message.content
        
        # 解析响应，分离配置和说明
        config, explanation = self._parse_response(content)
        
        return ConfigResponse(
            config=config,
            config_type=request.config_type,
            explanation=explanation
        )
    
    def _build_prompt(self, request: ConfigRequest) -> str:
        """构建提示词
        
        Args:
            request: 配置生成请求
            
        Returns:
            str: 完整的提示词
        """
        config_type_map = {
            "docker-compose": "Docker Compose",
            "kubernetes": "Kubernetes YAML",
            "nginx": "Nginx配置",
            "apache": "Apache配置",
            "terraform": "Terraform配置",
            "dockerfile": "Dockerfile"
        }
        
        config_name = config_type_map.get(request.config_type, request.config_type)
        
        if request.language == "zh":
            prompt = f"""请根据以下描述生成一个{config_name}配置文件：

描述：{request.description}

要求：
1. 生成完整、可用的配置文件
2. 遵循最佳实践和安全规范
3. 添加必要的注释说明
4. 配置应该是生产级别的

请先输出配置文件内容，然后换行，最后用"说明："开头提供配置说明。"""
        else:
            prompt = f"""Generate a {config_name} configuration file based on the following description:

Description: {request.description}

Requirements:
1. Generate a complete, usable configuration file
2. Follow best practices and security standards
3. Add necessary comments
4. Configuration should be production-ready

Please output the configuration file content first, then a new line, and finally start with "Explanation:" to provide the configuration explanation."""
        
        return prompt
    
    def _parse_response(self, content: str) -> tuple[str, str]:
        """解析响应内容
        
        Args:
            content: AI响应内容
            
        Returns:
            tuple: (配置内容, 说明)
        """
        if "说明：" in content:
            parts = content.split("说明：", 1)
            config = parts[0].strip()
            explanation = parts[1].strip() if len(parts) > 1 else ""
        elif "Explanation:" in content:
            parts = content.split("Explanation:", 1)
            config = parts[0].strip()
            explanation = parts[1].strip() if len(parts) > 1 else ""
        else:
            config = content.strip()
            explanation = ""
        
        return config, explanation
