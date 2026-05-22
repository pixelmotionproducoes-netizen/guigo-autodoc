#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🤖 G.U.I.G.O - CENTRO DE COMANDO
===============================

Interface de linha de comando para o AutoDoc System.
"""

import os
import sys
import subprocess
import json
import shutil
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from core.auto_doc_system import AutoDocSystem
from core.config import ConfigManager
from core.debugger import show_performance_dashboard

console = Console()

class GuigoCLI:
    def __init__(self):
        self.system = AutoDocSystem()
        self.config = ConfigManager()

    def menu_principal(self):
        os.system('cls' if os.name == 'nt' else 'clear')
        console.print(Panel.fit("🤖 [bold magenta]G.U.I.G.O - CENTRO DE COMANDO[/bold magenta]\n[dim]Documentação & Inteligência de Projetos[/dim]", border_style="magenta"))
        
        console.print("\n[1] 📂 [bold]Trilha Guiada:[/bold] Analisar novo projeto")
        console.print("[2] 💬 [bold]Chat Consciente:[/bold] Conversar com a base de dados")
        console.print("[3] 🛰️  [bold]Monitoramento:[/bold] Ativar File Watcher")
        console.print("[4] 📊 [bold]Dashboard de Performance:[/bold] Ver métricas do sistema")
        console.print("[0] 🚪 Sair")
        
        choice = Prompt.ask("\nEscolha uma opção", choices=["0", "1", "2", "3", "4"])
        
        if choice == "1":
            self.trilha_guiada()
        elif choice == "2":
            self.abrir_chat()
        elif choice == "3":
            self.ativar_monitoramento()
        elif choice == "4":
            show_performance_dashboard()
            input("\n[Pressione Enter para continuar]")
        elif choice == "0":
            sys.exit()

    def trilha_guiada(self):
        path_projeto = Prompt.ask("\n[bold cyan]📂 Qual o endereço do projeto para análise?[/bold cyan]")
        
        if not os.path.exists(path_projeto):
            console.print("[red]❌ Caminho inválido.[/red]")
            return

        if Confirm.ask(f"Iniciar escaneamento de [bold green]{path_projeto}[/bold green]?"):
            try:
                with console.status("[bold yellow]Minerando conhecimento..."):
                    self.system.process_selected_folders([path_projeto])
                
                # Criar base de conhecimento para o chat
                self._criar_base_conhecimento()
                
                console.print(f"\n✅ [bold green]Análise concluída![/bold green]")
                
                if Confirm.ask("\nDeseja entrar no Chat agora para falar sobre este projeto?"):
                    self.abrir_chat()
            except Exception as e:
                console.print(f"[red]❌ Erro durante a análise: {e}[/red]")

    def _criar_base_conhecimento(self):
        """Cria uma base de conhecimento consolidada para o chat"""
        try:
            # Caminho da base de conhecimento esperada pelo chat
            kb_path = Path("./auto_doc/knowledge_base")
            kb_path.mkdir(parents=True, exist_ok=True)
            
            # Encontrar a última sessão gerada
            outputs_path = Path("./auto_doc/outputs")
            if not outputs_path.exists():
                return
                
            # Encontrar a pasta de sessão mais recente
            session_folders = [f for f in outputs_path.iterdir() if f.is_dir() and f.name.startswith("session_")]
            if not session_folders:
                return
                
            # Pegar a mais recente (ordenar por nome que contém timestamp)
            latest_session = sorted(session_folders, key=lambda x: x.name, reverse=True)[0]
            
            # Copiar todos os arquivos .md para a base de conhecimento
            md_files = list(latest_session.glob("*.md"))
            for md_file in md_files:
                shutil.copy2(md_file, kb_path / md_file.name)
            
            console.print(f"[green]📚 Base de conhecimento criada com {len(md_files)} documentos[/green]")
        except Exception as e:
            console.print(f"[yellow]⚠️  Aviso ao criar base de conhecimento: {e}[/yellow]")

    def ativar_monitoramento(self):
        """Ativa o monitoramento de arquivos"""
        console.print(Panel("[bold green]📡 Ativando Monitoramento em Tempo Real[/bold green]\n[dim]Pressione Ctrl+C para parar[/dim]"))
        try:
            if hasattr(self.system, 'start_file_watcher'):
                self.system.start_file_watcher()
            else:
                console.print("[yellow]⚠️  Monitoramento não disponível na versão atual[/yellow]")
        except KeyboardInterrupt:
            console.print("\n[green]🛑 Monitoramento encerrado[/green]")
        except Exception as e:
            console.print(f"[red]❌ Erro no monitoramento: {e}[/red]")

    def abrir_chat(self):
        """Chama o script de chat consciente"""
        console.print(Panel("[bold yellow]Conectando ao Chat Consciente...[/bold yellow]\n[dim]Carregando base de conhecimento JSON...[/dim]"))
        
        try:
            # Verificar se o arquivo chat_contextual.py existe
            if not os.path.exists("chat_contextual.py"):
                console.print("[red]❌ Arquivo chat_contextual.py não encontrado![/red]")
                console.print("[yellow]💡 Certifique-se de que o arquivo está na pasta raiz do projeto.[/yellow]")
                return
                
            console.print("[cyan]💡 Dica: Digite 'sair' ou 'quit' para voltar ao menu principal[/cyan]")
            console.print("[dim]─" * 50 + "[/dim]")
            console.print("[yellow]Iniciando chat... (pressione Ctrl+C para retornar ao menu)[/yellow]\n")
            
            # Executar o chat_contextual.py diretamente
            # Isso permite que o chat tenha controle total do terminal
            os.system(f"{sys.executable} chat_contextual.py")
            
            console.print("\n[green]↩️  Retornando ao menu principal...[/green]")
            input("[Pressione Enter para continuar]")
            
        except KeyboardInterrupt:
            console.print("\n[yellow]↩️  Retornando ao menu principal...[/yellow]")
        except Exception as e:
            console.print(f"[red]❌ Erro ao abrir chat: {e}[/red]")
            console.print("[yellow]💡 Tente executar diretamente: python chat_contextual.py[/yellow]")

if __name__ == "__main__":
    cli = GuigoCLI()
    try:
        while True:
            cli.menu_principal()
    except KeyboardInterrupt:
        console.print("\n[magenta]Desligando G.U.I.G.O... Até logo![/magenta]")