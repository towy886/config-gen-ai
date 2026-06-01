"""CLI命令行工具"""

import typer
from typing import Optional
from pathlib import Path
import os
from dotenv import load_dotenv

from config_gen.generator import ConfigGenerator, ConfigRequest

app = typer.Typer()
load_dotenv()


@app.command()
def generate(
    description: str = typer.Argument(..., help="自然语言描述配置需求"),
    config_type: str = typer.Option("docker-compose", "--type", "-t", help="配置类型"),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="输出文件路径"),
    language: str = typer.Option("zh", "--language", "-l", help="语言 (zh/en)")
):
    """生成配置文件
    
    Args:
        description: 配置需求的自然语言描述
        config_type: 配置类型
        output: 输出文件路径
        language: 语言
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        typer.echo("错误: 未找到OPENAI_API_KEY环境变量")
        typer.echo("请在.env文件中设置OPENAI_API_KEY")
        raise typer.Exit(1)
    
    # 支持的配置类型
    valid_types = ["docker-compose", "kubernetes", "nginx", "apache", "terraform", "dockerfile"]
    if config_type not in valid_types:
        typer.echo(f"错误: 不支持的配置类型 '{config_type}'")
        typer.echo(f"支持的类型: {', '.join(valid_types)}")
        raise typer.Exit(1)
    
    typer.echo(f"正在生成{config_type}配置...")
    
    try:
        generator = ConfigGenerator(api_key=api_key)
        request = ConfigRequest(
            description=description,
            config_type=config_type,
            language=language
        )
        response = generator.generate(request)
        
        # 输出结果
        if output:
            output.write_text(response.config, encoding="utf-8")
            typer.echo(f"✅ 配置已保存到: {output}")
        else:
            typer.echo("\n" + "="*50)
            typer.echo("生成的配置:")
            typer.echo("="*50)
            typer.echo(response.config)
        
        if response.explanation:
            typer.echo("\n" + "="*50)
            typer.echo("说明:")
            typer.echo("="*50)
            typer.echo(response.explanation)
        
    except Exception as e:
        typer.echo(f"错误: {str(e)}")
        raise typer.Exit(1)


@app.command()
def validate(
    config_file: Path = typer.Argument(..., help="配置文件路径"),
    config_type: str = typer.Option(..., "--type", "-t", help="配置类型")
):
    """验证配置文件
    
    Args:
        config_file: 配置文件路径
        config_type: 配置类型
    """
    from config_gen.validators import ConfigValidator
    
    if not config_file.exists():
        typer.echo(f"错误: 文件不存在: {config_file}")
        raise typer.Exit(1)
    
    content = config_file.read_text(encoding="utf-8")
    
    typer.echo(f"正在验证{config_type}配置...")
    
    is_valid, errors = ConfigValidator.validate(config_type, content)
    
    if is_valid:
        typer.echo("✅ 配置验证通过")
    else:
        typer.echo("❌ 配置验证失败")
        for error in errors:
            typer.echo(f"  - {error}")
        raise typer.Exit(1)


@app.command()
def list_types():
    """列出支持的配置类型"""
    typer.echo("支持的配置类型:")
    typer.echo("  - docker-compose: Docker Compose配置")
    typer.echo("  - kubernetes: Kubernetes YAML配置")
    typer.echo("  - nginx: Nginx配置")
    typer.echo("  - apache: Apache配置")
    typer.echo("  - terraform: Terraform配置")
    typer.echo("  - dockerfile: Dockerfile")


if __name__ == "__main__":
    app()
