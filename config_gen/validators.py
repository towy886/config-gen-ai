"""配置验证模块"""

import yaml
import json
from typing import Dict, List, Tuple
from pathlib import Path


class ConfigValidator:
    """配置文件验证器"""
    
    @staticmethod
    def validate_yaml(content: str) -> Tuple[bool, List[str]]:
        """验证YAML格式
        
        Args:
            content: YAML内容
            
        Returns:
            tuple: (是否有效, 错误列表)
        """
        errors = []
        try:
            yaml.safe_load(content)
            return True, errors
        except yaml.YAMLError as e:
            errors.append(f"YAML解析错误: {str(e)}")
            return False, errors
    
    @staticmethod
    def validate_json(content: str) -> Tuple[bool, List[str]]:
        """验证JSON格式
        
        Args:
            content: JSON内容
            
        Returns:
            tuple: (是否有效, 错误列表)
        """
        errors = []
        try:
            json.loads(content)
            return True, errors
        except json.JSONDecodeError as e:
            errors.append(f"JSON解析错误: {str(e)}")
            return False, errors
    
    @staticmethod
    def validate_docker_compose(content: str) -> Tuple[bool, List[str]]:
        """验证Docker Compose配置
        
        Args:
            content: 配置内容
            
        Returns:
            tuple: (是否有效, 错误列表)
        """
        is_valid, yaml_errors = ConfigValidator.validate_yaml(content)
        if not is_valid:
            return False, yaml_errors
        
        errors = []
        try:
            data = yaml.safe_load(content)
            
            if not isinstance(data, dict):
                errors.append("配置必须是字典格式")
                return False, errors
            
            if "version" not in data and "services" not in data:
                errors.append("Docker Compose配置必须包含version或services字段")
            
            if "services" in data:
                if not isinstance(data["services"], dict):
                    errors.append("services必须是字典格式")
                else:
                    for service_name, service_config in data["services"].items():
                        if not isinstance(service_config, dict):
                            errors.append(f"服务'{service_name}'的配置必须是字典格式")
                        elif "image" not in service_config and "build" not in service_config:
                            errors.append(f"服务'{service_name}'必须包含image或build字段")
            
        except Exception as e:
            errors.append(f"验证错误: {str(e)}")
            return False, errors
        
        return len(errors) == 0, errors
    
    @staticmethod
    def validate_kubernetes(content: str) -> Tuple[bool, List[str]]:
        """验证Kubernetes配置
        
        Args:
            content: 配置内容
            
        Returns:
            tuple: (是否有效, 错误列表)
        """
        is_valid, yaml_errors = ConfigValidator.validate_yaml(content)
        if not is_valid:
            return False, yaml_errors
        
        errors = []
        try:
            data = yaml.safe_load(content)
            
            if not isinstance(data, dict):
                errors.append("配置必须是字典格式")
                return False, errors
            
            if "kind" not in data:
                errors.append("Kubernetes配置必须包含kind字段")
            
            if "metadata" not in data:
                errors.append("Kubernetes配置必须包含metadata字段")
            
            if "apiVersion" not in data:
                errors.append("Kubernetes配置必须包含apiVersion字段")
            
        except Exception as e:
            errors.append(f"验证错误: {str(e)}")
            return False, errors
        
        return len(errors) == 0, errors
    
    @staticmethod
    def validate(config_type: str, content: str) -> Tuple[bool, List[str]]:
        """根据配置类型验证
        
        Args:
            config_type: 配置类型
            content: 配置内容
            
        Returns:
            tuple: (是否有效, 错误列表)
        """
        validators = {
            "docker-compose": ConfigValidator.validate_docker_compose,
            "kubernetes": ConfigValidator.validate_kubernetes,
            "nginx": lambda c: (True, []),  # Nginx验证需要更复杂的解析器
            "apache": lambda c: (True, []),  # Apache验证需要更复杂的解析器
            "terraform": ConfigValidator.validate_yaml,  # Terraform使用HCL，这里简化处理
            "dockerfile": lambda c: (True, []),  # Dockerfile验证需要更复杂的解析器
        }
        
        validator = validators.get(config_type, ConfigValidator.validate_yaml)
        return validator(content)
