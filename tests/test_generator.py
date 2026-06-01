"""配置生成器测试"""

import pytest
from unittest.mock import Mock, patch
from config_gen.generator import ConfigGenerator, ConfigRequest, ConfigResponse


class TestConfigRequest:
    """配置请求测试类"""
    
    def test_config_request_creation(self):
        """测试配置请求创建"""
        request = ConfigRequest(
            description="一个nginx配置",
            config_type="nginx",
            language="zh"
        )
        assert request.description == "一个nginx配置"
        assert request.config_type == "nginx"
        assert request.language == "zh"
    
    def test_config_request_default_language(self):
        """测试配置请求默认语言"""
        request = ConfigRequest(
            description="nginx config",
            config_type="nginx"
        )
        assert request.language == "zh"


class TestConfigResponse:
    """配置响应测试类"""
    
    def test_config_response_creation(self):
        """测试配置响应创建"""
        response = ConfigResponse(
            config="server { listen 80; }",
            config_type="nginx",
            explanation="这是一个nginx配置"
        )
        assert response.config == "server { listen 80; }"
        assert response.config_type == "nginx"
        assert response.explanation == "这是一个nginx配置"


class TestConfigGenerator:
    """配置生成器测试类"""
    
    def test_generator_initialization(self):
        """测试生成器初始化"""
        generator = ConfigGenerator(api_key="test_key")
        assert generator.client is not None
    
    def test_build_prompt_zh(self):
        """测试构建中文提示词"""
        generator = ConfigGenerator(api_key="test_key")
        request = ConfigRequest(
            description="一个nginx配置",
            config_type="nginx",
            language="zh"
        )
        prompt = generator._build_prompt(request)
        assert "nginx配置" in prompt
        assert "一个nginx配置" in prompt
    
    def test_build_prompt_en(self):
        """测试构建英文提示词"""
        generator = ConfigGenerator(api_key="test_key")
        request = ConfigRequest(
            description="nginx config",
            config_type="nginx",
            language="en"
        )
        prompt = generator._build_prompt(request)
        assert "nginx config" in prompt
        assert "Explanation:" in prompt
    
    def test_parse_response_with_explanation_zh(self):
        """测试解析带中文说明的响应"""
        generator = ConfigGenerator(api_key="test_key")
        content = """
server {
    listen 80;
}

说明：这是一个简单的nginx配置
"""
        config, explanation = generator._parse_response(content)
        assert "server {" in config
        assert explanation == "这是一个简单的nginx配置"
    
    def test_parse_response_with_explanation_en(self):
        """测试解析带英文说明的响应"""
        generator = ConfigGenerator(api_key="test_key")
        content = """
server {
    listen 80;
}

Explanation: This is a simple nginx configuration
"""
        config, explanation = generator._parse_response(content)
        assert "server {" in config
        assert explanation == "This is a simple nginx configuration"
    
    def test_parse_response_without_explanation(self):
        """测试解析不带说明的响应"""
        generator = ConfigGenerator(api_key="test_key")
        content = "server { listen 80; }"
        config, explanation = generator._parse_response(content)
        assert config == "server { listen 80; }"
        assert explanation == ""
    
    @patch('config_gen.generator.openai.OpenAI')
    def test_generate_mock(self, mock_openai):
        """测试生成配置（模拟）"""
        # 模拟OpenAI响应
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = """
version: "3.8"
services:
  nginx:
    image: nginx:latest

说明：这是一个docker compose配置
"""
        mock_client = Mock()
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client
        
        generator = ConfigGenerator(api_key="test_key")
        request = ConfigRequest(
            description="一个nginx的docker compose配置",
            config_type="docker-compose",
            language="zh"
        )
        
        response = generator.generate(request)
        
        assert response.config_type == "docker-compose"
        assert "version:" in response.config
        assert response.explanation == "这是一个docker compose配置"
