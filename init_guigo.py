#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🚀 INICIALIZADOR DO G.U.I.G.O
============================
Configura e organiza o projeto G.U.I.G.O
"""

import os
import sys
import json
import shutil
from pathlib import Path
from rich.console import Console
from rich.panel import Panel

console = Console()

def criar_estrutura_diretorios():
    """Cria a estrutura de diretórios organizada"""
    console.print("[blue]📁 Criando estrutura de diretórios...[/blue]")
    
    # Estrutura proposta
    estrutura = {
        "core/": [
            "__init__.py",
            "auto_doc/",
            "monitor/",
            "utils/"
        ],
        "interfaces/": [
            "__init__.py",
            "web/",
            "cli/"
        ],
        "docs/": [
            "generated/",
            "manual/"
        ],
        "reports/": [
            "audits/",
            "analytics/"
        ],
        "tests/": [
            "unit/",
            "integration/"
        ],
        "config/": [
            "__init__.py"
        ],
        "scripts/": [],
        "rastreamento/": []  # Para continuidade
    }
    
    for diretorio, subdirs in estrutura.items():
        dir_path = Path(diretorio)
        dir_path.mkdir(parents=True, exist_ok=True)
        console.print(f"  ✅ {diretorio}")
        
        # Criar __init__.py nos diretórios que precisam
        if "__init__.py" in subdirs or diretorio in ["core/", "interfaces/", "config/"]:
            init_file = dir_path / "__init__.py"
            if not init_file.exists():
                init_file.touch()
    
    console.print("[green]✅ Estrutura de diretórios criada![/green]")

def mover_arquivos_existentes():
    """Move arquivos existentes para nova estrutura"""
    console.print("[blue]🚚 Movendo arquivos existentes...[/blue]")
    
    # Mapeamento de movimentação
    movimentacoes = {
        # Core - Auto Doc
        "core/auto_doc_system.py": "core/auto_doc/generator.py",
        "core/documentation_generator.py": "core/auto_doc/enhancer.py",
        "core/doc_formatter.py": "core/auto_doc/formatter.py",
        "core/ai_enhancer.py": "core/auto_doc/ai_enhancer.py",
        "core/analyzer.py": "core/auto_doc/analyzer.py",
        "core/code_miner.py": "core/auto_doc/miner.py",
        
        # Core - Monitor
        "monitor_gui.go.py": "core/monitor/watcher.py",
        "core/auditor_universal.py": "core/monitor/auditor.py",
        "core/file_watcher.py": "core/monitor/file_watcher.py",
        
        # Interfaces
        "web_gui.go.py": "interfaces/web/server.py",
        "gui.go_cli.py": "interfaces/cli/commander.py",
        
        # Configuração
        "update_config.json": "config/system.json",
        
        # Scripts auxiliares
        "setup_and_test_ollama.py": "scripts/setup.py",
        "teste_autenticacao.py": "scripts/test_auth.py",
        "test_guigo.py": "tests/integration/test_system.py",
        "testar_auditor.py": "tests/unit/test_auditor.py"
    }
    
    for origem, destino in movimentacoes.items():
        origem_path = Path(origem)
        destino_path = Path(destino)
        
        if origem_path.exists():
            try:
                # Criar diretório de destino se não existir
                destino_path.parent.mkdir(parents=True, exist_ok=True)
                
                # Mover arquivo
                if origem_path.is_file():
                    shutil.move(str(origem_path), str(destino_path))
                    console.print(f"  📄 {origem} → {destino}")
                elif origem_path.is_dir():
                    if destino_path.exists():
                        # Mesclar diretórios
                        for item in origem_path.iterdir():
                            shutil.move(str(item), str(destino_path / item.name))
                        # Remover diretório original
                        shutil.rmtree(str(origem_path))
                    else:
                        shutil.move(str(origem_path), str(destino_path))
                    console.print(f"  📁 {origem} → {destino}")
            except Exception as e:
                console.print(f"  ⚠️ Erro movendo {origem}: {e}")
        else:
            console.print(f"  ⚠️ {origem} não encontrado")

def criar_configuracao_padrao():
    """Cria arquivos de configuração padrão"""
    console.print("[blue]⚙️ Criando configuração padrão...[/blue]")
    
    # Configuração do sistema
    config_sistema = {
        "nome_projeto": "G.U.I.G.O",
        "descricao": "Gerador Universal Inteligente de Documentação",
        "versao": "1.0.0",
        "paths_monitorados": ["./"],
        "saida_documentos": "./docs/generated/",
        "saida_auditorias": "./reports/audits/",
        "modelo_ia": "phi3:14b",
        "intervalo_monitoramento": 30,
        "idioma": "pt-br",
        "watch_paths": ["./src", "./core", "./tests"],
        "include_extensions": [".py", ".js", ".ts", ".html", ".css", ".md", ".json", ".yaml", ".yml", ".txt"],
        "exclude_patterns": [
            "venv/*", ".venv/*", "__pycache__/*", "*.pyc",
            ".git/*", "node_modules/*", ".vscode/*",
            "auto_doc/outputs/*", "*_doc.md", "*_DOC_RICO.md"
        ]
    }
    
    config_file = Path("config/system.json")
    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(config_sistema, f, indent=2, ensure_ascii=False)
    console.print(f"  ✅ {config_file}")
    
    # Configuração de modelos IA
    config_modelos = {
        "modelos_disponiveis": [
            {
                "nome": "phi3:14b",
                "tipo": "documentacao",
                "descricao": "Modelo para documentação técnica"
            },
            {
                "nome": "llama3:8b",
                "tipo": "analise",
                "descricao": "Modelo para análise de código"
            }
        ],
        "preferencias": {
            "documentacao": "phi3:14b",
            "analise": "llama3:8b"
        }
    }
    
    modelos_file = Path("config/models.json")
    with open(modelos_file, 'w', encoding='utf-8') as f:
        json.dump(config_modelos, f, indent=2, ensure_ascii=False)
    console.print(f"  ✅ {modelos_file}")

def criar_ponto_entrada():
    """Cria ponto de entrada principal"""
    console.print("[blue]🚀 Criando ponto de entrada...[/blue]")
    
    main_content = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🚀 G.U.I.G.O - Ponto de Entrada Principal
======================================
Sistema Inteligente de Documentação e Monitoramento
"""

import sys
from pathlib import Path

# Adicionar paths ao sistema
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / "core"))
sys.path.insert(0, str(Path(__file__).parent / "interfaces"))

def main():
    """Ponto de entrada principal"""
    print("🚀 Iniciando G.U.I.G.O...")
    
    # Determinar modo de execução
    if len(sys.argv) > 1:
        modo = sys.argv[1].lower()
        if modo == "web":
            try:
                from interfaces.web.server import main as web_main
                return web_main()
            except ImportError as e:
                print(f"❌ Erro ao carregar interface web: {e}")
                return 1
        elif modo == "cli":
            try:
                from interfaces.cli.commander import main as cli_main
                return cli_main()
            except ImportError as e:
                print(f"❌ Erro ao carregar interface CLI: {e}")
                return 1
        elif modo == "monitor":
            try:
                from core.monitor.watcher import main as monitor_main
                return monitor_main()
            except ImportError as e:
                print(f"❌ Erro ao carregar monitor: {e}")
                return 1
        else:
            print(f"Modo desconhecido: {modo}")
            print("Use: web, cli, ou monitor")
            return 1
    else:
        # Modo interativo por padrão
        try:
            from interfaces.cli.commander import main as cli_main
            return cli_main()
        except ImportError as e:
            print(f"❌ Erro ao carregar interface CLI: {e}")
            return 1

if __name__ == "__main__":
    sys.exit(main())
'''
    
    main_file = Path("main.py")
    with open(main_file, 'w', encoding='utf-8') as f:
        f.write(main_content.strip())
    console.print(f"  ✅ {main_file}")

def atualizar_imports():
    """Atualiza imports nos arquivos movidos"""
    console.print("[blue]🔄 Atualizando imports...[/blue]")
    
    # Arquivos que podem precisar de atualização de imports
    arquivos_para_atualizar = [
        "interfaces/web/server.py",
        "interfaces/cli/commander.py",
        "core/monitor/watcher.py",
        "core/auto_doc/generator.py"
    ]
    
    for arquivo_path in arquivos_para_atualizar:
        path = Path(arquivo_path)
        if path.exists():
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    conteudo = f.read()
                
                # Atualizar imports (exemplo básico)
                conteudo_atualizado = conteudo.replace(
                    "from core.auto_doc_system import", 
                    "from core.auto_doc.generator import"
                )
                conteudo_atualizado = conteudo_atualizado.replace(
                    "from core.auditor_universal import", 
                    "from core.monitor.auditor import"
                )
                conteudo_atualizado = conteudo_atualizado.replace(
                    "from monitor_gui.go import", 
                    "from core.monitor.watcher import"
                )
                
                if conteudo != conteudo_atualizado:
                    with open(path, 'w', encoding='utf-8') as f:
                        f.write(conteudo_atualizado)
                    console.print(f"  🔄 {arquivo_path} (imports atualizados)")
            except Exception as e:
                console.print(f"  ⚠️ Erro atualizando {arquivo_path}: {e}")

def mostrar_instrucoes():
    """Mostra instruções de uso"""
    console.print(Panel.fit("[bold green]🎉 G.U.I.G.O CONFIGURADO COM SUCESSO![/bold green]"))
    
    instrucoes = """
📚 COMO USAR O G.U.I.G.O:

📁 ESTRUTURA ORGANIZADA:
  core/          - Núcleo do sistema
  interfaces/    - Interfaces (web, cli)
  docs/          - Documentação gerada
  reports/       - Relatórios e auditorias
  config/        - Arquivos de configuração
  tests/         - Testes automatizados

🚀 COMANDOS DISPONÍVEIS:
  python main.py           # Interface CLI interativa
  python main.py web       # Interface Web
  python main.py cli       # Interface CLI
  python main.py monitor   # Monitoramento contínuo

🔧 PRÓXIMOS PASSOS:
  1. Configure o Ollama (ollama run phi3:14b)
  2. Execute o teste: python main.py
  3. Explore a interface web: http://localhost:5000
  4. Monitore seus projetos em tempo real

📂 MONITORAMENTO AUTOMÁTICO:
  O sistema monitora mudanças em arquivos e gera:
  - Documentação automática
  - Relatórios de auditoria
  - Análises de qualidade de código

🧠 INTELIGÊNCIA ARTIFICIAL:
  Usa modelos locais via Ollama para:
  - Gerar documentação técnica
  - Analisar código
  - Sugerir melhorias
"""
    
    console.print(instrucoes)

def main():
    """Função principal de inicialização"""
    console.print(Panel.fit("[bold blue]🚀 INICIALIZANDO G.U.I.G.O[/bold blue]"))
    
    try:
        # Criar estrutura
        criar_estrutura_diretorios()
        
        # Mover arquivos existentes
        mover_arquivos_existentes()
        
        # Criar configuração
        criar_configuracao_padrao()
        
        # Criar ponto de entrada
        criar_ponto_entrada()
        
        # Atualizar imports
        atualizar_imports()
        
        # Mostrar instruções
        mostrar_instrucoes()
        
    except Exception as e:
        console.print(f"[red]❌ Erro na inicialização: {e}[/red]")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())