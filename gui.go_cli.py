#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🚀 G.U.I.G.O CLI - Interface Simplificada
=======================================
CLI intuitiva para documentação e monitoramento
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.progress import Progress

console = Console()

class GUIGOCLI:
    def __init__(self):
        self.config = self.carregar_config()
        self.sistema_doc = None
        self.monitor = None
        self._inicializar_sistemas()
    
    def carregar_config(self):
        """Carrega configuração do sistema"""
        config_padrao = {
            "paths_monitorados": ["./"],
            "saida_documentos": "./docs/generated/",
            "saida_auditorias": "./reports/audits/",
            "modelo_ia": "phi4:14b",
            "intervalo_monitoramento": 30
        }
        
        config_file = Path("config/guigo_config.json")
        if config_file.exists():
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                # Mesclar com configuração padrão
                for key, value in config_padrao.items():
                    if key not in config:
                        config[key] = value
                return config
            except Exception as e:
                console.print(f"[yellow]⚠️ Erro ao carregar configuração: {e}[/yellow]")
                return config_padrao
        else:
            # Criar configuração padrão
            config_dir = Path("config")
            config_dir.mkdir(exist_ok=True)
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config_padrao, f, indent=2, ensure_ascii=False)
            console.print(f"[green]✅ Configuração padrão criada: {config_file}[/green]")
            return config_padrao
    
    def _inicializar_sistemas(self):
        """Inicializa os sistemas de documentação e monitoramento"""
        try:
            # Inicializar sistema de documentação
            from core.auto_doc_system import AutoDocSystem
            self.sistema_doc = AutoDocSystem()
            console.print("[green]✅ Sistema de documentação inicializado[/green]")
        except ImportError as e:
            console.print(f"[yellow]⚠️ Sistema de documentação não disponível: {e}[/yellow]")
            self.sistema_doc = None
        
        try:
            # Inicializar monitor
            from monitor_gui.go import MonitorGUISGO
            self.monitor = MonitorGUISGO()
            console.print("[green]✅ Sistema de monitoramento inicializado[/green]")
        except ImportError as e:
            console.print(f"[yellow]⚠️ Sistema de monitoramento não disponível: {e}[/yellow]")
            self.monitor = None
    
    def mostrar_menu_principal(self):
        """Mostra o menu principal da CLI"""
        console.print(Panel.fit("[bold blue]🚀 G.U.I.G.O - GERADOR UNIVERSAL INTELIGENTE DE DOCUMENTAÇÃO[/bold blue]"))
        
        opcoes = [
            "1. 📄 Documentar Projeto/Arquivo",
            "2. 👁️  Monitorar Projeto",
            "3. 📊 Status do Sistema", 
            "4. ⚙️  Configurações",
            "5. 🧪 Teste Rápido",
            "0. 🚪 Sair"
        ]
        
        for opcao in opcoes:
            console.print(opcao)
        
        console.print("\n[dark_orange]💡 Dica: Digite o número da opção e pressione Enter[/dark_orange]")
    
    def documentar_projeto(self):
        """Interface para documentar projeto ou arquivo"""
        console.print(Panel("[bold cyan]📄 DOCUMENTAR PROJETO OU ARQUIVO[/bold cyan]"))
        
        # Escolher modo
        modo = Prompt.ask(
            "Escolha o modo", 
            choices=["projeto", "arquivo"], 
            default="projeto"
        )
        
        if modo == "projeto":
            caminho = Prompt.ask("📁 Caminho do projeto", default=".")
        else:
            caminho = Prompt.ask("📄 Caminho do arquivo")
        
        # Verificar se caminho existe
        caminho_path = Path(caminho)
        if not caminho_path.exists():
            console.print("[red]❌ Caminho não encontrado![/red]")
            return
        
        # Escolher saída
        saida_padrao = self.config["saida_documentos"]
        saida = Prompt.ask("📂 Pasta de saída", default=saida_padrao)
        
        # Confirmar execução
        if not Confirm.ask("🚀 Iniciar documentação?"):
            console.print("[yellow]⚠️ Operação cancelada[/yellow]")
            return
        
        # Executar documentação
        if self.sistema_doc:
            try:
                console.print("[blue]🔄 Processando...[/blue]")
                if modo == "projeto":
                    resultado = self.sistema_doc.process_project(str(caminho_path), saida)
                else:
                    resultado = self.sistema_doc.generate_documentation(str(caminho_path), saida)
                
                if resultado and resultado.get("success", False):
                    console.print("[green]✅ Documentação gerada com sucesso![/green]")
                    if "document_path" in resultado:
                        console.print(f"[blue]📄 Salvo em: {resultado['document_path']}[/blue]")
                else:
                    console.print("[red]❌ Erro ao gerar documentação[/red]")
                    
            except Exception as e:
                console.print(f"[red]❌ Erro: {e}[/red]")
        else:
            console.print("[red]❌ Sistema de documentação não disponível![/red]")
    
    def monitorar_projeto(self):
        """Interface para monitorar projeto"""
        console.print(Panel("[bold cyan]👁️ MONITORAR PROJETO[/bold cyan]"))
        
        # Escolher projeto
        caminho = Prompt.ask("📁 Caminho do projeto para monitorar", default=".")
        caminho_path = Path(caminho)
        if not caminho_path.exists():
            console.print("[red]❌ Caminho não encontrado![/red]")
            return
        
        # Escolher sensibilidade
        sensibilidade = Prompt.ask(
            "⚙️ Nível de sensibilidade", 
            choices=["baixa", "média", "alta"], 
            default="média"
        )
        
        # Confirmar início
        if not Confirm.ask("🚀 Iniciar monitoramento?"):
            console.print("[yellow]⚠️ Operação cancelada[/yellow]")
            return
        
        # Iniciar monitoramento
        if self.monitor:
            try:
                console.print("[blue]🔄 Iniciando monitoramento...[/blue]")
                self.monitor.directory = str(caminho_path)
                self.monitor.sensitivity = sensibilidade
                
                if self.sistema_doc:
                    self.monitor.set_auto_doc_system(self.sistema_doc)
                
                sucesso = self.monitor.start_monitoring()
                if sucesso:
                    console.print("[green]✅ Monitoramento iniciado![/green]")
                    console.print("[blue]💡 Pressione Ctrl+C para parar[/blue]")
                    
                    # Manter monitoramento ativo
                    try:
                        import time
                        while True:
                            time.sleep(1)
                    except KeyboardInterrupt:
                        console.print("\n[blue]🔄 Parando monitoramento...[/blue]")
                        self.monitor.stop_monitoring()
                        console.print("[green]✅ Monitoramento parado![/green]")
                else:
                    console.print("[red]❌ Erro ao iniciar monitoramento[/red]")
                    
            except Exception as e:
                console.print(f"[red]❌ Erro: {e}[/red]")
        else:
            console.print("[red]❌ Sistema de monitoramento não disponível![/red]")
    
    def mostrar_status(self):
        """Mostra status do sistema"""
        console.print(Panel("[bold cyan]📊 STATUS DO SISTEMA[/bold cyan]"))
        
        # Status dos sistemas
        status_sistemas = {
            "Documentação": self.sistema_doc is not None,
            "Monitoramento": self.monitor is not None,
            "Configuração": True,  # Se chegou aqui, configuração existe
        }
        
        console.print("[bold]🔧 Sistemas:[/bold]")
        for sistema, status in status_sistemas.items():
            emoji = "✅" if status else "❌"
            console.print(f"  {emoji} {sistema}")
        
        # Configuração atual
        console.print(f"\n[bold]⚙️ Configuração:[/bold]")
        console.print(f"  📁 Saída documentos: {self.config['saida_documentos']}")
        console.print(f"  📁 Saída auditorias: {self.config['saida_auditorias']}")
        console.print(f"  🤖 Modelo IA: {self.config['modelo_ia']}")
        console.print(f"  ⏱️ Intervalo monitoramento: {self.config['intervalo_monitoramento']}s")
        
        # Verificar pastas
        console.print(f"\n[bold]📂 Pastas:[/bold]")
        pastas = [
            self.config['saida_documentos'],
            self.config['saida_auditorias']
        ]
        
        for pasta in pastas:
            path = Path(pasta)
            path.mkdir(parents=True, exist_ok=True)
            status = "✅" if path.exists() else "❌"
            console.print(f"  {status} {pasta}")
    
    def mostrar_configuracoes(self):
        """Interface para configurações"""
        console.print(Panel("[bold cyan]⚙️ CONFIGURAÇÕES[/bold cyan]"))
        
        # Mostrar configuração atual
        console.print("[bold]Configuração atual:[/bold]")
        for chave, valor in self.config.items():
            console.print(f"  {chave}: {valor}")
        
        # Opções de edição
        if Confirm.ask("✏️ Deseja editar configurações?"):
            # Permitir edição de algumas configurações
            nova_saida_docs = Prompt.ask(
                "Nova pasta de saída para documentos", 
                default=self.config["saida_documentos"]
            )
            
            nova_saida_audits = Prompt.ask(
                "Nova pasta de saída para auditorias", 
                default=self.config["saida_auditorias"]
            )
            
            # Atualizar configuração
            self.config["saida_documentos"] = nova_saida_docs
            self.config["saida_auditorias"] = nova_saida_audits
            
            # Salvar configuração
            config_file = Path("config/guigo_config.json")
            try:
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(self.config, f, indent=2, ensure_ascii=False)
                console.print("[green]✅ Configurações salvas![/green]")
            except Exception as e:
                console.print(f"[red]❌ Erro ao salvar configurações: {e}[/red]")
    
    def teste_rapido(self):
        """Executa teste rápido do sistema"""
        console.print(Panel("[bold cyan]🧪 TESTE RÁPIDO DO SISTEMA[/bold cyan]"))
        
        # Criar arquivo de teste
        teste_dir = Path("temp_teste")
        teste_dir.mkdir(exist_ok=True)
        
        teste_file = teste_dir / "teste_exemplo.py"
        conteudo_teste = '''
#!/usr/bin/env python3
"""
Exemplo de arquivo para teste de documentação
"""

def hello_world():
    """Função que retorna uma saudação"""
    return "Hello, World!"

class Calculadora:
    """Calculadora simples"""
    
    def somar(self, a, b):
        """Soma dois números"""
        return a + b
    
    def multiplicar(self, a, b):
        """Multiplica dois números"""
        return a * b

if __name__ == "__main__":
    calc = Calculadora()
    print(hello_world())
    print(f"2 + 3 = {calc.somar(2, 3)}")
'''
        
        with open(teste_file, 'w', encoding='utf-8') as f:
            f.write(conteudo_teste.strip())
        
        console.print(f"[green]✅ Arquivo de teste criado: {teste_file}[/green]")
        
        # Testar documentação
        if self.sistema_doc:
            try:
                console.print("[blue]🔄 Testando documentação...[/blue]")
                resultado = self.sistema_doc.generate_documentation(str(teste_file), "./docs/generated/")
                
                if resultado and resultado.get("success"):
                    console.print("[green]✅ Documentação gerada com sucesso![/green]")
                    console.print(f"[blue]📄 Documento: {resultado.get('document_path', 'N/A')}[/blue]")
                else:
                    console.print("[red]❌ Falha na documentação[/red]")
                    
            except Exception as e:
                console.print(f"[red]❌ Erro no teste: {e}[/red]")
        else:
            console.print("[yellow]⚠️ Sistema de documentação não disponível para teste[/yellow]")
        
        # Limpar arquivo de teste
        try:
            teste_file.unlink()
            teste_dir.rmdir()
            console.print("[green]✅ Arquivo de teste removido[/green]")
        except:
            pass
    
    def executar(self):
        """Executa a CLI principal"""
        console.print("[bold green]🚀 Bem-vindo ao G.U.I.G.O CLI![/bold green]")
        console.print("[dim]Sistema Inteligente de Documentação e Monitoramento[/dim]\n")
        
        while True:
            try:
                self.mostrar_menu_principal()
                escolha = Prompt.ask("\nEscolha uma opção", choices=["0", "1", "2", "3", "4", "5"])
                
                if escolha == "0":
                    console.print("[bold green]👋 Até logo![/bold green]")
                    break
                elif escolha == "1":
                    self.documentar_projeto()
                elif escolha == "2":
                    self.monitorar_projeto()
                elif escolha == "3":
                    self.mostrar_status()
                elif escolha == "4":
                    self.mostrar_configuracoes()
                elif escolha == "5":
                    self.teste_rapido()
                
                # Pausa antes de mostrar o menu novamente
                input("\n[dim]Pressione Enter para continuar...[/dim]")
                console.print()
                
            except KeyboardInterrupt:
                console.print("\n\n[bold yellow]👋 Saindo...[/bold yellow]")
                break
            except Exception as e:
                console.print(f"[red]❌ Erro inesperado: {e}[/red]")
                import traceback
                traceback.print_exc()

def main():
    """Ponto de entrada principal"""
    try:
        cli = GUIGOCLI()
        cli.executar()
    except Exception as e:
        console.print(f"[bold red]❌ Erro fatal: {e}[/bold red]")
        sys.exit(1)

if __name__ == "__main__":
    main()