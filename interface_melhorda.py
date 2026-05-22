#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🎮 INTERFACE MELHORADA - Navegação por Setas e Enter
==================================================
Interface interativa com navegação por teclado
"""

import os
import sys
from pathlib import Path
try:
    import keyboard
    KEYBOARD_AVAILABLE = True
except ImportError:
    KEYBOARD_AVAILABLE = False
    print("⚠️  Módulo 'keyboard' não encontrado. Instale com: pip install keyboard")

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, Confirm
import time

console = Console()

class InterfaceNavegavel:
    """Interface navegável com setas e enter"""
    
    def __init__(self, sistema_unificado):
        self.sistema = sistema_unificado
        self.opcoes_menu = [
            ('🔍 Analisar Arquivo', self.analisar_arquivo),
            ('📁 Analisar Projeto', self.analisar_projeto),
            ('💬 Chat Consultor', self.chat_consultor),
            ('👨‍⚕️ Relatório Consultor', self.gerar_relatorio_consultor),
            ('📊 Status do Sistema', self.mostrar_status),
            ('🗂️ Gestor de Versões', self.gestor_versoes),
            ('🧹 Limpar Contexto Chat', self.limpar_contexto),
            ('🚪 Sair', self.sair)
        ]
        self.opcao_selecionada = 0
        
    def mostrar_menu_navegavel(self):
        """Mostra menu com navegação por setas"""
        console.clear()
        
        # Cabeçalho
        console.print(Panel.fit(
            "[bold yellow]🎯 SISTEMA UNIFICADO G.U.I.G.O[/bold yellow]\n"
            "[bold blue]🔍 Auditoria + 💬 Chat + 📄 Documentação[/bold blue]",
            border_style="bold white"
        ))
        
        # Opções do menu
        for i, (descricao, _) in enumerate(self.opcoes_menu):
            if i == self.opcao_selecionada:
                console.print(f"▶️  [bold green]{descricao}[/bold green]")
            else:
                console.print(f"   [cyan]{descricao}[/cyan]")
        
        console.print("\n[bold white]Use ↑/↓ para navegar e Enter para selecionar[/bold white]")
        console.print("[bold white]ESC ou 'q' para sair[/bold white]")
    
    def navegar_menu(self):
        """Navegação interativa pelo menu"""
        if not KEYBOARD_AVAILABLE:
            return self.menu_tradicional()
        
        try:
            while True:
                self.mostrar_menu_navegavel()
                
                event = keyboard.read_event()
                if event.event_type == keyboard.KEY_DOWN:
                    if event.name == 'up':
                        self.opcao_selecionada = (self.opcao_selecionada - 1) % len(self.opcoes_menu)
                        time.sleep(0.1)  # Pequeno delay para evitar repetição
                    elif event.name == 'down':
                        self.opcao_selecionada = (self.opcao_selecionada + 1) % len(self.opcoes_menu)
                        time.sleep(0.1)
                    elif event.name == 'enter':
                        _, funcao = self.opcoes_menu[self.opcao_selecionada]
                        console.clear()
                        try:
                            resultado = funcao()
                            if resultado is False:  # Sair
                                break
                        except Exception as e:
                            console.print(f"[red]❌ Erro: {e}[/red]")
                        
                        console.print("\n[bold yellow]Pressione qualquer tecla para continuar...[/bold yellow]")
                        keyboard.read_event()
                        self.opcao_selecionada = 0
                    elif event.name == 'esc' or event.name == 'q':
                        break
                        
        except KeyboardInterrupt:
            console.print("\n[bold yellow]👋 Saindo...[/bold yellow]")
        except Exception as e:
            console.print(f"[red]❌ Erro na interface: {e}[/red]")
    
    def menu_tradicional(self):
        """Menu tradicional para quando keyboard não está disponível"""
        while True:
            console.clear()
            console.print(Panel.fit(
                "[bold yellow]🎯 SISTEMA UNIFICADO G.U.I.G.O[/bold yellow]\n"
                "[bold blue]🔍 Auditoria + 💬 Chat + 📄 Documentação[/bold blue]",
                border_style="bold white"
            ))
            
            table = Table(show_header=False, box=None)
            for i, (descricao, _) in enumerate(self.opcoes_menu):
                table.add_row(f"[{'green' if i == self.opcao_selecionada else 'cyan'}]{i+1}. {descricao}[/{'green' if i == self.opcao_selecionada else 'cyan'}]")
            
            console.print(table)
            console.print("\n[bold white]Digite o número da opção ou 'q' para sair:[/bold white]")
            
            try:
                escolha = input().strip().lower()
                if escolha == 'q':
                    break
                elif escolha.isdigit():
                    opcao = int(escolha) - 1
                    if 0 <= opcao < len(self.opcoes_menu):
                        _, funcao = self.opcoes_menu[opcao]
                        try:
                            resultado = funcao()
                            if resultado is False:
                                break
                        except Exception as e:
                            console.print(f"[red]❌ Erro: {e}[/red]")
                        
                        console.print("\n[bold yellow]Pressione Enter para continuar...[/bold yellow]")
                        input()
                    else:
                        console.print("[red]❌ Opção inválida![/red]")
                        time.sleep(1)
                else:
                    console.print("[red]❌ Entrada inválida![/red]")
                    time.sleep(1)
            except KeyboardInterrupt:
                break
    
    def analisar_arquivo(self):
        """Analisa um arquivo com correção de caminhos"""
        console.print(Panel("[bold blue]🔍 ANÁLISE DE ARQUIVO[/bold blue]", expand=False))
        
        # Obter caminho do arquivo
        caminho_input = Prompt.ask("[cyan]📄 Caminho do arquivo[/cyan]")
        if not caminho_input:
            return
        
        # Corrigir caminho (remover aspas se presentes)
        caminho = caminho_input.strip('"').strip("'")
        caminho_path = Path(caminho)
        
        # Tentar encontrar arquivo se caminho relativo
        if not caminho_path.exists():
            # Tentar no diretório atual
            caminho_atual = Path.cwd() / caminho
            if caminho_atual.exists():
                caminho_path = caminho_atual
            else:
                # Tentar em subdiretórios comuns
                caminhos_comuns = [
                    Path("core") / caminho,
                    Path("auto_doc") / caminho,
                    Path("testes") / caminho
                ]
                
                for caminho_teste in caminhos_comuns:
                    if caminho_teste.exists():
                        caminho_path = caminho_teste
                        break
        
        if not caminho_path.exists():
            console.print(f"[red]❌ Arquivo não encontrado: {caminho}[/red]")
            console.print("[yellow]💡 Dica: Tente usar caminho completo ou relativo[/yellow]")
            return
        
        # Obter modo de análise
        modo = Prompt.ask(
            "[cyan]🔧 Modo de análise[/cyan]", 
            choices=["auditoria", "documentacao", "completo"],
            default="auditoria"
        )
        
        console.print(f"[blue]🔍 Analisando: {caminho_path}[/blue]")
        resultado = self.sistema.analisar_arquivo(str(caminho_path), modo)
        
        if "erro" in resultado:
            console.print(f"[red]❌ {resultado['erro']}[/red]")
        else:
            console.print("[green]✅ Análise concluída![/green]")
            if "versao_salva" in resultado:
                console.print(f"[blue]💾 Versão salva: {resultado['versao_salva']}[/blue]")
            
            # Perguntar se deseja ver detalhes
            if Confirm.ask("[cyan]👀 Ver detalhes da análise?[/cyan]"):
                console.print("[bold white]DETALHES:[/bold white]")
                import json
                console.print(json.dumps(resultado, indent=2, ensure_ascii=False)[:1000] + "...")
    
    def analisar_projeto(self):
        """Analisa um projeto"""
        console.print(Panel("[bold blue]📁 ANÁLISE DE PROJETO[/bold blue]", expand=False))
        
        # Obter caminho do projeto
        caminho_input = Prompt.ask("[cyan]📁 Caminho do projeto[/cyan]", default=".")
        if not caminho_input:
            return
        
        # Corrigir caminho
        caminho = caminho_input.strip('"').strip("'")
        caminho_path = Path(caminho)
        
        if not caminho_path.exists():
            console.print(f"[red]❌ Projeto não encontrado: {caminho}[/red]")
            return
        
        # Obter modo de análise
        modo = Prompt.ask(
            "[cyan]🔧 Modo de análise[/cyan]", 
            choices=["auditoria", "documentacao", "completo"],
            default="auditoria"
        )
        
        console.print(f"[blue]🔍 Analisando projeto: {caminho_path}[/blue]")
        resultado = self.sistema.analisar_projeto(str(caminho_path), modo)
        
        if "erro" in resultado:
            console.print(f"[red]❌ {resultado['erro']}[/red]")
        else:
            console.print("[green]✅ Análise concluída![/green]")
            if "versao_salva" in resultado:
                console.print(f"[blue]💾 Versão salva: {resultado['versao_salva']}[/blue]")
            
            # Mostrar resumo
            meta = resultado.get('meta', {})
            console.print(f"[cyan]📋 Projeto: {meta.get('projeto', 'N/A')}[/cyan]")
            console.print(f"[cyan]📊 Modo: {meta.get('modo', 'N/A')}[/cyan]")
    
    def chat_consultor(self):
        """Chat com consultor especialista"""
        console.print(Panel("[bold blue]💬 CHAT COM CONSULTOR[/bold blue]", expand=False))
        
        pergunta = Prompt.ask("[cyan]💭 Sua pergunta para o consultor[/cyan]")
        if not pergunta:
            return
        
        console.print("[blue]💬 Consultando IA...[/blue]")
        resposta = self.sistema.chat_consulta(pergunta)
        
        console.print(Panel("[bold magenta]👨‍⚕️ RESPOSTA DO CONSULTOR[/bold magenta]", expand=False))
        console.print(resposta)
    
    def gerar_relatorio_consultor(self):
        """Gera relatório de consultor"""
        console.print(Panel("[bold blue]👨‍⚕️ RELATÓRIO DO CONSULTOR[/bold blue]", expand=False))
        
        # Primeiro realizar uma análise se não houver dados recentes
        if not self.sistema.arquivos_analisados and not self.sistema.projetos_analisados:
            console.print("[yellow]💡 Nenhuma análise recente encontrada. Realize uma análise primeiro.[/yellow]")
            if Confirm.ask("[cyan]🔍 Realizar análise agora?[/cyan]"):
                self.analisar_arquivo()
            else:
                return
        
        console.print("[blue]👨‍⚕️ Gerando relatório técnico...[/blue]")
        # Usar última análise disponível
        if self.sistema.projetos_analisados:
            ultima_analise = self.sistema.projetos_analisados[-1]
            tipo = "projeto"
        elif self.sistema.arquivos_analisados:
            ultima_analise = self.sistema.arquivos_analisados[-1]
            tipo = "arquivo"
        else:
            console.print("[red]❌ Nenhuma análise disponível para gerar relatório[/red]")
            return
        
        # Gerar relatório baseado na última análise
        relatorio = self.sistema.chat_consulta(
            "Gere um relatório técnico detalhado como consultor especialista "
            f"baseado na análise do {tipo} '{ultima_analise.get('arquivo') or ultima_analise.get('projeto')}'"
        )
        
        console.print(Panel("[bold magenta]📋 RELATÓRIO TÉCNICO[/bold magenta]", expand=False))
        console.print(relatorio)
    
    def mostrar_status(self):
        """Mostra status do sistema"""
        console.print(Panel("[bold blue]📊 STATUS DO SISTEMA[/bold blue]", expand=False))
        
        status = self.sistema.obter_status_sistema()
        import json
        console.print(json.dumps(status, indent=2, ensure_ascii=False))
        
        # Mostrar análises recentes
        if self.sistema.arquivos_analisados:
            console.print("\n[bold cyan]🔍 Últimas análises de arquivos:[/bold cyan]")
            for analise in self.sistema.arquivos_analisados[-3:]:  # Últimas 3
                console.print(f"  • {analise['arquivo']} ({analise['modo']})")
        
        if self.sistema.projetos_analisados:
            console.print("\n[bold cyan]📁 Últimas análises de projetos:[/bold cyan]")
            for analise in self.sistema.projetos_analisados[-2:]:  # Últimas 2
                console.print(f"  • {analise['projeto']} ({analise['modo']})")
    
    def gestor_versoes(self):
        """Interface do gestor de versões"""
        try:
            from core.gestor_versoes import IntegradorGestor
            integrador = IntegradorGestor(self.sistema)
            
            console.print(Panel("[bold blue]🗂️ GESTOR DE VERSÕES[/bold blue]", expand=False))
            
            # Mostrar status do gestor
            status = integrador.obter_status_gestor()
            console.print("[bold cyan]📊 Status atual:[/bold cyan]")
            for chave, valor in status.items():
                console.print(f"  {chave}: {valor}")
            
            # Opções do gestor
            opcoes_gestor = [
                "Histórico de módulo",
                "Comparar versões", 
                "Limpar histórico antigo",
                "Voltar"
            ]
            
            escolha = Prompt.ask(
                "[cyan]🔧 Escolha uma opção[/cyan]",
                choices=[str(i+1) for i in range(len(opcoes_gestor))],
                default="4"
            )
            
            opcao_idx = int(escolha) - 1
            if opcao_idx == 0:  # Histórico de módulo
                modulo = Prompt.ask("[cyan]📝 Nome do módulo[/cyan]")
                if modulo:
                    historico = integrador.obter_historico_modulo(modulo)
                    if historico:
                        console.print(f"[bold blue]📊 Histórico de {modulo}:[/bold blue]")
                        for i, analise in enumerate(historico[:3]):
                            console.print(f"\n[yellow]Versão {i+1}:[/yellow]")
                            console.print(f"  Arquivo: {analise.get('arquivo', 'N/A')}")
                            console.print(f"  Problemas: {len(analise.get('problemas', []))}")
                    else:
                        console.print("[red]❌ Nenhum histórico encontrado[/red]")
            
            elif opcao_idx == 1:  # Comparar versões
                modulo = Prompt.ask("[cyan]📝 Nome do módulo[/cyan]")
                if modulo:
                    comparacao = integrador.comparar_evolucao_modulo(modulo)
                    if "erro" not in comparacao:
                        console.print(f"[bold blue]📈 Comparação de {modulo}:[/bold blue]")
                        import json
                        console.print(json.dumps(comparacao, indent=2, ensure_ascii=False))
                    else:
                        console.print(f"[red]❌ {comparacao['erro']}[/red]")
            
            elif opcao_idx == 2:  # Limpar histórico
                dias = Prompt.ask("[cyan]📅 Dias para manter[/cyan]", default="30")
                try:
                    dias_int = int(dias)
                    removidos = integrador.gestor.limpar_historico_antigo(dias_int)
                    console.print(f"[green]✅ {removidos} arquivos removidos[/green]")
                except ValueError:
                    console.print("[red]❌ Valor inválido para dias[/red]")
                    
        except ImportError:
            console.print("[red]❌ Gestor de versões não disponível[/red]")
        except Exception as e:
            console.print(f"[red]❌ Erro no gestor: {e}[/red]")
    
    def limpar_contexto(self):
        """Limpa contexto do chat"""
        if Confirm.ask("[yellow]🧹 Limpar contexto do chat?[/yellow]"):
            self.sistema.chat_contextual.clear_context()
            console.print("[green]✅ Contexto limpo![/green]")
    
    def sair(self):
        """Sai do programa"""
        console.print(Panel("[bold yellow]👋 OBRIGADO POR USAR O G.U.I.G.O![/bold yellow]", expand=False))
        return False

def main():
    """Ponto de entrada principal"""
    try:
        # Importar sistema unificado
        from core.sistema_unificado import SistemaUnificado
        sistema = SistemaUnificado()
        
        # Iniciar interface
        interface = InterfaceNavegavel(sistema)
        
        # Verificar se keyboard está disponível
        if KEYBOARD_AVAILABLE:
            console.print("[green]🎮 Navegação por setas disponível![/green]")
            console.print("[yellow]💡 Use ↑/↓ para navegar e Enter para selecionar[/yellow]")
        else:
            console.print("[yellow]⚠️  Navegação por setas não disponível[/yellow]")
            console.print("[yellow]💡 Instale com: pip install keyboard[/yellow]")
        
        console.print("\n[bold cyan]Pressione qualquer tecla para continuar...[/bold cyan]")
        if KEYBOARD_AVAILABLE:
            keyboard.read_event()
        else:
            input()
        
        # Iniciar navegação
        interface.navegar_menu()
        
    except KeyboardInterrupt:
        console.print("\n[bold yellow]👋 Saindo do G.U.I.G.O...[/bold yellow]")
    except Exception as e:
        console.print(f"[red]❌ Erro inesperado: {e}[/red]")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()