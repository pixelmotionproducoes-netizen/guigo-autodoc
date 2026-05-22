#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔍 DIAGNÓSTICO DO SISTEMA G.U.I.G.O
=================================
Verifica integridade e dependências do sistema
"""

import os
import sys
from pathlib import Path
import importlib.util

def verificar_arquivos_existentes():
    """Verifica quais arquivos realmente existem"""
    print("🔍 VERIFICANDO ARQUIVOS EXISTENTES")
    print("=" * 50)
    
    # Arquivos esperados
    arquivos_esperados = [
        "main.py",
        "web_gui.go.py", 
        "gui.go_cli.py",
        "monitor_gui.go.py",
        "core/__init__.py",
        "core/auto_doc_system.py",
        "core/auditor_universal.py",
        "core/documentation_generator.py",
        "core/ai_enhancer.py",
        "core/file_watcher.py",
        "core/analyzer.py",
        "core/code_miner.py",
        "core/doc_formatter.py",
        "core/config.py"
    ]
    
    arquivos_encontrados = []
    arquivos_faltantes = []
    
    for arquivo in arquivos_esperados:
        path = Path(arquivo)
        if path.exists():
            arquivos_encontrados.append(arquivo)
            print(f"  ✅ {arquivo}")
        else:
            arquivos_faltantes.append(arquivo)
            print(f"  ❌ {arquivo}")
    
    print(f"\n📊 TOTAL: {len(arquivos_encontrados)} encontrados, {len(arquivos_faltantes)} faltantes")
    return arquivos_encontrados, arquivos_faltantes

def verificar_imports():
    """Verifica se os imports estão funcionando"""
    print("\n🔍 VERIFICANDO IMPORTS")
    print("=" * 50)
    
    imports_para_testar = [
        ("core.auto_doc_system", "AutoDocSystem"),
        ("core.auditor_universal", "AuditorUniversal"),
        ("core.documentation_generator", "DocumentationGenerator"),
        ("core.ai_enhancer", "AIEnhancer"),
        ("core.file_watcher", "FileWatcher")
    ]
    
    imports_funcionando = []
    imports_falhando = []
    
    for modulo, classe in imports_para_testar:
        try:
            spec = importlib.util.find_spec(modulo)
            if spec is not None:
                module = importlib.util.module_from_spec(spec)
                sys.modules[modulo] = module
                spec.loader.exec_module(module)
                
                # Tentar acessar a classe
                if hasattr(module, classe):
                    imports_funcionando.append(modulo)
                    print(f"  ✅ {modulo}.{classe}")
                else:
                    imports_falhando.append((modulo, f"Classe {classe} não encontrada"))
                    print(f"  ⚠️ {modulo} - Classe {classe} não encontrada")
            else:
                imports_falhando.append((modulo, "Módulo não encontrado"))
                print(f"  ❌ {modulo} - Módulo não encontrado")
        except Exception as e:
            imports_falhando.append((modulo, str(e)))
            print(f"  ❌ {modulo} - Erro: {e}")
    
    return imports_funcionando, imports_falhando

def verificar_dependencias():
    """Verifica dependências do sistema"""
    print("\n🔍 VERIFICANDO DEPENDÊNCIAS")
    print("=" * 50)
    
    dependencias_necessarias = [
        "rich",
        "flask",
        "watchdog",
        "ollama"  # Se estiver usando Ollama
    ]
    
    dependencias_instaladas = []
    dependencias_faltantes = []
    
    for dep in dependencias_necessarias:
        try:
            importlib.import_module(dep)
            dependencias_instaladas.append(dep)
            print(f"  ✅ {dep}")
        except ImportError:
            dependencias_faltantes.append(dep)
            print(f"  ❌ {dep}")
    
    if dependencias_faltantes:
        print(f"\n💡 Instale as dependências faltantes com:")
        print(f"   pip install {' '.join(dependencias_faltantes)}")
    
    return dependencias_instaladas, dependencias_faltantes

def sugerir_correcoes(arquivos_faltantes, imports_falhando, deps_faltantes):
    """Sugere correções baseadas nos problemas encontrados"""
    print("\n🔧 SUGESTÕES DE CORREÇÃO")
    print("=" * 50)
    
    if arquivos_faltantes:
        print("📁 ARQUIVOS FALTANTES:")
        for arquivo in arquivos_faltantes:
            print(f"  • Criar: {arquivo}")
        
        # Sugestão de criação de arquivos básicos
        print("\n📝 CRIAR ARQUIVOS BÁSICOS:")
        arquivos_basicos = {
            "core/__init__.py": "# Arquivo de inicialização do core",
            "core/auto_doc/__init__.py": "# Arquivo de inicialização do auto_doc",
            "core/monitor/__init__.py": "# Arquivo de inicialização do monitor"
        }
        
        for arquivo, conteudo in arquivos_basicos.items():
            if arquivo in arquivos_faltantes:
                print(f"  echo '{conteudo}' > {arquivo}")
    
    if imports_falhando:
        print("\n🔧 IMPORTS FALHANDO:")
        for modulo, erro in imports_falhando:
            print(f"  • {modulo}: {erro}")
    
    if deps_faltantes:
        print("\n📦 DEPENDÊNCIAS FALTANTES:")
        print(f"  pip install {' '.join(deps_faltantes)}")

def main():
    """Função principal de diagnóstico"""
    print("🔍 DIAGNÓSTICO DO SISTEMA G.U.I.G.O")
    print("=" * 60)
    
    # Verificar arquivos
    arquivos_encontrados, arquivos_faltantes = verificar_arquivos_existentes()
    
    # Verificar imports
    imports_funcionando, imports_falhando = verificar_imports()
    
    # Verificar dependências
    deps_instaladas, deps_faltantes = verificar_dependencias()
    
    # Mostrar resumo
    print("\n📊 RESUMO DO DIAGNÓSTICO")
    print("=" * 50)
    print(f"✅ Arquivos OK: {len(arquivos_encontrados)}")
    print(f"❌ Arquivos Faltantes: {len(arquivos_faltantes)}")
    print(f"✅ Imports OK: {len(imports_funcionando)}")
    print(f"❌ Imports Falhando: {len(imports_falhando)}")
    print(f"✅ Dependências OK: {len(deps_instaladas)}")
    print(f"❌ Dependências Faltantes: {len(deps_faltantes)}")
    
    # Sugerir correções
    sugerir_correcoes(arquivos_faltantes, imports_falhando, deps_faltantes)
    
    # Status geral
    problemas_totais = len(arquivos_faltantes) + len(imports_falhando) + len(deps_faltantes)
    if problemas_totais == 0:
        print("\n🎉 TUDO CERTO! O sistema parece estar funcionando corretamente.")
    else:
        print(f"\n⚠️  {problemas_totais} PROBLEMAS IDENTIFICADOS - Veja as sugestões acima.")

if __name__ == "__main__":
    main()