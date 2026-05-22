#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🚀 BATCH PROCESSOR INTELIGENTE - Processamento em lotes otimizado
Processa múltiplas pastas com controle inteligente e relatórios
"""

import os
import time
import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.panel import Panel

console = Console()

class IntelligentBatchProcessor:
    """Processador em lotes inteligente"""
    
    def __init__(self):
        from core.auto_doc_system import AutoDocSystem
        self.system = AutoDocSystem()
        self.results = {
            "success": [],
            "failed": [],
            "skipped": [],
            "stats": {
                "total_folders": 0,
                "total_files": 0,
                "total_time": 0,
                "avg_time_per_folder": 0
            }
        }
        
        # Configurações
        self.max_workers = 2  # Processar 2 pastas simultaneamente
        self.delay_between = 3  # Segundos entre pastas
        self.timeout_per_folder = 300  # 5 minutos por pasta
        
    def discover_folders(self, root_path: str, depth: int = 2) -> List[str]:
        """Descobre pastas com código para processar"""
        root = Path(root_path)
        folders = []
        
        if not root.exists():
            return folders
        
        # Padrões de pastas de código
        code_patterns = ["src", "lib", "core", "api", "utils", "scripts", "web"]
        
        with console.status("[bold green]Descobrindo pastas..."):
            for pattern in ["*", "*/*"] * depth:  # Busca recursiva limitada
                for item in root.glob(pattern):
                    if item.is_dir():
                        # Verificar se parece ser código
                        if self._looks_like_code_folder(item):
                            folders.append(str(item))
        
        # Remover duplicados e ordenar
        folders = list(set(folders))
        folders.sort()
        
        return folders
    
    def _looks_like_code_folder(self, folder: Path) -> bool:
        """Verifica se pasta parece conter código"""
        # Ignorar pastas proibidas
        forbidden = {"venv", ".venv", "__pycache__", ".git", "node_modules", "site-packages"}
        if any(part in forbidden for part in folder.parts):
            return False
        
        # Verificar extensões de código
        code_extensions = {".py", ".js", ".ts", ".java", ".cpp", ".h", ".html", ".css", ".md"}
        
        try:
            # Verificar rapidamente alguns arquivos
            for file in folder.iterdir():
                if file.suffix in code_extensions:
                    return True
                
                # Se subpasta, verificar recursivamente limitado
                if file.is_dir() and len(folder.parts) < 5:  # Limitar profundidade
                    if self._looks_like_code_folder(file):
                        return True
        except:
            pass
        
        return False
    
    def process_folder(self, folder_path: str) -> dict:
        """Processa uma única pasta"""
        start_time = time.time()
        result = {
            "folder": folder_path,
            "start_time": datetime.now().isoformat(),
            "success": False,
            "error": None,
            "file_count": 0,
            "processing_time": 0
        }
        
        try:
            console.print(f"📁 Processando: {Path(folder_path).name}", style="cyan")
            
            # Usar o sistema para processar
            self.system.document_selective(folder_path)
            
            # Contar arquivos processados
            output_folder = Path("auto_doc/outputs") / Path(folder_path).name
            if output_folder.exists():
                result["file_count"] = len(list(output_folder.glob("*.md")))
            
            result["success"] = True
            result["processing_time"] = time.time() - start_time
            
            console.print(f"✅ Concluído: {result['file_count']} arquivos ({result['processing_time']:.1f}s)", style="green")
            
        except Exception as e:
            result["success"] = False
            result["error"] = str(e)
            result["processing_time"] = time.time() - start_time
            
            console.print(f"❌ Erro: {e}", style="red")
        
        return result
    
    def process_batch(self, folders: List[str], parallel: bool = True):
        """Processa lote de pastas"""
        start_time = time.time()
        self.results["stats"]["total_folders"] = len(folders)
        
        console.print(Panel(f"🚀 INICIANDO PROCESSAMENTO EM LOTE\n📁 Pastas: {len(folders)}", style="bold blue"))
        
        if parallel and len(folders) > 1:
            self._process_parallel(folders)
        else:
            self._process_sequential(folders)
        
        # Calcular estatísticas
        total_time = time.time() - start_time
        self.results["stats"]["total_time"] = total_time
        
        if len(self.results["success"]) > 0:
            avg_time = sum(r["processing_time"] for r in self.results["success"]) / len(self.results["success"])
            self.results["stats"]["avg_time_per_folder"] = avg_time
        
        # Gerar relatório
        self._generate_report()
    
    def _process_sequential(self, folders: List[str]):
        """Processa sequencialmente"""
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        ) as progress:
            
            task = progress.add_task("[cyan]Processando...", total=len(folders))
            
            for folder in folders:
                result = self.process_folder(folder)
                
                if result["success"]:
                    self.results["success"].append(result)
                else:
                    self.results["failed"].append(result)
                
                progress.advance(task)
                
                # Pequena pausa entre pastas
                if folder != folders[-1]:
                    time.sleep(self.delay_between)
    
    def _process_parallel(self, folders: List[str]):
        """Processa em paralelo"""
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Enviar todas as tarefas
            future_to_folder = {
                executor.submit(self.process_folder, folder): folder 
                for folder in folders
            }
            
            # Monitorar progresso
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            ) as progress:
                
                task = progress.add_task("[cyan]Processando em paralelo...", total=len(folders))
                
                for future in as_completed(future_to_folder):
                    result = future.result()
                    
                    if result["success"]:
                        self.results["success"].append(result)
                    else:
                        self.results["failed"].append(result)
                    
                    progress.advance(task)
    
    def _generate_report(self):
        """Gera relatório do processamento"""
        console.print("\n" + "="*60)
        console.print(Panel("📊 RELATÓRIO DO PROCESSAMENTO EM LOTE", style="bold green"))
        
        # Tabela de resumo
        table = Table(title="Resumo")
        table.add_column("Métrica", style="cyan")
        table.add_column("Valor", style="green")
        
        stats = self.results["stats"]
        table.add_row("Pastas totais", str(stats["total_folders"]))
        table.add_row("Pastas processadas", str(len(self.results["success"])))
        table.add_row("Pastas com erro", str(len(self.results["failed"])))
        table.add_row("Tempo total", f"{stats['total_time']:.1f}s")
        table.add_row("Tempo médio/pasta", f"{stats.get('avg_time_per_folder', 0):.1f}s")
        
        console.print(table)
        
        # Detalhes das pastas processadas
        if self.results["success"]:
            console.print("\n✅ Pastas processadas com sucesso:", style="bold")
            for result in self.results["success"][:10]:  # Mostrar apenas 10
                folder_name = Path(result["folder"]).name
                console.print(f"  • {folder_name}: {result['file_count']} arquivos ({result['processing_time']:.1f}s)")
        
        # Erros
        if self.results["failed"]:
            console.print("\n❌ Pastas com erro:", style="bold red")
            for result in self.results["failed"]:
                folder_name = Path(result["folder"]).name
                console.print(f"  • {folder_name}: {result['error']}")
        
        # Salvar relatório JSON
        report_file = Path("auto_doc/relatorios") / f"batch_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        report_file.parent.mkdir(exist_ok=True)
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        
        console.print(f"\n📄 Relatório salvo em: {report_file}", style="green")
        
        # Sugestões
        console.print("\n💡 PRÓXIMOS PASSOS SUGERIDOS:", style="bold yellow")
        if len(self.results["failed"]) > 0:
            console.print("  1. Processe as pastas com erro individualmente")
        console.print("  2. Use 'ai_system_interface.py' para analisar resultados")
        console.print("  3. Revise os documentos em auto_doc/outputs/")
        console.print("  4. Otimize configurações no templates/config.json")

def main():
    """Interface principal"""
    console.print(Panel("🚀 PROCESSADOR EM LOTE INTELIGENTE", style="bold blue"))
    
    processor = IntelligentBatchProcessor()
    
    # Descobrir pastas automaticamente
    root_path = input("Caminho raiz para descobrir pastas (ENTER para ScriptFlow): ").strip()
    if not root_path:
        root_path = r"C:\Projetos\scriptflow_finalizacao_projeto"
    
    console.print(f"🔍 Descobrindo pastas em: {root_path}")
    folders = processor.discover_folders(root_path, depth=2)
    
    if not folders:
        console.print("❌ Nenhuma pasta de código encontrada!", style="red")
        return
    
    console.print(f"📁 Encontradas {len(folders)} pastas:")
    for folder in folders[:20]:  # Mostrar até 20
        console.print(f"  • {Path(folder).name}")
    
    if len(folders) > 20:
        console.print(f"  ... e mais {len(folders) - 20} pastas")
    
    # Perguntar como processar
    console.print("\n🔧 Como processar?")
    console.print("  1. Sequencial (mais seguro)")
    console.print("  2. Paralelo (mais rápido)")
    console.print("  3. Apenas pastas específicas")
    
    choice = input("\n👉 Escolha (1-3): ").strip()
    
    if choice == "3":
        # Selecionar pastas específicas
        console.print("\n📋 Selecione pastas (números separados por vírgula):")
        for i, folder in enumerate(folders, 1):
            console.print(f"  {i:2}. {Path(folder).name}")
        
        selection = input("\n👉 Números: ").strip()
        selected_indices = [int(s.strip()) - 1 for s in selection.split(",") if s.strip().isdigit()]
        selected_folders = [folders[i] for i in selected_indices if 0 <= i < len(folders)]
        
        if not selected_folders:
            console.print("❌ Nenhuma pasta selecionada!", style="red")
            return
        
        folders = selected_folders
    
    # Confirmar
    console.print(f"\n🎯 Vai processar {len(folders)} pastas")
    confirm = input("Confirmar? (s/N): ").strip().lower()
    
    if confirm != "s":
        console.print("❌ Cancelado", style="red")
        return
    
    # Processar
    parallel = (choice == "2")
    processor.process_batch(folders, parallel=parallel)

if __name__ == "__main__":
    main()