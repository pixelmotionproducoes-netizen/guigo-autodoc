#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔍 VISÃO GERAL DO SISTEMA G.U.I.G.O
==================================
Análise e organização do projeto existente
"""

import os
from pathlib import Path

def analisar_estrutura_atual():
    """Analisa a estrutura atual do projeto"""
    print("🔍 ANÁLISE DA ESTRUTURA ATUAL")
    print("=" * 50)
    
    # Diretórios principais
    diretorios_principais = [
        "core/", 
        "auto_doc/",
        "auto_doc/outputs/",
        "auto_doc/knowledge_base/"
    ]
    
    print("📁 DIRETÓRIOS PRINCIPAais:")
    for diretorio in diretorios_principais:
        path = Path(diretorio)
        if path.exists():
            print(f"  ✅ {diretorio}")
        else:
            print(f"  ❌ {diretorio} (não encontrado)")
    
    # Arquivos principais
    arquivos_principais = [
        "main.py",
        "web_gui.go.py", 
        "gui.go_cli.py",
        "core/auto_doc_system.py",
        "core/auditor_universal.py"
    ]
    
    print("\n📄 ARQUIVOS PRINCIPAIS:")
    for arquivo in arquivos_principais:
        path = Path(arquivo)
        if path.exists():
            print(f"  ✅ {arquivo}")
        else:
            print(f"  ❌ {arquivo} (não encontrado)")
    
    # Componentes identificados
    print("\n🔧 COMPONENTES IDENTIFICADOS:")
    componentes = {
        "Interface Web": "web_gui.go.py",
        "Interface CLI": "gui.go_cli.py", 
        "Sistema Principal": "main.py",
        "Núcleo de Documentação": "core/auto_doc_system.py",
        "Auditor": "core/auditor_universal.py",
        "Monitor": "monitor_gui.go.py"
    }
    
    for nome, arquivo in componentes.items():
        path = Path(arquivo)
        if path.exists():
            print(f"  ✅ {nome} ({arquivo})")
        else:
            print(f"  ⚠️  {nome} ({arquivo}) - arquivo não encontrado")

def identificar_atividades_principais():
    """Identifica as duas atividades principais do sistema"""
    print("\n🎯 ATIVIDADES PRINCIPAIS IDENTIFICADAS")
    print("=" * 50)
    
    atividades = [
        {
            "nome": "Documentação Automática Inteligente",
            "descricao": "Gera documentação técnica de arquivos e projetos usando IA (Ollama/Kobold)",
            "componentes": ["core/auto_doc_system.py", "core/documentation_generator.py", "core/ai_enhancer.py"],
            "saida": "auto_doc/outputs/"
        },
        {
            "nome": "Monitoramento e Auditoria Contínua", 
            "descricao": "Monitora mudanças em arquivos/projetos e gera análises automáticas",
            "componentes": ["monitor_gui.go.py", "core/auditor_universal.py", "core/file_watcher.py"],
            "saida": "auto_doc/audit_reports/"
        }
    ]
    
    for i, atividade in enumerate(atividades, 1):
        print(f"\n{i}. {atividade['nome']}")
        print(f"   📝 {atividade['descricao']}")
        print(f"   📂 Saída: {atividade['saida']}")
        print(f"   🔧 Componentes:")
        for componente in atividade['componentes']:
            path = Path(componente)
            status = "✅" if path.exists() else "❌"
            print(f"      {status} {componente}")

def sugerir_organizacao():
    """Sugere uma organização mais clara para o projeto"""
    print("\n🏗️ SUGESTÃO DE ORGANIZAÇÃO")
    print("=" * 50)
    
    estrutura_proposta = """
guigo_autodoc/
├── core/                    # Núcleo do sistema
│   ├── __init__.py
│   ├── auto_doc/           # Sistema de documentação
│   │   ├── __init__.py
│   │   ├── generator.py    # Geração de documentação
│   │   ├── enhancer.py     # Aprimoramento com IA
│   │   └── formatter.py    # Formatação de documentos
│   ├── monitor/            # Monitoramento
│   │   ├── __init__.py
│   │   ├── watcher.py      # Observador de arquivos
│   │   └── auditor.py      # Auditoria automática
│   └── utils/              # Utilitários gerais
│       ├── __init__.py
│       ├── config.py       # Configuração do sistema
│       └── helpers.py      # Funções auxiliares
├── interfaces/             # Interfaces do usuário
│   ├── __init__.py
│   ├── web/                # Interface web
│   │   ├── __init__.py
│   │   ├── server.py       # Servidor Flask
│   │   └── templates/      # Templates HTML
│   └── cli/                # Interface de linha de comando
│       ├── __init__.py
│       └── commander.py    # Comandos CLI
├── docs/                   # Documentação do projeto
│   ├── generated/          # Documentação gerada automaticamente
│   └── manual/             # Documentação manual
├── reports/                # Relatórios de auditoria
│   ├── audits/             # Auditorias automáticas
│   └── analytics/          # Análises do sistema
├── tests/                  # Testes automatizados
│   ├── unit/               # Testes unitários
│   └── integration/        # Testes de integração
├── config/                 # Arquivos de configuração
│   ├── system.json         # Configuração do sistema
│   └── models.json         # Configuração dos modelos IA
├── scripts/                # Scripts auxiliares
│   ├── setup.py            # Configuração inicial
│   └── migrate.py          # Migração de dados
└── main.py                 # Ponto de entrada principal
"""
    
    print(estrutura_proposta)

if __name__ == "__main__":
    analisar_estrutura_atual()
    identificar_atividades_principais()
    sugerir_organizacao()