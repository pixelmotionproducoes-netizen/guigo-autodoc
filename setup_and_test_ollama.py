#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔧 CONFIGURAÇÃO E TESTE DO OLLAMA
================================
Script para configurar e testar a integração com Ollama
"""

import subprocess
import sys
import os
import json
import re
from pathlib import Path
from rich.console import Console
from rich.panel import Panel

console = Console()

def install_ollama_package():
    """Instala o pacote ollama para Python"""
    console.print("🔧 Instalando pacote ollama...", style="blue")
    
    try:
        # Tentar instalar ollama
        result = subprocess.run([
            sys.executable, '-m', 'pip', 'install', 'ollama'
        ], capture_output=True, text=True, timeout=120)
        
        if result.returncode == 0:
            console.print("✅ Pacote ollama instalado com sucesso!", style="green")
            return True
        else:
            console.print(f"❌ Erro na instalação: {result.stderr}", style="red")
            return False
            
    except Exception as e:
        console.print(f"❌ Erro ao instalar ollama: {e}", style="red")
        return False

def test_ollama_import():
    """Testa se é possível importar ollama"""
    console.print("\n🔍 Testando importação do ollama...", style="blue")
    
    try:
        import ollama
        console.print("✅ Biblioteca ollama importada com sucesso!", style="green")
        return True
    except ImportError:
        console.print("❌ Não foi possível importar ollama", style="red")
        return False
    except Exception as e:
        console.print(f"❌ Erro ao importar: {e}", style="red")
        return False

def test_ollama_service():
    """Testa se o serviço Ollama está rodando"""
    console.print("\n🔌 Testando serviço Ollama...", style="blue")
    
    try:
        import requests
        
        # Testar conexão com localhost
        response = requests.get('http://localhost:11434/api/tags', timeout=10)
        
        if response.status_code == 200:
            console.print("✅ Serviço Ollama está rodando!", style="green")
            return True
        else:
            console.print(f"❌ Serviço respondeu com status: {response.status_code}", style="red")
            return False
            
    except requests.exceptions.ConnectionError:
        console.print("❌ Serviço Ollama não está acessível", style="red")
        console.print("💡 Inicie o serviço Ollama com: ollama serve", style="yellow")
        return False
    except Exception as e:
        console.print(f"❌ Erro ao conectar: {e}", style="red")
        return False

def extract_model_names(models_response):
    """Extrai nomes de modelos da resposta do Ollama"""
    model_names = []
    
    try:
        # Verificar se é uma lista de modelos
        if isinstance(models_response, list):
            models = models_response
        elif isinstance(models_response, dict) and 'models' in models_response:
            models = models_response['models']
        else:
            models = []
        
        # Extrair nomes dos modelos
        for model in models:
            if isinstance(model, dict):
                # Tentar diferentes chaves para o nome do modelo
                name = (model.get('name') or 
                       model.get('model') or 
                       str(model))
                model_names.append(name)
            elif hasattr(model, 'model'):  # Objeto Model do Ollama
                model_names.append(model.model)
            else:
                # Converter para string e extrair nome com regex
                model_str = str(model)
                # Procurar padrão "model='nome:tag'"
                match = re.search(r"model='([^']+)'", model_str)
                if match:
                    model_names.append(match.group(1))
                else:
                    model_names.append(model_str)
        
        return model_names
        
    except Exception as e:
        console.print(f"⚠️ Erro ao extrair nomes: {e}", style="yellow")
        return []

def check_phi4_model():
    """Verifica se o modelo phi4:14b está disponível"""
    console.print("\n🔍 Verificando modelo phi4:14b...", style="blue")
    
    try:
        import ollama
        
        models_response = ollama.list()
        
        # Extrair nomes dos modelos corretamente
        model_names = extract_model_names(models_response)
        
        phi4_models = [name for name in model_names if 'phi4' in name]
        
        if phi4_models:
            console.print(f"✅ Modelo phi4 encontrado: {phi4_models[0]}", style="green")
            return True
        else:
            console.print("⚠️ Modelo phi4 não encontrado", style="yellow")
            console.print(f"📊 Modelos disponíveis: {model_names}")
            
            # Verificar se phi3:14b está disponível como alternativa
            phi3_models = [name for name in model_names if 'phi3' in name and '14b' in name]
            if phi3_models:
                console.print(f"💡 Usando phi3:14b como alternativa: {phi3_models[0]}", style="yellow")
                return True
            
            return False
            
    except Exception as e:
        console.print(f"❌ Erro ao verificar modelos: {e}", style="red")
        import traceback
        traceback.print_exc()
        return False

def download_phi4_model():
    """Baixa o modelo phi4:14b se não estiver disponível"""
    console.print("\n📥 Baixando modelo phi4:14b...", style="blue")
    
    try:
        import ollama
        
        console.print("🔄 Iniciando download do phi4:14b (pode levar alguns minutos)...")
        response = ollama.pull('phi4:14b')
        console.print("✅ Modelo phi4:14b baixado com sucesso!", style="green")
        return True
        
    except Exception as e:
        console.print(f"❌ Erro ao baixar modelo: {e}", style="red")
        return False

def test_simple_generation():
    """Testa uma geração simples com o modelo"""
    console.print("\n🧪 Testando geração com modelo...", style="blue")
    
    try:
        import ollama
        
        # Primeiro, verificar modelos disponíveis
        try:
            models_response = ollama.list()
            model_names = extract_model_names(models_response)
            console.print(f"📊 Modelos disponíveis para teste: {model_names}")
            
        except Exception as e:
            console.print(f"⚠️ Erro ao listar modelos para teste: {e}", style="yellow")
            model_names = ['phi4:14b', 'phi3:14b']  # Tentativa padrão
        
        # Tentar modelos na ordem de preferência
        models_to_try = [name for name in model_names if 'phi4' in name or 'phi3' in name]
        if not models_to_try:
            models_to_try = ['phi4:14b', 'phi3:14b']
        
        model_to_use = None
        for model_name in models_to_try:
            try:
                console.print(f"🔄 Testando modelo: {model_name}")
                response = ollama.generate(
                    model=model_name,
                    prompt="Explique em português o que é documentação de código em 1 linha.",
                    options={
                        "temperature": 0.7,
                        "max_tokens": 50
                    }
                )
                
                if 'response' in response:
                    model_to_use = model_name
                    break
                else:
                    console.print(f"⚠️ Modelo {model_name} não retornou resposta esperada", style="yellow")
                    
            except Exception as e:
                console.print(f"⚠️ Modelo {model_name} falhou: {str(e)[:100]}...", style="yellow")
                continue
        
        if not model_to_use:
            console.print("❌ Nenhum modelo compatível funcionou", style="red")
            return False
        
        console.print(f"✅ Geração bem-sucedida com {model_to_use}!", style="green")
        console.print(f"📝 Resposta: {response['response'].strip()}", style="dim")
        return True
            
    except Exception as e:
        console.print(f"❌ Erro na geração: {e}", style="red")
        import traceback
        traceback.print_exc()
        return False

def update_config_file():
    """Atualiza o arquivo de configuração para usar Ollama"""
    console.print("\n⚙️ Atualizando configuração...", style="blue")
    
    config_content = '''{
  "project_name": "G.U.I.G.O Auto Doc",
  "project_description": "Sistema de Documentação Automática com IA",
  "watch_paths": ["./core", "./"],
  "include_extensions": [".py", ".json", ".md"],
  "exclude_patterns": [
    "venv/*", ".venv/*", "__pycache__/*", "*.pyc", ".git/*",
    "auto_doc/outputs/*", "auto_doc/knowledge_base/*",
    "info_execucao.json", "relatorio_*.json"
  ],
  "output_path": "./auto_doc/outputs",
  "output_settings": {
    "base_path": "./auto_doc/outputs",
    "versioned": true,
    "max_versions": 5
  },
  "ai_settings": {
    "ollama_enabled": true,
    "kobold_enabled": false,
    "ollama_url": "http://localhost:11434/api/generate",
    "ollama_model": "phi4:14b"
  }
}'''
    
    try:
        with open('config.json', 'w', encoding='utf-8') as f:
            f.write(config_content)
        console.print("✅ Arquivo config.json atualizado!", style="green")
        return True
    except Exception as e:
        console.print(f"❌ Erro ao atualizar configuração: {e}", style="red")
        return False

def main():
    """Função principal"""
    console.print(Panel("[bold magenta]🔧 CONFIGURAÇÃO E TESTE DO OLLAMA[/bold magenta]"))
    
    # Etapa 1: Instalar pacote
    if not test_ollama_import():
        if not install_ollama_package():
            console.print("\n[bold red]❌ FALHA NA INSTALAÇÃO[/bold red]")
            return
        else:
            # Recarregar módulo após instalação
            try:
                import importlib
                import sys
                if 'ollama' in sys.modules:
                    importlib.reload(sys.modules['ollama'])
            except:
                pass
    
    # Etapa 2: Testar importação novamente
    if not test_ollama_import():
        console.print("\n[bold red]❌ FALHA NA IMPORTAÇÃO[/bold red]")
        return
    
    # Etapa 3: Testar serviço
    if not test_ollama_service():
        console.print("\n[bold red]❌ SERVIÇO OLLAMA NÃO ESTÁ RODANDO[/bold red]")
        console.print("[yellow]💡 Inicie o serviço Ollama em outro terminal:[/yellow]")
        console.print("   ollama serve")
        console.print("\n[yellow]Ou inicie como serviço do Windows:[/yellow]")
        console.print("   sc start ollama")
        return
    
    # Etapa 4: Verificar modelo
    has_phi4 = check_phi4_model()
    
    # Etapa 5: Baixar modelo se necessário
    if not has_phi4:
        console.print("\n[yellow]💡 Modelo phi4 não encontrado, tentando baixar...[/yellow]")
        if not download_phi4_model():
            console.print("[yellow]⚠️ Não foi possível baixar phi4, continuando...[/yellow]")
    
    # Etapa 6: Testar geração
    if not test_simple_generation():
        console.print("\n[bold red]❌ FALHA NO TESTE DE GERAÇÃO[/bold red]")
        return
    
    # Etapa 7: Atualizar configuração
    if not update_config_file():
        console.print("\n[bold red]❌ FALHA AO ATUALIZAR CONFIGURAÇÃO[/bold red]")
        return
    
    # Resultado final
    console.print("\n" + "=" * 60)
    console.print("[bold green]🎉 CONFIGURAÇÃO CONCLUÍDA COM SUCESSO![/bold green]")
    console.print("[green]O sistema está pronto para usar Ollama![/green]")
    
    console.print("\n[bold cyan]🚀 PRÓXIMOS PASSOS:[/bold cyan]")
    console.print("1. Teste o sistema enhanced: python test_enhanced_debug.py")
    console.print("2. Use o CLI: python app_cli.py")
    console.print("3. Ou processe projetos diretamente")
    
    console.print("\n" + "=" * 60)

if __name__ == "__main__":
    main()