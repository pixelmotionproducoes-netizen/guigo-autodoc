#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔍 G.U.I.G.O Debugger - Sistema de Debug e Monitoramento
======================================================

Monitora ciclos de execução, performance e gargalos do sistema.
"""

import time
import json
import os
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
from functools import wraps
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()

class ExecutionCycle:
    """Representa um ciclo de execução"""
    
    def __init__(self, cycle_id: str, description: str):
        self.cycle_id = cycle_id
        self.description = description
        self.start_time = time.time()
        self.end_time = None
        self.duration = 0
        self.steps = []
        self.errors = []
        self.warnings = []
        self.metadata = {}
    
    def add_step(self, step_name: str, duration: float = 0, metadata: Dict = None):
        """Adiciona um passo ao ciclo"""
        step = {
            "name": step_name,
            "duration": duration,
            "timestamp": time.time(),
            "metadata": metadata or {}
        }
        self.steps.append(step)
    
    def add_error(self, error_msg: str, step_name: str = None):
        """Registra um erro no ciclo"""
        error = {
            "message": error_msg,
            "step": step_name,
            "timestamp": time.time()
        }
        self.errors.append(error)
    
    def add_warning(self, warning_msg: str, step_name: str = None):
        """Registra um aviso no ciclo"""
        warning = {
            "message": warning_msg,
            "step": step_name,
            "timestamp": time.time()
        }
        self.warnings.append(warning)
    
    def finish(self):
        """Finaliza o ciclo de execução"""
        self.end_time = time.time()
        self.duration = self.end_time - self.start_time
    
    def to_dict(self) -> Dict:
        """Converte para dicionário para serialização"""
        return {
            "cycle_id": self.cycle_id,
            "description": self.description,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration": self.duration,
            "steps": self.steps,
            "errors": self.errors,
            "warnings": self.warnings,
            "metadata": self.metadata
        }

class GUGODebugger:
    """Sistema principal de debug do G.U.I.G.O"""
    
    def __init__(self, log_path: str = "./auto_doc/debug_logs"):
        self.log_path = Path(log_path)
        self.log_path.mkdir(exist_ok=True, parents=True)
        self.current_cycle = None
        self.cycle_history = []
        self.is_active = False
        
    def start_cycle(self, cycle_id: str, description: str) -> ExecutionCycle:
        """Inicia um novo ciclo de execução"""
        self.current_cycle = ExecutionCycle(cycle_id, description)
        self.is_active = True
        console.print(f"🔍 [bold blue]Iniciando ciclo:[/bold blue] {description}", style="blue")
        return self.current_cycle
    
    def end_cycle(self):
        """Finaliza o ciclo atual"""
        if self.current_cycle:
            self.current_cycle.finish()
            self.cycle_history.append(self.current_cycle)
            
            # Salvar log
            self._save_cycle_log(self.current_cycle)
            
            # Mostrar resumo
            self._show_cycle_summary(self.current_cycle)
            
            self.current_cycle = None
            self.is_active = False
    
    def _save_cycle_log(self, cycle: ExecutionCycle):
        """Salva log do ciclo em arquivo"""
        timestamp = datetime.fromtimestamp(cycle.start_time).strftime("%Y%m%d_%H%M%S")
        log_file = self.log_path / f"cycle_{cycle.cycle_id}_{timestamp}.json"
        
        try:
            with open(log_file, 'w', encoding='utf-8') as f:
                json.dump(cycle.to_dict(), f, indent=2, ensure_ascii=False)
        except Exception as e:
            console.print(f"⚠️ Erro salvando log: {e}", style="yellow")
    
    def _show_cycle_summary(self, cycle: ExecutionCycle):
        """Mostra resumo do ciclo"""
        table = Table(title=f"📊 Resumo do Ciclo: {cycle.description}")
        table.add_column("Métrica", style="cyan")
        table.add_column("Valor", style="green")
        
        table.add_row("Duração Total", f"{cycle.duration:.2f}s")
        table.add_row("Passos Executados", str(len(cycle.steps)))
        table.add_row("Erros", str(len(cycle.errors)))
        table.add_row("Avisos", str(len(cycle.warnings)))
        
        console.print(table)
        
        # Mostrar erros se houver
        if cycle.errors:
            error_table = Table(title="❌ Erros Encontrados")
            error_table.add_column("Passo", style="red")
            error_table.add_column("Erro", style="yellow")
            
            for error in cycle.errors[:5]:  # Limitar para não sobrecarregar
                error_table.add_row(error["step"] or "Desconhecido", error["message"])
            
            console.print(error_table)
    
    def step(self, step_name: str):
        """Decorator para monitorar passos de execução"""
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                if not self.is_active:
                    return func(*args, **kwargs)
                
                start_time = time.time()
                try:
                    result = func(*args, **kwargs)
                    duration = time.time() - start_time
                    
                    if self.current_cycle:
                        self.current_cycle.add_step(step_name, duration)
                    
                    return result
                except Exception as e:
                    duration = time.time() - start_time
                    if self.current_cycle:
                        self.current_cycle.add_error(str(e), step_name)
                        self.current_cycle.add_step(step_name, duration)
                    raise
            return wrapper
        return decorator
    
    def monitor_performance(self, func_name: str, threshold: float = 1.0):
        """Decorator para monitorar performance"""
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                start_time = time.time()
                result = func(*args, **kwargs)
                duration = time.time() - start_time
                
                if duration > threshold:
                    warning_msg = f"Função {func_name} demorou {duration:.2f}s (limite: {threshold}s)"
                    if self.current_cycle:
                        self.current_cycle.add_warning(warning_msg, func_name)
                    console.print(f"⚠️ {warning_msg}", style="yellow")
                
                return result
            return wrapper
        return decorator
    
    def get_performance_report(self) -> Dict[str, Any]:
        """Gera relatório de performance"""
        if not self.cycle_history:
            return {"message": "Nenhum ciclo registrado"}
        
        total_duration = sum(cycle.duration for cycle in self.cycle_history)
        total_cycles = len(self.cycle_history)
        avg_duration = total_duration / total_cycles if total_cycles > 0 else 0
        
        # Analisar passos mais lentos
        slow_steps = []
        for cycle in self.cycle_history:
            for step in cycle.steps:
                if step["duration"] > 1.0:  # Mais de 1 segundo
                    slow_steps.append({
                        "cycle": cycle.cycle_id,
                        "step": step["name"],
                        "duration": step["duration"]
                    })
        
        return {
            "total_cycles": total_cycles,
            "total_duration": total_duration,
            "average_duration": avg_duration,
            "slow_steps": sorted(slow_steps, key=lambda x: x["duration"], reverse=True)[:10],
            "total_errors": sum(len(cycle.errors) for cycle in self.cycle_history),
            "total_warnings": sum(len(cycle.warnings) for cycle in self.cycle_history)
        }
    
    def show_performance_dashboard(self):
        """Mostra dashboard de performance"""
        report = self.get_performance_report()
        
        if "message" in report:
            console.print(report["message"], style="yellow")
            return
        
        # Dashboard principal
        dashboard = Table(title="📈 Dashboard de Performance do G.U.I.G.O")
        dashboard.add_column("Métrica", style="cyan")
        dashboard.add_column("Valor", style="green")
        
        dashboard.add_row("Ciclos Executados", str(report["total_cycles"]))
        dashboard.add_row("Tempo Total", f"{report['total_duration']:.2f}s")
        dashboard.add_row("Tempo Médio", f"{report['average_duration']:.2f}s")
        dashboard.add_row("Erros Totais", str(report["total_errors"]))
        dashboard.add_row("Avisos Totais", str(report["total_warnings"]))
        
        console.print(dashboard)
        
        # Passos lentos
        if report["slow_steps"]:
            slow_table = Table(title="🐢 Passos Mais Lentos")
            slow_table.add_column("Ciclo", style="blue")
            slow_table.add_column("Passo", style="yellow")
            slow_table.add_column("Duração", style="red")
            
            for step in report["slow_steps"][:10]:
                slow_table.add_row(
                    step["cycle"],
                    step["step"],
                    f"{step['duration']:.2f}s"
                )
            
            console.print(slow_table)

# Instância global do debugger
debugger = GUGODebugger()

# Funções auxiliares para uso fácil
def start_debug_cycle(cycle_id: str, description: str):
    """Inicia ciclo de debug"""
    return debugger.start_cycle(cycle_id, description)

def end_debug_cycle():
    """Finaliza ciclo de debug"""
    debugger.end_cycle()

def debug_step(step_name: str):
    """Decorator para passos de debug"""
    return debugger.step(step_name)

def monitor_performance(func_name: str, threshold: float = 1.0):
    """Decorator para monitorar performance"""
    return debugger.monitor_performance(func_name, threshold)

def show_performance_dashboard():
    """Mostra dashboard de performance"""
    debugger.show_performance_dashboard()