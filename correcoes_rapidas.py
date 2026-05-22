#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🚑 CORREÇÕES RÁPIDAS PARA G.U.I.G.O
"""

import subprocess
import os
from pathlib import Path

def instalar_dependencias():
    """Instala dependências faltantes"""
    print("📦 Instalando dependências...")
    subprocess.run(["pip", "install", "watchdog", "pyyaml", "ollama"])
    print("✅ Dependências instaladas")

def criar_configuracao():
    """Cria arquivo de configuração padrão"""
    config_content = """# Configuração G.U.I.G.O
watch_paths:
  - "."
output_dir: "./auto_doc/outputs"
model_name: "llama3.2:3b"
"""
    
    config_path = Path("config.yaml")
    if not config_path.exists():
        config_path.write_text(config_content)
        print(f"✅ Configuração criada: {config_path}")
    else:
        print(f"📁 Configuração já existe: {config_path}")

def verificar_modelo_ollama():
    """Verifica e instala modelo Ollama"""
    print("🤖 Verificando modelos Ollama...")
    try:
        result = subprocess.run(["ollama", "list"], capture_output=True, text=True)
        if "llama3.2" in result.stdout or "llama3.1" in result.stdout:
            print("✅ Modelo Ollama encontrado")
        else:
            print("⚠️  Nenhum modelo encontrado. Instalando...")
            subprocess.run(["ollama", "pull", "llama3.2:3b"])
    except FileNotFoundError:
        print("❌ Ollama não está instalado")
        print("📥 Baixe em: https://ollama.com/download")

def criar_estrutura_pastas():
    """Cria estrutura de pastas necessária"""
    pastas = [
        "auto_doc/outputs",
        "auto_doc/knowledge_base",
        "auto_doc/audit_reports",
        "core"
    ]
    
    for pasta in pastas:
        Path(pasta).mkdir(parents=True, exist_ok=True)
        print(f"📁 Criada: {pasta}")

def main():
    print("🚑 APLICANDO CORREÇÕES RÁPIDAS")
    print("=" * 50)
    
    criar_estrutura_pastas()
    criar_configuracao()
    verificar_modelo_ollama()
    instalar_dependencias()
    
    print("\n✅ Correções aplicadas com sucesso!")
    print("\nPróximos passos:")
    print("1. Execute: python main.py")
    print("2. Escolha opção 1 para documentar")
    print("3. Use pasta padrão (.) para projeto")

if __name__ == "__main__":
    main()