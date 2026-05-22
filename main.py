#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🚀 G.U.I.G.O - GERADOR UNIVERSAL INTELIGENTE DE DOCUMENTAÇÃO
=========================================================
Sistema tudo-em-um para documentação automática e monitoramento
"""

import os
import sys
import signal
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm

console = Console()

class GUIGO:
    def __init__(self):
        self.rastreador = None
        self._inicializar_continuidade()
    
    def _inicializar_continuidade(self):
        """Inicializa o sistema de continuidade"""
        try:
            from core.continuidade import RastreadorContinuidade
            self.rastreador = RastreadorContinuidade()
            console.print("[green]✅ Sistema de continuidade pronto[/green]")
        except Exception as e:
            console.print(f"[yellow]⚠️ Sistema de continuidade indisponível: {e}[/yellow]")
            self.rastreador = None

def mostrar_menu():
    """Mostra menu principal bem simples"""
    console.print(Panel.fit("[bold blue]🚀 G.U.I.G.O - TUDO EM UM[/bold blue]"))
    
    opcoes = [
        "1. 📄 Documentar Projeto/Arquivo",
        "2. 👁️  Monitorar Projeto", 
        "3. 🔄 Gerenciar Continuidade",
        "4. 📊 Status do Sistema",
        "0. 🚪 Sair"
    ]
    
    for opcao in opcoes:
        console.print(opcao)

def documentar_projeto():
    """Documenta projeto ou arquivo"""
    console.print(Panel("[bold cyan]📄 DOCUMENTAR[/bold cyan]"))
    
    # Escolher o que documentar
    tipo = Prompt.ask("Documentar projeto ou arquivo?", choices=["projeto", "arquivo"], default="projeto")
    
    if tipo == "projeto":
        caminho = Prompt.ask("Pasta do projeto", default=".")
    else:
        caminho = Prompt.ask("Arquivo para documentar")
    
    # Verificar se existe
    caminho_path = Path(caminho)
    if not caminho_path.exists():
        console.print("[red]❌ Caminho não encontrado![/red]")
        return
    
    # Pasta de saída
    saida = Prompt.ask("Pasta de saída", default="./auto_doc/outputs/")
    
    # Garantir que a pasta de saída existe (corrigido o erro do exist_ok)
    try:
        # Criar pasta de forma compatível com versões antigas
        saida_path = Path(saida)
        if not saida_path.exists():
            saida_path.mkdir(parents=True)
        else:
            # Pasta já existe, tudo bem
            pass
    except Exception as e:
        console.print(f"[yellow]⚠️ Erro ao criar pasta de saída: {e}[/yellow]")
        saida = "./auto_doc/outputs/"
        try:
            Path(saida).mkdir(parents=True, exist_ok=True)
        except:
            Path(saida).mkdir(parents=True)  # Versão sem exist_ok
    
    # Confirmar
    if not Confirm.ask("🚀 Começar documentação?"):
        console.print("[yellow]⚠️ Cancelado[/yellow]")
        return
    
    # Chamar sistema de documentação
    try:
        from core.auto_doc_system import AutoDocSystem
        sistema = AutoDocSystem()
        
        console.print("[blue]🔄 Processando...[/blue]")

        # Usar método correto dependendo do tipo
        if tipo == "projeto":
            # Para projetos, usar process_project
            resultado = sistema.process_project(str(caminho_path), saida)
        else:
            # Para arquivos, usar generate_documentation
            resultado = sistema.generate_documentation(str(caminho_path), saida)
        
        if resultado and resultado.get("success"):
            console.print("[green]✅ Documentação feita![/green]")
            if "document_path" in resultado:
                console.print(f"[blue]📄 Salvo em: {resultado['document_path']}[/blue]")
            else:
                console.print("[blue]📄 Documentação salva na pasta de saída[/blue]")
        else:
            console.print("[red]❌ Deu erro na documentação[/red]")
            if isinstance(resultado, dict) and "error" in resultado:
                console.print(f"[red]Erro: {resultado['error']}[/red]")
            
    except TypeError as e:
        if "safe_makedirs" in str(e) and "exist_ok" in str(e):
            console.print("[yellow]⚠️ Problema conhecido com safe_makedirs()[/yellow]")
            console.print("[yellow]💡 Tentando solução alternativa...[/yellow]") 
            
            # Tentar documentação de forma mais simples - descobrir métodos disponíveis
            try:
                from core.documentation_generator import DocumentationGenerator
                from core.ai_enhancer import AIEnhancer
                
                generator = DocumentationGenerator()
                enhancer = AIEnhancer()
                
                # Descobrir métodos disponíveis
                generator_methods = [method for method in dir(generator) if not method.startswith('_')]
                console.print(f"[dim]Métodos disponíveis no generator: {generator_methods[:5]}[/dim]")  # Mostrar alguns
                
                # Tentar métodos comuns de documentação
                doc_method = None
                possible_methods = ['generate_documentation', 'generate_docs', 'process_file', 'analyze', 'document_file', 'generate_rich_documentation']
                for method_name in possible_methods:
                    if hasattr(generator, method_name):
                        doc_method = getattr(generator, method_name)
                        break
                
                if not doc_method:
                    # Tentar o primeiro método que pareça útil
                    for method_name in generator_methods:
                        if 'generate' in method_name or 'document' in method_name or 'process' in method_name:
                            doc_method = getattr(generator, method_name)
                            break
                
                if not doc_method:
                    raise AttributeError("Não encontrei método de documentação")
                
                if tipo == "projeto":
                    # Documentar arquivos principais do projeto
                    arquivos_py = list(caminho_path.glob("**/*.py"))[:10]  # Limitar a 10 arquivos
                    if not arquivos_py:
                        arquivos_py = list(caminho_path.glob("*.py"))[:10]
                    
                    documentos = []
                    arquivos_documentados = 0
                    
                    for arquivo in arquivos_py:
                        if arquivo.is_file() and arquivo.stat().st_size > 0:  # Ignorar arquivos vazios
                            try:
                                # Chamar método de documentação
                                if 'file' in doc_method.__name__ or 'process' in doc_method.__name__ or 'document' in doc_method.__name__:
                                    doc = doc_method(str(arquivo))
                                else:
                                    # Métodos que podem precisar de conteúdo
                                    with open(arquivo, 'r', encoding='utf-8', errors='ignore') as f:
                                        content = f.read()
                                    doc = doc_method(content, str(arquivo))
                                
                                # Melhorar com IA se disponível
                                try:
                                    doc_melhorado = enhancer.enhance_documentation(doc)
                                except AttributeError:
                                    # Tentar métodos alternativos
                                    if hasattr(enhancer, 'enrich'):
                                        doc_melhorado = enhancer.enrich(doc)
                                    elif hasattr(enhancer, 'improve'):
                                        doc_melhorado = enhancer.improve(doc)
                                    elif hasattr(enhancer, 'enhance'):
                                        doc_melhorado = enhancer.enhance(doc)
                                    else:
                                        doc_melhorado = doc
                                        console.print("[yellow]⚠️ IA não disponível - usando documentação básica[/yellow]")
                                except:
                                    doc_melhorado = doc
                                
                                documentos.append(f"## {arquivo.name}\n\n{doc_melhorado}")
                                arquivos_documentados += 1
                                console.print(f"[green]✅ Documentado: {arquivo.name}[/green]")
                                    
                            except Exception as file_error:
                                console.print(f"[yellow]⚠️ Erro documentando {arquivo.name}: {file_error}[/yellow]")
                                continue
                    
                    if documentos:
                        # Salvar documentos em arquivo NOVO
                        output_file = Path(saida) / f"documentacao_projeto_{Path(caminho).name}.md"
                        # Garantir nome único
                        counter = 1
                        original_output_file = output_file
                        while output_file.exists():
                            output_file = Path(saida) / f"documentacao_projeto_{Path(caminho).name}_{counter}.md"
                            counter += 1
                        
                        with open(output_file, 'w', encoding='utf-8') as f:
                            f.write(f"# Documentação do Projeto: {Path(caminho).name}\n\n")
                            f.write(f"Documentado em: {output_file.name}\n\n")
                            for doc in documentos:
                                f.write(doc + "\n\n")
                        
                        console.print("[green]✅ Documentação básica feita![/green]")
                        console.print(f"[blue]📄 Salvo em: {output_file}[/blue]")
                        console.print(f"[blue]📝 Arquivos documentados: {arquivos_documentados}[/blue]")
                    else:
                        console.print("[red]❌ Não consegui documentar nenhum arquivo[/red]")
                        
                else:
                    # Documentar arquivo individual
                    try:
                        # Chamar método de documentação
                        if 'file' in doc_method.__name__ or 'process' in doc_method.__name__ or 'document' in doc_method.__name__:
                            doc = doc_method(str(caminho_path))
                        else:
                            # Métodos que podem precisar de conteúdo
                            with open(caminho_path, 'r', encoding='utf-8', errors='ignore') as f:
                                content = f.read()
                            doc = doc_method(content, str(caminho_path))
                        
                        # Melhorar com IA se disponível
                        try:
                            doc_melhorado = enhancer.enhance_documentation(doc)
                        except AttributeError:
                            # Tentar métodos alternativos
                            if hasattr(enhancer, 'enrich'):
                                doc_melhorado = enhancer.enrich(doc)
                            elif hasattr(enhancer, 'improve'):
                                doc_melhorado = enhancer.improve(doc)
                            elif hasattr(enhancer, 'enhance'):
                                doc_melhorado = enhancer.enhance(doc)
                            else:
                                doc_melhorado = doc
                                console.print("[yellow]⚠️ IA não disponível - usando documentação básica[/yellow]")
                        except:
                            doc_melhorado = doc
                        
                        # Salvar em arquivo NOVO
                        output_file = Path(saida) / f"{caminho_path.stem}_documentacao.md"
                        # Garantir nome único
                        counter = 1
                        original_output_file = output_file
                        while output_file.exists():
                            output_file = Path(saida) / f"{caminho_path.stem}_documentacao_{counter}.md"
                            counter += 1
                        
                        with open(output_file, 'w', encoding='utf-8') as f:
                            f.write(f"# Documentação de {caminho_path.name}\n\n")
                            f.write(doc_melhorado)
                        
                        console.print("[green]✅ Documentação básica feita![/green]")
                        console.print(f"[blue]📄 Salvo em: {output_file}[/blue]")
                        
                    except Exception as file_error:
                        console.print(f"[red]❌ Erro documentando arquivo: {file_error}[/red]")
                    
            except Exception as e2:
                console.print(f"[red]❌ Erro na solução alternativa: {e2}[/red]")
                console.print("[yellow]💡 Dica: Verifique os métodos disponíveis em core/documentation_generator.py[/yellow]")
        else:
            console.print(f"[red]❌ Erro de tipo: {e}[/red]")
    except Exception as e:
        console.print(f"[red]❌ Erro: {e}[/red]")
        import traceback
        console.print("[dim]Detalhes do erro:[/dim]")
        console.print(f"[dim]{traceback.format_exc()}[/dim]")

def monitorar_projeto():
    """Monitora projeto"""
    console.print(Panel("[bold cyan]👁️ MONITORAR[/bold cyan]"))
    
    # Escolher projeto
    caminho = Prompt.ask("Pasta para monitorar", default=".")
    
    caminho_path = Path(caminho)
    if not caminho_path.exists():
        console.print("[red]❌ Pasta não encontrada![/red]")
        return
    
    # Tentar criar a pasta se não existir
    try:
        caminho_path.mkdir(parents=True, exist_ok=True)
    except PermissionError:
        console.print(f"[red]❌ Sem permissão para acessar: {caminho}[/red]")
        console.print("[yellow]💡 Execute como administrador ou escolha outra pasta[/yellow]")
        return
    
    # Confirmar
    if not Confirm.ask("🚀 Começar monitoramento?"):
        console.print("[yellow]⚠️ Cancelado[/yellow]")
        return
    
    # Método simplificado de monitoramento
    console.print("[blue]🔄 Monitorando mudanças básicas... (Ctrl+C para parar)[/blue]")
    
    try:
        import time
        from watchdog.observers import Observer
        from watchdog.events import FileSystemEventHandler
        
        class SimpleHandler(FileSystemEventHandler):
            def on_modified(self, event):
                if not event.is_directory:
                    console.print(f"[blue]📝 Modificado: {event.src_path}[/blue]")
            
            def on_created(self, event):
                if not event.is_directory:
                    console.print(f"[green]➕ Criado: {event.src_path}[/green]")
            
            def on_deleted(self, event):
                if not event.is_directory:
                    console.print(f"[red]🗑️ Excluído: {event.src_path}[/red]")
        
        event_handler = SimpleHandler()
        observer = Observer()
        observer.schedule(event_handler, str(caminho_path), recursive=True)
        observer.start()
        
        console.print("[green]✅ Monitoramento iniciado com watchdog[/green]")
        console.print("[dim]Pressione Ctrl+C para parar...[/dim]")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            observer.stop()
            console.print("\n[blue]🛑 Monitoramento interrompido[/blue]")
        
        observer.join()
        
    except ImportError:
        console.print("[red]❌ Biblioteca 'watchdog' não instalada[/red]")
        console.print("[yellow]💡 Execute: pip install watchdog[/yellow]")
        
        # Tentar métodos alternativos de monitoramento
        try:
            from core.file_watcher import FileWatcher
            watcher = FileWatcher(str(caminho_path))
            
            # Conectar com documentação se possível
            try:
                from core.auto_doc_system import AutoDocSystem
                sistema_doc = AutoDocSystem()
                # Verificar se tem método para conectar
                if hasattr(watcher, 'set_documentation_system'):
                    watcher.set_documentation_system(sistema_doc)
                    console.print("[green]✅ Documentação automática conectada[/green]")
                elif hasattr(watcher, 'documentation_system'):
                    watcher.documentation_system = sistema_doc
                    console.print("[green]✅ Documentação automática conectada[/green]")
                elif hasattr(watcher, 'auto_doc_system'):
                    watcher.auto_doc_system = sistema_doc
                    console.print("[green]✅ Documentação automática conectada[/green]")
            except:
                console.print("[yellow]⚠️ Sem documentação automática[/yellow]")
            
            console.print("[blue]🔄 Monitorando... (Ctrl+C para parar)[/blue]")
            
            # Verificar métodos disponíveis
            metodos_disponiveis = [method for method in dir(watcher) if not method.startswith('_') and not method.endswith('_')]
            console.print(f"[dim]Métodos disponíveis: {metodos_disponiveis}[/dim]")
            
            # Tentar métodos comuns na ordem mais provável
            metodos_para_tentar = ['start_monitoring', 'start', 'run', 'monitor', 'observe', 'watch']
            metodo_usado = None
            
            for metodo_nome in metodos_para_tentar:
                if hasattr(watcher, metodo_nome):
                    metodo = getattr(watcher, metodo_nome)
                    if callable(metodo):
                        try:
                            metodo()
                            metodo_usado = metodo_nome
                            console.print(f"[green]✅ Monitor iniciado com método: {metodo_nome}[/green]")
                            break
                        except Exception as e:
                            console.print(f"[yellow]⚠️ Método {metodo_nome} falhou: {e}[/yellow]")
                            continue
            
            # Se nenhum método funcionou, tentar chamar o objeto diretamente apenas se for callable
            if not metodo_usado and callable(watcher):
                try:
                    watcher()
                    console.print("[green]✅ Monitor iniciado chamando diretamente[/green]")
                except Exception as e:
                    console.print(f"[yellow]⚠️ Chamada direta falhou: {e}[/yellow]")
                    
        except Exception as e:
            console.print(f"[yellow]⚠️ Tentativa 1 falhou: {e}[/yellow]") 
        
        # Se a primeira tentativa falhar, tentar outras classes
        tentativas = [
            ('core.auditor_universal', 'AuditorUniversal'),
            ('monitor_gui.go', 'MonitorGUISGO'),
            ('core.file_watcher', 'FileWatcher')
        ]
        
        for modulo, classe in tentativas:
            try:
                import importlib
                if '.' in modulo:
                    partes = modulo.split('.')
                    pacote = importlib.import_module(partes[0])
                    modulo_obj = getattr(pacote, partes[1])
                    classe_obj = getattr(modulo_obj, classe)
                else:
                    modulo_obj = importlib.import_module(modulo)
                    classe_obj = getattr(modulo_obj, classe)
                
                # Criar instância
                monitor = classe_obj()
                if hasattr(monitor, 'directory'):
                    monitor.directory = str(caminho_path)
                elif hasattr(monitor, 'path'):
                    monitor.path = str(caminho_path)
                elif hasattr(monitor, 'folder'):
                    monitor.folder = str(caminho_path)
                
                console.print(f"[blue]🔄 Monitorando com {classe}... (Ctrl+C para parar)[/blue]") 
                
                # Tentar métodos comuns
                metodos_para_tentar = ['start_monitoring', 'start', 'run', 'monitor', 'observe', 'watch']
                metodo_usado = None
                
                for metodo_nome in metodos_para_tentar:
                    if hasattr(monitor, metodo_nome):
                        metodo = getattr(monitor, metodo_nome)
                        if callable(metodo):
                            try:
                                metodo()
                                metodo_usado = metodo_nome
                                console.print(f"[green]✅ Monitor iniciado com método: {metodo_nome}[/green]")
                                break
                            except Exception as e:
                                console.print(f"[yellow]⚠️ Método {metodo_nome} falhou: {e}[/yellow]")
                                continue
                
                if not metodo_usado:
                    console.print(f"[yellow]⚠️ {classe} falhou: Nenhum método válido encontrado[/yellow]")
                    
            except ImportError as e:
                console.print(f"[yellow]⚠️ {classe} não encontrado: {e}[/yellow]")
            except Exception as e:
                console.print(f"[yellow]⚠️ {classe} falhou: {e}[/yellow]")

def gerenciar_continuidade():
    """Gerencia continuidade"""
    console.print(Panel("[bold cyan]🔄 GERENCIAR CONTINUIDADE[/bold cyan]"))
    
    # Verificar se o sistema de continuidade está disponível
    try:
        from core.continuidade import RastreadorContinuidade
        rastreador = RastreadorContinuidade()
    except Exception as e:
        console.print(f"[red]❌ Sistema de continuidade não disponível: {e}[/red]")
        return
    
    # Menu de opções para gerenciamento de continuidade
    while True:
        console.print("\nOpções de Continuidade:")
        
        # Verificar quais métodos estão realmente disponíveis
        metodos_disponiveis = [m for m in dir(rastreador) if not m.startswith('_')]
        console.print(f"[dim]Métodos disponíveis: {metodos_disponiveis}[/dim]")
        
        # Menu baseado nos métodos reais
        if hasattr(rastreador, 'listar_etapas') or hasattr(rastreador, 'obter_todas_as_sessoes'):
            console.print("1. 📋 Listar etapas/sessões registradas")
        if hasattr(rastreador, 'criar_etapa') or hasattr(rastreador, 'criar_sessao'):
            console.print("2. ➕ Criar nova etapa/sessão")
        console.print("0. 🔙 Voltar")
        
        try:
            opcao = Prompt.ask("Escolha uma opção", choices=["0", "1", "2"], default="0")
            
            if opcao == "0":
                break
            elif opcao == "1":
                # Tentar diferentes nomes de método
                if hasattr(rastreador, 'listar_etapas'):
                    etapas = rastreador.listar_etapas()
                elif hasattr(rastreador, 'obter_todas_as_sessoes'):
                    etapas = rastreador.obter_todas_as_sessoes()
                else:
                    console.print("[red]❌ Método de listagem não encontrado[/red]")
                    continue
                
                if etapas:
                    for etapa in etapas:
                        console.print(f"  - {etapa}")
                else:
                    console.print("[yellow]⚠️ Nenhuma etapa/sessão encontrada[/yellow]")
                    
            elif opcao == "2":
                nome = Prompt.ask("Nome da etapa/sessão")
                descricao = Prompt.ask("Descrição")
                
                if hasattr(rastreador, 'criar_etapa'):
                    resultado = rastreador.criar_etapa(nome, descricao)
                elif hasattr(rastreador, 'criar_sessao'):
                    resultado = rastreador.criar_sessao(nome, descricao)
                else:
                    console.print("[red]❌ Método de criação não encontrado[/red]")
                    continue
                
                console.print(f"[green]✅ Criado: {resultado}[/green]")
                
                # Pausa para o usuário ver o resultado antes de continuar
                input("[dim]Pressione Enter para continuar...[/dim]")
                
        except KeyboardInterrupt:
            console.print("\n[yellow]⚠️ Operação cancelada (Ctrl+C)[/yellow]")
            break
        except Exception as e:
            console.print(f"[red]❌ Erro: {e}[/red]")
            
def listar_etapas(rastreador):
    """Lista todas as etapas registradas"""
    try:
        # Tentar diferentes nomes de método
        if hasattr(rastreador, 'listar_etapas'):
            etapas = rastreador.listar_etapas()
        elif hasattr(rastreador, 'obter_todas_as_sessoes'):
            etapas = rastreador.obter_todas_as_sessoes()
        else:
            console.print("[red]❌ Método de listagem não encontrado[/red]")
            return
        
        if not etapas:
            console.print("[yellow]⚠️ Nenhuma etapa registrada[/yellow]")
            return
        
        console.print("\n[bold]Etapas Registradas:[/bold]")
        for etapa in etapas:
            # Ícone baseado no status
            status_icon = {
                'concluida': '[green]✅[/green]',
                'em_progresso': '[blue]🔄[/blue]',
                'bloqueada': '[red]❌[/red]',
                'pendente': '[yellow]⏳[/yellow]'
            }.get(etapa.status.lower(), '[gray]○[/gray]')
            
            console.print(f"  {status_icon} [{etapa.id}] {etapa.nome} ({etapa.status})")
            console.print(f"    {etapa.descricao}")
            if etapa.responsavel:
                console.print(f"    Responsável: {etapa.responsavel}")
            console.print(f"    Criada em: {etapa.data_criacao}")
            console.print(f"    Última atualização: {etapa.data_atualizacao}")
            if etapa.comentarios:
                console.print(f"    Comentários: {len(etapa.comentarios)}")
    except Exception as e:
        console.print(f"[red]❌ Erro ao listar etapas: {e}[/red]")

def criar_etapa(rastreador):
    """Cria uma nova etapa"""
    try:
        nome = Prompt.ask("Nome da etapa")
        descricao = Prompt.ask("Descrição da etapa")
        responsavel = Prompt.ask("Responsável (opcional)", default="")
        tags_input = Prompt.ask("Tags (separadas por vírgula, opcional)", default="")
        tags = [tag.strip() for tag in tags_input.split(",") if tag.strip()]
        
        # Tentar diferentes nomes de método
        if hasattr(rastreador, 'criar_etapa'):
            etapa = rastreador.criar_etapa(nome, descricao, responsavel, tags)
        elif hasattr(rastreador, 'criar_sessao'):
            etapa = rastreador.criar_sessao(nome, descricao)
        else:
            console.print("[red]❌ Método de criação não encontrado[/red]")
            return
        
        console.print(f"[green]✅ Etapa criada com ID: {etapa.id}[/green]")
    except Exception as e:
        console.print(f"[red]❌ Erro ao criar etapa: {e}[/red]")

def atualizar_status_etapa(rastreador):
    """Atualiza o status de uma etapa"""
    try:
        # Tentar diferentes nomes de método
        if hasattr(rastreador, 'listar_etapas'):
            etapas = rastreador.listar_etapas()
        elif hasattr(rastreador, 'obter_todas_as_sessoes'):
            etapas = rastreador.obter_todas_as_sessoes()
        else:
            console.print("[red]❌ Método de listagem não encontrado[/red]")
            return
        
        if not etapas:
            console.print("[yellow]⚠️ Nenhuma etapa registrada[/yellow]")
            return
        
        # Listar etapas com seus IDs
        console.print("\nEtapas disponíveis:")
        for etapa in etapas:
            status_icon = {
                'concluida': '[green]✅[/green]',
                'em_progresso': '[blue]🔄[/blue]',
                'bloqueada': '[red]❌[/red]',
                'pendente': '[yellow]⏳[/yellow]'
            }.get(etapa.status.lower(), '[gray]○[/gray]')
            console.print(f"  [{etapa.id}] {etapa.nome} {status_icon}")
        
        etapa_id = Prompt.ask("ID da etapa para atualizar")
        novo_status = Prompt.ask(
            "Novo status", 
            choices=["pendente", "em_progresso", "concluida", "bloqueada"],
            default="em_progresso"
        )
        comentario = Prompt.ask("Comentário (opcional)", default="")
        
        # Tentar diferentes nomes de método
        if hasattr(rastreador, 'atualizar_status_etapa'):
            sucesso = rastreador.atualizar_status_etapa(etapa_id, novo_status, comentario)
        elif hasattr(rastreador, 'atualizar_status'):
            sucesso = rastreador.atualizar_status(etapa_id, novo_status)
        else:
            console.print("[red]❌ Método de atualização não encontrado[/red]")
            return
        
        if sucesso:
            console.print("[green]✅ Status atualizado com sucesso![/green]")
        else:
            console.print("[red]❌ Etapa não encontrada[/red]")
    except Exception as e:
        console.print(f"[red]❌ Erro ao atualizar status: {e}[/red]")

def ver_relatorio_progresso(rastreador):
    """Mostra relatório de progresso"""
    try:
        # Tentar diferentes nomes de método
        if hasattr(rastreador, 'gerar_relatorio_progresso'):
            relatorio = rastreador.gerar_relatorio_progresso()
        elif hasattr(rastreador, 'obter_relatorio'):
            relatorio = rastreador.obter_relatorio()
        else:
            console.print("[red]❌ Método de relatório não encontrado[/red]")
            return
        
        console.print("\n[bold]Relatório de Progresso:[/bold]")
        console.print(f"  Progresso: {relatorio['progresso']}%")
        console.print(f"  Total de etapas: {relatorio['total_etapas']}")
        console.print(f"  Concluídas: {relatorio['concluidas']} [green]✅[/green]")
        console.print(f"  Em progresso: {relatorio['em_progresso']} [blue]🔄[/blue]")
        console.print(f"  Bloqueadas: {relatorio['bloqueadas']} [red]❌[/red]")
        console.print(f"  Pendentes: {relatorio['pendentes']} [yellow]⏳[/yellow]")
    except Exception as e:
        console.print(f"[red]❌ Erro ao gerar relatório: {e}[/red]")

def limpar_etapas(rastreador):
    """Limpa todas as etapas"""
    try:
        if Confirm.ask("[red]🗑️ Tem certeza que deseja limpar todas as etapas?[/red]"):
            # Obter todas as etapas atuais
            # Tentar diferentes nomes de método
            if hasattr(rastreador, 'listar_etapas'):
                etapas_atuais = rastreador.listar_etapas()
            elif hasattr(rastreador, 'obter_todas_as_sessoes'):
                etapas_atuais = rastreador.obter_todas_as_sessoes()
            else:
                console.print("[red]❌ Método de listagem não encontrado[/red]")
                return
            
            quantidade = len(etapas_atuais)
            
            # Limpar a lista de etapas
            # Tentar diferentes nomes de método
            if hasattr(rastreador, 'limpar_etapas'):
                rastreador.limpar_etapas()
            elif hasattr(rastreador, 'resetar'):
                rastreador.resetar()
            else:
                # Tentar limpar diretamente
                if hasattr(rastreador, 'etapas'):
                    rastreador.etapas = []
                # Salvar alterações se possível
                if hasattr(rastreador, '_salvar_dados'):
                    rastreador._salvar_dados()
            
            console.print(f"[green]✅ {quantidade} etapas limpas com sucesso![/green]")
        else:
            console.print("[yellow]⚠️ Operação cancelada[/yellow]")
    except Exception as e:
        console.print(f"[red]❌ Erro ao limpar etapas: {e}[/red]")

def status_sistema():
    """Mostra status do sistema"""
    console.print(Panel("[bold cyan]📊 STATUS[/bold cyan]"))
    
    # Verificar Ollama
    try:
        from core.ai_enhancer import AIEnhancer
        enhancer = AIEnhancer()
        if enhancer.is_available():
            console.print("[green]✅ Ollama disponível e conectado![/green]")
        else:
            console.print("[yellow]⚠️ Ollama não disponível[/yellow]")
    except Exception as e:
        console.print(f"[yellow]⚠️ Ollama com problemas: {e}[/yellow]")
    
    # Verificar sistemas
    try:
        from core.auto_doc_system import AutoDocSystem
        console.print("[green]✅ OK[/green] Documentação")
    except Exception as e:
        console.print(f"[red]❌ Documentação com problemas: {e}[/red]")
    
    try:
        from core.file_watcher import FileWatcher
        console.print(f"[green]✅ Encontrado ({FileWatcher.__module__}.{FileWatcher.__name__})[/green] Monitoramento")
    except Exception as e:
        console.print(f"[red]❌ Monitoramento com problemas: {e}[/red]")
    
    try:
        from core.continuidade import RastreadorContinuidade
        console.print("[green]✅ OK[/green] Continuidade")
    except Exception as e:
        console.print(f"[yellow]⚠️ Continuidade com problemas: {e}[/yellow]")
    
    # Pastas importantes
    console.print("\nPastas:")
    pastas = {
        "Documentos": "./auto_doc/outputs/",
        "Auditorias": "./auto_doc/audit_reports/"
    }
    
    for nome, caminho in pastas.items():
        p = Path(caminho)
        if p.exists():
            console.print(f"  [green]📁 {nome}: {caminho}[/green]")
        else:
            console.print(f"  [yellow]📁 {nome}: {caminho} (não existe)[/yellow]")

def verificar_dependencias():
    """Verifica se todas as dependências estão instaladas"""
    dependencias = {
        'watchdog': 'Monitoramento de arquivos',
        'ollama': 'IA local (opcional)',
        'rich': 'Interface terminal',
        'pyyaml': 'Configurações YAML'
    }
    
    console.print("\n[bold]Dependências:[/bold]")
    for pkg, desc in dependencias.items():
        try:
            __import__(pkg.replace('-', '_'))
            console.print(f"  [green]✅ {pkg}[/green] - {desc}")
        except ImportError:
            console.print(f"  [red]❌ {pkg}[/red] - {desc}")

def signal_handler(sig, frame):
    """Handler para sinais do sistema"""
    console.print("\n[blue]👋 Saindo... (sinal recebido)[/blue]")
    sys.exit(0)

def main():
    """Função principal"""
    # Registrar handler para sinais
    signal.signal(signal.SIGINT, signal_handler)
    
    # Forçar flush do console para garantir que a saída apareça
    console.print("[bold green]🚀 Iniciando G.U.I.G.O...[/bold green]")
    
    guigo = GUIGO()
    
    while True:
        try:
            mostrar_menu()
            # Forçar flush do console antes de pedir input
            console.print("[dim]Escolha uma opção abaixo:[/dim]")
            escolha = Prompt.ask("O que quer fazer?", choices=["0", "1", "2", "3", "4"], default="0")
            
            if escolha == "0":
                console.print("[blue]👋 Saindo...[/blue]")
                break
            elif escolha == "1":
                documentar_projeto()
            elif escolha == "2":
                monitorar_projeto()
            elif escolha == "3":
                gerenciar_continuidade()
            elif escolha == "4":
                status_sistema()
                verificar_dependencias()
            else:
                console.print("[red]❌ Opção inválida![/red]")
            
            # Pausa antes de voltar ao menu
            console.print()  # Linha em branco
        except KeyboardInterrupt:
            console.print("\n[blue]👋 Saindo... (Ctrl+C detectado)[/blue]")
            break
        except Exception as e:
            console.print(f"[red]❌ Erro inesperado: {e}[/red]")
            import traceback
            console.print(f"[dim]{traceback.format_exc()}[/dim]")

if __name__ == "__main__":
    main()