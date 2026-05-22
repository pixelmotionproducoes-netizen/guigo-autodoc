#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔧 REPARADOR DO SISTEMA G.U.I.G.O
===============================
Repara problemas identificados no diagnóstico
"""

import os
import sys
import json
import shutil
from pathlib import Path
from rich.console import Console
from rich.panel import Panel

console = Console()

def criar_estrutura_basica():
    """Cria estrutura básica de diretórios"""
    console.print("[blue]📁 Criando estrutura básica...[/blue]")
    
    diretorios = [
        "core/",
        "core/auto_doc/",
        "core/monitor/",
        "core/utils/",
        "interfaces/",
        "interfaces/web/",
        "interfaces/cli/",
        "docs/",
        "docs/generated/",
        "docs/manual/",
        "reports/",
        "reports/audits/",
        "reports/analytics/",
        "config/",
        "tests/",
        "tests/unit/",
        "tests/integration/"
    ]
    
    for diretorio in diretorios:
        dir_path = Path(diretorio)
        dir_path.mkdir(parents=True, exist_ok=True)
        console.print(f"  ✅ {diretorio}")

def criar_arquivos_iniciais():
    """Cria arquivos iniciais básicos"""
    console.print("[blue]📄 Criando arquivos iniciais...[/blue]")
    
    arquivos_basicos = {
        "core/__init__.py": "# Core package initialization",
        "core/auto_doc/__init__.py": "# Auto documentation package",
        "core/monitor/__init__.py": "# Monitor package",
        "core/utils/__init__.py": "# Utilities package",
        "interfaces/__init__.py": "# Interfaces package",
        "interfaces/web/__init__.py": "# Web interface package",
        "interfaces/cli/__init__.py": "# CLI interface package",
        "config/__init__.py": "# Configuration package"
    }
    
    for arquivo, conteudo in arquivos_basicos.items():
        arquivo_path = Path(arquivo)
        if not arquivo_path.exists():
            with open(arquivo_path, 'w', encoding='utf-8') as f:
                f.write(conteudo)
            console.print(f"  ✅ {arquivo}")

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
        "idioma": "pt-br"
    }
    
    config_file = Path("config/system.json")
    if not config_file.exists():
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(config_sistema, f, indent=2, ensure_ascii=False)
        console.print(f"  ✅ {config_file}")
    
    # Configuração de modelos
    config_modelos = {
        "modelos_disponiveis": [
            {
                "nome": "phi3:14b",
                "tipo": "documentacao",
                "descricao": "Modelo para documentação técnica"
            }
        ],
        "preferencias": {
            "documentacao": "phi3:14b"
        }
    }
    
    modelos_file = Path("config/models.json")
    if not modelos_file.exists():
        with open(modelos_file, 'w', encoding='utf-8') as f:
            json.dump(config_modelos, f, indent=2, ensure_ascii=False)
        console.print(f"  ✅ {modelos_file}")

def verificar_e_reparar_imports():
    """Verifica e tenta reparar problemas de imports"""
    console.print("[blue]🔄 Verificando e reparando imports...[/blue]")
    
    # Verificar se os módulos principais existem
    modulos_principais = [
        "core/auto_doc_system.py",
        "core/auditor_universal.py",
        "core/documentation_generator.py",
        "core/ai_enhancer.py"
    ]
    
    for modulo in modulos_principais:
        modulo_path = Path(modulo)
        if not modulo_path.exists():
            # Criar versão básica do módulo
            conteudo_basico = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
{modulo} - Módulo básico
"""

class {modulo.split("/")[-1].replace(".py", "").title().replace("_", "")}:
    """Classe básica para {modulo}"""
    
    def __init__(self):
        pass

if __name__ == "__main__":
    print("{modulo} funcionando!")
'''
            
            with open(modulo_path, 'w', encoding='utf-8') as f:
                f.write(conteudo_basico.strip())
            console.print(f"  ✅ {modulo} (criado)")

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

def main():
    """Ponto de entrada principal"""
    print("🚀 Iniciando G.U.I.G.O...")
    print("💡 Use --help para ver as opções disponíveis")
    
    if len(sys.argv) > 1:
        comando = sys.argv[1]
        if comando == "--help":
            print("\\nComandos disponíveis:")
            print("  python main.py           # Interface interativa")
            print("  python main.py web       # Interface web")
            print("  python main.py cli       # Interface CLI")
            print("  python main.py monitor   # Monitor contínuo")
            return 0
    
    # Interface interativa por padrão
    try:
        from gui.go_cli import GUIGOCLI
        cli = GUIGOCLI()
        return cli.executar()
    except ImportError as e:
        print(f"❌ Erro ao carregar interface: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
'''
    
    main_file = Path("main.py")
    if not main_file.exists():
        with open(main_file, 'w', encoding='utf-8') as f:
            f.write(main_content.strip())
        console.print(f"  ✅ {main_file}")

def mostrar_status_final():
    """Mostra status final após reparos"""
    console.print(Panel.fit("[bold green]🔧 REPARAÇÃO CONCLUÍDA![/bold green]"))
    
    print("✅ Estrutura básica criada")
    print("✅ Arquivos iniciais criados")
    print("✅ Configuração padrão criada")
    print("✅ Ponto de entrada criado")
    
    print("\\n🚀 PRÓXIMOS PASSOS:")
    print("  1. Execute: python diagnosticar_guigo.py")
    print("  2. Se necessário, instale dependências faltantes")
    print("  3. Execute: python main.py")

def main():
    """Função principal de reparação"""
    console.print(Panel.fit("[bold blue]🔧 REPARANDO SISTEMA G.U.I.G.O[/bold blue]"))
    
    try:
        # Criar estrutura básica
        criar_estrutura_basica()
        
        # Criar arquivos iniciais
        criar_arquivos_iniciais()
        
        # Criar configuração padrão
        criar_configuracao_padrao()
        
        # Verificar e reparar imports
        verificar_e_reparar_imports()
        
        # Criar ponto de entrada
        criar_ponto_entrada()
        
        # Mostrar status final
        mostrar_status_final()
        
    except Exception as e:
        console.print(f"[red]❌ Erro na reparação: {e}[/red]")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())