"""配置验证器测试"""

import pytest
from config_gen.validators import ConfigValidator


class TestConfigValidator:
    """配置验证器测试类"""
    
    def test_validate_yaml_valid(self):
        """测试有效的YAML"""
        yaml_content = """
version: "3.8"
services:
  nginx:
    image: nginx:latest
"""
        is_valid, errors = ConfigValidator.validate_yaml(yaml_content)
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validate_yaml_invalid(self):
        """测试无效的YAML"""
        yaml_content = """
version: "3.8"
services:
  nginx:
    image: nginx:latest
    invalid: [unclosed
"""
        is_valid, errors = ConfigValidator.validate_yaml(yaml_content)
        assert is_valid is False
        assert len(errors) > 0
    
    def test_validate_json_valid(self):
        """测试有效的JSON"""
        json_content = '{"version": "3.8", "services": {"nginx": {"image": "nginx:latest"}}}'
        is_valid, errors = ConfigValidator.validate_json(json_content)
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validate_json_invalid(self):
        """测试无效的JSON"""
        json_content = '{"version": "3.8", "services": {"nginx": {"image": "nginx:latest"}}'
        is_valid, errors = ConfigValidator.validate_json(json_content)
        assert is_valid is False
        assert len(errors) > 0
    
    def test_validate_docker_compose_valid(self):
        """测试有效的Docker Compose配置"""
        config = """
version: "3.8"
services:
  nginx:
    image: nginx:latest
    ports:
      - "80:80"
  redis:
    image: redis:alpine
"""
        is_valid, errors = ConfigValidator.validate_docker_compose(config)
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validate_docker_compose_missing_image(self):
        """测试缺少image的Docker Compose配置"""
        config = """
version: "3.8"
services:
  nginx:
    ports:
      - "80:80"
"""
        is_valid, errors = ConfigValidator.validate_docker_compose(config)
        assert is_valid is False
        assert len(errors) > 0
    
    def test_validate_kubernetes_valid(self):
        """测试有效的Kubernetes配置"""
        config = """
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx-deployment
spec:
  replicas: 3
  selector:
    matchLabels:
      app: nginx
  template:
    metadata:
      labels:
        app: nginx
    spec:
      containers:
      - name: nginx
        image: nginx:latest
"""
        is_valid, errors = ConfigValidator.validate_kubernetes(config)
        assert is_valid is True
        assert len(errors) == 0
    
    def test_validate_kubernetes_missing_kind(self):
        """测试缺少kind的Kubernetes配置"""
        config = """
apiVersion: apps/v1
metadata:
  name: nginx-deployment
spec:
  replicas: 3
"""
        is_valid, errors = ConfigValidator.validate_kubernetes(config)
        assert is_valid is False
        assert len(errors) > 0
    
    def test_validate_kubernetes_missing_metadata(self):
        """测试缺少metadata的Kubernetes配置"""
        config = """
apiVersion: apps/v1
kind: Deployment
spec:
  replicas: 3
"""
        is_valid, errors = ConfigValidator.validate_kubernetes(config)
        assert is_valid is False
        assert len(errors) > 0
    
    def test_validate_dispatch(self):
        """测试验证器分发"""
        # 测试docker-compose类型
        docker_compose_config = """
version: "3.8"
services:
  nginx:
    image: nginx:latest
"""
        is_valid, errors = ConfigValidator.validate("docker-compose", docker_compose_config)
        assert is_valid is True
        
        # 测试kubernetes类型
        k8s_config = """
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx-deployment
spec:
  replicas: 3
"""
        is_valid, errors = ConfigValidator.validate("kubernetes", k8s_config)
        assert is_valid is True
