#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🎮 AUTO DOC AUDIT EXTERNO - Auditor Universal
============================================
Auditoria e documentação de projetos externos

🏥 AUDITOR EXTERNO:
• Analisa projetos de outras pastas
• Documenta sistemas de terceiros
• Auditoria médica de código alheio
• Tudo automático - sem digitação complexa

COMANDOS:
• Use ↑/↓ para mover
• ENTER para selecionar
• ESC ou 'q' para sair
"""

import sys
import os
from pathlib import Path

try:
    import keyboard
    TEM_KEYBOARD = True
except ImportError:
    TEM_KEYBOARD = False
    print("⚠️  Instale: pip install keyboard")

from rich.console import Console
from rich.panel import Panel

console = Console()

class MenuNavegavel:
    def __init__(self):
        self.opcoes = [
            "🏥 Auditoria Médica Externa",         # Auditoria completa de projeto externo
            "📚 Documentação Técnica Externa",     # Documentação de projeto externo
            "🔍 Auditoria de Arquivo Externo",     # Auditoria de arquivo específico
            "💬 Chat Consultor Especialista",      # Consulta com IA especializada
            "📋 Relatório Técnico Externo",        # Relatório detalhado
            "📊 Status do Sistema",                # Status atual
            "🚪 Sair"                             # Sair do sistema
        ]
        self.selecionado = 0
        self.pasta_trabalho = str(Path.cwd())  # Pasta onde o AutoDoc está instalado
    
    def mostrar_menu(self):
        """Mostra menu com seleção atual"""
        console.clear()
        console.print(Panel.fit("[bold yellow]🏥 AUTO DOC AUDIT EXTERNO - Auditor Universal[/bold yellow]", border_style="blue"))
        console.print("[cyan]📍 AutoDoc Audit - Auditoria e Documentação Externa[/cyan]")
        console.print("[green]✨ Sistema externo - analisamos projetos de terceiros![/green]")
        console.print("[cyan]Use ↑/↓ para mover e ENTER para selecionar[/cyan]")
        console.print("[cyan]ESC ou 'q' para sair[/cyan]\n")
        
        for i, opcao in enumerate(self.opcoes):
            if i == self.selecionado:
                console.print(f"▶️  [bold green]{opcao}[/bold green]")
            else:
                console.print(f"   [white]{opcao}[/white]")
    
    def executar_selecionado(self):
        """Executa a opção selecionada"""
        if self.selecionado == 0:  # Auditoria médica externa
            self.auditoria_externa()
        elif self.selecionado == 1:  # Documentação técnica externa
            self.documentacao_externa()
        elif self.selecionado == 2:  # Auditoria de arquivo externo
            self.auditoria_arquivo_externo()
        elif self.selecionado == 3:  # Chat consultor
            self.chat_consultor()
        elif self.selecionado == 4:  # Relatório técnico
            self.relatorio_externo()
        elif self.selecionado == 5:  # Status
            self.status()
        elif self.selecionado == 6:  # Sair
            return False
        return True
    
    def obter_input(self, prompt):
        """Obtém input do usuário"""
        try:
            return input(f"[cyan]{prompt}[/cyan]").strip()
        except KeyboardInterrupt:
            return None
    
    def auditoria_externa(self):
        """Auditoria médica externa de projeto"""
        console.clear()
        console.print(Panel("[bold blue]🏥 AUDITORIA MÉDICA EXTERNA[/bold blue]"))
        console.print("[yellow]✨ Auditor externo - analisando projeto de terceiros![/yellow]")
        
        pasta_projeto = self.obter_input("📁 Pasta do projeto externo: ")
        if not pasta_projeto:
            return
        
        # Limpar aspas e espaços
        pasta_projeto = pasta_projeto.strip('"').strip("'")
        
        # Verificar se pasta existe
        if not Path(pasta_projeto).exists():
            console.print(f"[red]❌ Pasta não encontrada: {pasta_projeto}[/red]")
            console.print("[yellow]💡 Dica: Arraste a pasta para esta janela[/yellow]")
            console.print("\n[yellow]Pressione qualquer tecla para continuar...[/yellow]")
            if TEM_KEYBOARD:
                keyboard.read_event()
            return
        
        try:
            from core.sistema_unificado import SistemaUnificado
            sistema = SistemaUnificado()
            console.print(f"\n🔍 Iniciando auditoria médica externa...")
            console.print(f"📍 Projeto: {pasta_projeto}")
            
            resultado = sistema.analisar_projeto(pasta_projeto, "auditoria")
            
            if "erro" in resultado:
                console.print(f"[red]❌ {resultado['erro']}[/red]")
            else:
                console.print("[green]✅ Auditoria médica externa concluída![/green]")
                if "versao_salva" in resultado:
                    console.print(f"[blue]💾 Laudo salvo: {resultado['versao_salva']}[/blue]")
                if "total_arquivos" in resultado:
                    console.print(f"[cyan]📊 Arquivos examinados: {resultado['total_arquivos']}[/cyan]")
                if "problemas_criticos" in resultado:
                    console.print(f"[red]🚨 Problemas críticos: {len(resultado['problemas_criticos'])}[/red]")
            
        except Exception as e:
            console.print(f"[red]❌ Erro na auditoria: {e}[/red]")
        
        console.print("\n[yellow]Pressione qualquer tecla para continuar...[/yellow]")
        if TEM_KEYBOARD:
            keyboard.read_event()
    
    def documentacao_externa(self):
        """Documentação técnica externa de projeto"""
        console.clear()
        console.print(Panel("[bold blue]📚 DOCUMENTAÇÃO TÉCNICA EXTERNA[/bold blue]"))
        console.print("[yellow]✨ Documentando projeto de terceiros![/yellow]")
        
        pasta_projeto = self.obter_input("📁 Pasta do projeto externo: ")
        if not pasta_projeto:
            return
        
        # Limpar aspas e espaços
        pasta_projeto = pasta_projeto.strip('"').strip("'")
        
        # Verificar se pasta existe
        if not Path(pasta_projeto).exists():
            console.print(f"[red]❌ Pasta não encontrada: {pasta_projeto}[/red]")
            console.print("[yellow]💡 Dica: Arraste a pasta para esta janela[/yellow]")
            console.print("\n[yellow]Pressione qualquer tecla para continuar...[/yellow]")
            if TEM_KEYBOARD:
                keyboard.read_event()
            return
        
        try:
            from core.sistema_unificado import SistemaUnificado
            sistema = SistemaUnificado()
            console.print(f"\n📄 Iniciando documentação técnica externa...")
            console.print(f"📍 Projeto: {pasta_projeto}")
            
            resultado = sistema.analisar_projeto(pasta_projeto, "documentacao")
            
            if "erro" in resultado:
                console.print(f"[red]❌ {resultado['erro']}[/red]")
            else:
                console.print("[green]✅ Documentação técnica externa gerada![/green]")
                if "versao_salva" in resultado:
                    console.print(f"[blue]💾 Documentação salva: {resultado['versao_salva']}[/blue]")
                if "documentos_gerados" in resultado:
                    console.print(f"[cyan]📊 Arquivos documentados: {resultado['documentos_gerados']}[/cyan]")
            
        except Exception as e:
            console.print(f"[red]❌ Erro na documentação: {e}[/red]")
        
        console.print("\n[yellow]Pressione qualquer tecla para continuar...[/yellow]")
        if TEM_KEYBOARD:
            keyboard.read_event()
    
    def auditoria_arquivo_externo(self):
        """Auditoria de arquivo externo específico"""
        console.clear()
        console.print(Panel("[bold blue]🔍 AUDITORIA DE ARQUIVO EXTERNO[/bold blue]"))
        console.print("[yellow]✨ Auditando arquivo de terceiros![/yellow]")
        
        arquivo = self.obter_input("📄 Caminho completo do arquivo: ")
        if not arquivo:
            return
        
        # Limpar aspas e espaços
        arquivo = arquivo.strip('"').strip("'")
        
        # Verificar se arquivo existe
        if not Path(arquivo).exists():
            console.print(f"[red]❌ Arquivo não encontrado: {arquivo}[/red]")
            console.print("[yellow]💡 Dica: Arraste o arquivo para esta janela[/yellow]")
            console.print("\n[yellow]Pressione qualquer tecla para continuar...[/yellow]")
            if TEM_KEYBOARD:
                keyboard.read_event()
            return
        
        try:
            from core.sistema_unificado import SistemaUnificado
            sistema = SistemaUnificado()
            console.print(f"\n🔍 Auditando arquivo externo: {arquivo}")
            
            resultado = sistema.analisar_arquivo(arquivo, "auditoria")
            
            if "erro" in resultado:
                console.print(f"[red]❌ {resultado['erro']}[/red]")
            else:
                console.print("[green]✅ Auditoria do arquivo externo concluída![/green]")
                if "versao_salva" in resultado:
                    console.print(f"[blue]💾 Laudo salvo: {resultado['versao_salva']}[/blue]")
            
        except Exception as e:
            console.print(f"[red]❌ Erro: {e}[/red]")
        
        console.print("\n[yellow]Pressione qualquer tecla para continuar...[/yellow]")
        if TEM_KEYBOARD:
            keyboard.read_event()
    
    def chat_consultor(self):
        """Chat com consultor especialista"""
        console.clear()
        console.print(Panel("[bold blue]💬 CHAT CONSULTOR ESPECIALISTA[/bold blue]"))
        console.print("[yellow]✨ Consulta especializada em auditoria![/yellow]")
        
        pergunta = self.obter_input("💭 Sua pergunta técnica: ")
        if not pergunta:
            return
        
        try:
            from core.sistema_unificado import SistemaUnificado
            sistema = SistemaUnificado()
            console.print("\n💬 Consultando especialista...")
            
            resposta = sistema.chat_consulta(pergunta)
            
            console.print(Panel("[bold magenta]👨‍⚕️ RESPOSTA DO CONSULTOR[/bold magenta]"))
            console.print(resposta)
            
        except Exception as e:
            console.print(f"[red]❌ Erro: {e}[/red]")
        
        console.print("\n[yellow]Pressione qualquer tecla para continuar...[/yellow]")
        if TEM_KEYBOARD:
            keyboard.read_event()
    
    def relatorio_externo(self):
        """Relatório técnico externo"""
        console.clear()
        console.print(Panel("[bold blue]📋 RELATÓRIO TÉCNICO EXTERNO[/bold blue]"))
        console.print("[yellow]✨ Relatório de auditoria externa![/yellow]")
        
        try:
            from core.sistema_unificado import SistemaUnificado
            sistema = SistemaUnificado()
            console.print("📋 Gerando relatório técnico externo...")
            
            # Usar contexto da última análise se disponível
            contexto = "auditoria externa"
            resposta = sistema.chat_consulta(f"Gere um relatório técnico detalhado sobre a {contexto}")
            
            console.print(Panel("[bold magenta]📋 RELATÓRIO TÉCNICO[/bold magenta]"))
            console.print(resposta)
            
        except Exception as e:
            console.print(f"[red]❌ Erro: {e}[/red]")
        
        console.print("\n[yellow]Pressione qualquer tecla para continuar...[/yellow]")
        if TEM_KEYBOARD:
            keyboard.read_event()
    
    def status(self):
        """Status do sistema"""
        console.clear()
        console.print(Panel("[bold blue]📊 STATUS DO SISTEMA[/bold blue]"))
        console.print(f"[cyan]📍 AutoDoc Audit instalado em: {self.pasta_trabalho}[/cyan]")
        
        try:
            from core.sistema_unificado import SistemaUnificado
            sistema = SistemaUnificado()
            status = sistema.obter_status_sistema()
            
            import json
            console.print(json.dumps(status, indent=2, ensure_ascii=False))
            
        except Exception as e:
            console.print(f"[red]❌ Erro: {e}[/red]")
        
        console.print("\n[yellow]Pressione qualquer tecla para continuar...[/yellow]")
        if TEM_KEYBOARD:
            keyboard.read_event()
    
    def rodar(self):
        """Loop principal"""
        if not TEM_KEYBOARD:
            console.print("[red]❌ Módulo 'keyboard' necessário![/red]")
            console.print("[yellow]💡 Instale com: pip install keyboard[/yellow]")
            return
        
        try:
            while True:
                self.mostrar_menu()
                
                event = keyboard.read_event()
                if event.event_type == keyboard.KEY_DOWN:
                    if event.name == 'up':
                        self.selecionado = (self.selecionado - 1) % len(self.opcoes)
                    elif event.name == 'down':
                        self.selecionado = (self.selecionado + 1) % len(self.opcoes)
                    elif event.name == 'enter':
                        if not self.executar_selecionado():
                            break
                    elif event.name == 'esc' or event.name == 'q':
                        break
                        
        except KeyboardInterrupt:
            console.print("\n[bold yellow]👋 Até logo![/bold yellow]")
        except Exception as e:
            console.print(f"[red]❌ Erro: {e}[/red]")

def main():
    """Ponto de entrada"""
    console.print("[bold green]🏥 Iniciando AutoDoc Audit Externo...[/bold green]")
    console.print("[yellow]💡 Auditor externo - analisamos projetos de terceiros[/yellow]")
    console.print("[yellow]💡 Dica: Arraste pastas/arquivos para a janela[/yellow]")
    
    if TEM_KEYBOARD:
        console.print("[cyan]Pressione qualquer tecla para começar...[/cyan]")
        keyboard.read_event()
        
        menu = MenuNavegavel()
        menu.rodar()
    else:
        console.print("[red]❌ Módulo 'keyboard' não encontrado![/red]")
        console.print("[yellow]💡 Instale com: pip install keyboard[/yellow]")

if __name__ == "__main__":
    main()