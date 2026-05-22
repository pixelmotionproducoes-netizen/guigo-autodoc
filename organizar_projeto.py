#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
📁 Ferramenta de Organização de Projeto - G.U.I.G.O
=================================================

Analisa e sugere melhorias na organização do projeto.
"""

import os
import json
from pathlib import Path
from collections import defaultdict
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.tree import Tree

console = Console()

def analisar_estrutura_projeto(caminho_projeto):
    """Analisa a estrutura do projeto e retorna estatísticas."""
    estatisticas = {
        "total_arquivos": 0,
        "total_pastas": 0,
        "extensoes": defaultdict(int),
        "arquivos_por_pasta": defaultdict(int),
        "arquivos_grandes": [],  # Arquivos > 500KB
        "arquivos_muito_grandes": [],  # Arquivos > 1MB
    }
    
    caminho_projeto = Path(caminho_projeto)
    
    if not caminho_projeto.exists():
        console.print(f"[red]❌ Caminho não encontrado: {caminho_projeto}[/red]")
        return estatisticas
    
    for root, dirs, files in os.walk(caminho_projeto):
        # Ignorar pastas de ambiente virtual e cache
        dirs[:] = [d for d in dirs if d not in {'.git', '__pycache__', '.venv', 'venv', 'node_modules', '.vscode', '.idea'}]
        
        pasta_relativa = Path(root).relative_to(caminho_projeto)
        estatisticas["total_pastas"] += 1
        estatisticas["arquivos_por_pasta"][str(pasta_relativa)] = len(files)
        
        for file in files:
            estatisticas["total_arquivos"] += 1
            caminho_arquivo = Path(root) / file
            
            # Contar extensões
            extensao = caminho_arquivo.suffix.lower()
            estatisticas["extensoes"][extensao] += 1
            
            # Verificar tamanho dos arquivos
            try:
                tamanho = caminho_arquivo.stat().st_size
                if tamanho > 1024 * 1024:  # 1MB
                    estatisticas["arquivos_muito_grandes"].append((str(caminho_arquivo.relative_to(caminho_projeto)), tamanho))
                elif tamanho > 500 * 1024:  # 500KB
                    estatisticas["arquivos_grandes"].append((str(caminho_arquivo.relative_to(caminho_projeto)), tamanho))
            except Exception:
                pass  # Ignorar erros de acesso ao arquivo
    
    return estatisticas

def mostrar_estrutura_arvore(caminho_projeto, max_depth=3):
    """Mostra a estrutura do projeto em formato de árvore."""
    caminho_projeto = Path(caminho_projeto)
    
    if not caminho_projeto.exists():
        console.print(f"[red]❌ Caminho não encontrado: {caminho_projeto}[/red]")
        return
    
    tree = Tree(f"[bold blue]{caminho_projeto.name}[/bold blue]")
    
    def adicionar_para_arvore(diretorio, no_arvore, profundidade=0):
        if profundidade >= max_depth:
            return
            
        try:
            itens = list(diretorio.iterdir())
            # Filtrar pastas especiais
            itens = [i for i in itens if not i.name.startswith('.') and i.name not in {'__pycache__', '.git', 'venv', '.venv', 'node_modules'}]
            
            # Separar arquivos e pastas
            pastas = [i for i in itens if i.is_dir()]
            arquivos = [i for i in itens if i.is_file()]
            
            # Adicionar pastas
            for pasta in sorted(pastas):
                no_pasta = no_arvore.add(f"[bold yellow]{pasta.name}/[/bold yellow]")
                adicionar_para_arvore(pasta, no_pasta, profundidade + 1)
            
            # Adicionar arquivos (limitar para não sobrecarregar)
            for arquivo in sorted(arquivos)[:10]:  # Limitar a 10 arquivos
                no_arvore.add(f"[green]{arquivo.name}[/green]")
                
            if len(arquivos) > 10:
                no_arvore.add(f"[dim]... e mais {len(arquivos) - 10} arquivos[/dim]")
                
        except Exception as e:
            no_arvore.add(f"[red]Erro ao ler: {e}[/red]")
    
    adicionar_para_arvore(caminho_projeto, tree)
    console.print(tree)

def sugerir_organizacao(estatisticas):
    """Sugere melhorias na organização do projeto."""
    sugestoes = []
    
    # Verificar número de arquivos Python
    arquivos_py = estatisticas["extensoes"].get(".py", 0)
    if arquivos_py > 20 and "core" not in estatisticas["arquivos_por_pasta"]:
        sugestoes.append("📁 Criar uma pasta 'core' para módulos principais do sistema")
    
    # Verificar arquivos de configuração
    configs = estatisticas["extensoes"].get(".json", 0) + estatisticas["extensoes"].get(".yaml", 0) + estatisticas["extensoes"].get(".yml", 0)
    if configs > 3:
        sugestoes.append("⚙️  Criar uma pasta 'config' para arquivos de configuração")
    
    # Verificar arquivos de documentação
    docs = estatisticas["extensoes"].get(".md", 0) + estatisticas["extensoes"].get(".txt", 0)
    if docs > 5:
        sugestoes.append("📚 Criar uma pasta 'docs' para documentação")
    
    # Verificar arquivos grandes
    if estatisticas["arquivos_muito_grandes"]:
        sugestoes.append("🐘 Dividir arquivos muito grandes (>1MB) em módulos menores")
    
    # Verificar número total de arquivos
    if estatisticas["total_arquivos"] > 50 and estatisticas["total_pastas"] < 5:
        sugestoes.append("📂 Organizar arquivos em pastas temáticas (ex: utils, models, views, tests)")
    
    # Verificar arquivos temporários ou de backup
    temporarios = [ext for ext in estatisticas["extensoes"] if ext in {".tmp", ".bak", ".backup"}]
    if temporarios:
        sugestoes.append("🗑️  Remover arquivos temporários e backups")
    
    # Verificar arquivos duplicados (cópias)
    if any("copy" in str(arq).lower() for arq, _ in estatisticas["arquivos_grandes"] + estatisticas["arquivos_muito_grandes"]):
        sugestoes.append("🔄 Remover arquivos duplicados ou cópias desnecessárias")
    
    return sugestoes

def main():
    """Função principal."""
    console.print(Panel.fit("📁 [bold blue]Analisador de Estrutura de Projeto[/bold blue]", border_style="blue"))
    
    # Caminho do projeto scanner_universal
    caminho_projeto = "C:\\Projetos\\scanner_universal_"
    
    console.print(f"[cyan]Analisando projeto: {caminho_projeto}[/cyan]\n")
    
    # Analisar estrutura
    estatisticas = analisar_estrutura_projeto(caminho_projeto)
    
    # Mostrar estatísticas
    table = Table(title="📊 Estatísticas do Projeto")
    table.add_column("Categoria", style="cyan")
    table.add_column("Quantidade", style="green")
    
    table.add_row("Total de Arquivos", str(estatisticas["total_arquivos"]))
    table.add_row("Total de Pastas", str(estatisticas["total_pastas"]))
    table.add_row("Arquivos Python (.py)", str(estatisticas["extensoes"].get(".py", 0)))
    table.add_row("Arquivos JSON", str(estatisticas["extensoes"].get(".json", 0)))
    table.add_row("Arquivos Markdown (.md)", str(estatisticas["extensoes"].get(".md", 0)))
    
    console.print(table)
    
    # Mostrar estrutura em árvore
    console.print("\n[bold]📂 Estrutura do Projeto:[/bold]")
    mostrar_estrutura_arvore(caminho_projeto, max_depth=3)
    
    # Mostrar extensões mais comuns
    console.print("\n[bold]🔤 Extensões de Arquivo Mais Comuns:[/bold]")
    ext_table = Table()
    ext_table.add_column("Extensão", style="yellow")
    ext_table.add_column("Quantidade", style="green")
    
    extensoes_ordenadas = sorted(estatisticas["extensoes"].items(), key=lambda x: x[1], reverse=True)[:10]
    for ext, count in extensoes_ordenadas:
        ext_table.add_row(ext if ext else "[sem extensão]", str(count))
    
    console.print(ext_table)
    
    # Mostrar arquivos grandes
    if estatisticas["arquivos_muito_grandes"] or estatisticas["arquivos_grandes"]:
        console.print("\n[bold]🐘 Arquivos Grandes:[/bold]")
        size_table = Table()
        size_table.add_column("Arquivo", style="red")
        size_table.add_column("Tamanho", style="yellow")
        
        # Combinar e ordenar por tamanho
        arquivos_grandes = estatisticas["arquivos_muito_grandes"] + estatisticas["arquivos_grandes"]
        arquivos_grandes.sort(key=lambda x: x[1], reverse=True)
        
        for arquivo, tamanho in arquivos_grandes[:10]:  # Mostrar os 10 maiores
            tamanho_mb = tamanho / (1024 * 1024)
            size_table.add_row(arquivo, f"{tamanho_mb:.2f} MB")
        
        console.print(size_table)
    
    # Sugerir melhorias
    sugestoes = sugerir_organizacao(estatisticas)
    if sugestoes:
        console.print("\n[bold]💡 Sugestões de Organização:[/bold]")
        for i, sugestao in enumerate(sugestoes, 1):
            console.print(f"{i}. {sugestao}")
    else:
        console.print("\n[green]✅ A estrutura do projeto parece bem organizada![/green]")

if __name__ == "__main__":
    main()