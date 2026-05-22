#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔗 INTEGRAÇÃO TURBO MONITOR - Conecta Monitor com ChatContextualTurbo
====================================================================
Integração entre monitoramento e chat contextual avançado
"""

import sys
import json
from pathlib import Path
from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm

console = Console()

class TurboMonitorIntegration:
    """Integração entre monitor e chat turbo"""
    
    def __init__(self):
        self.monitor_data_path = Path("./auto_doc/outputs/monitor_data.json")
        self.chat_turbo = None
        self._initialize_chat_turbo()
    
    def _initialize_chat_turbo(self):
        """Inicializa ChatContextualTurbo"""
        try:
            from chat_contextual_turbo import ChatContextualTurbo
            self.chat_turbo = ChatContextualTurbo()
            console.print("✅ ChatContextualTurbo inicializado", style="green")
        except ImportError:
            console.print("⚠️ ChatContextualTurbo não disponível", style="yellow")
            self.chat_turbo = None
    
    def load_monitor_data(self):
        """Carrega dados do monitoramento"""
        if not self.monitor_data_path.exists():
            console.print("❌ Dados de monitoramento não encontrados", style="red")
            return None
        
        try:
            with open(self.monitor_data_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            console.print(f"❌ Erro ao carregar dados: {e}", style="red")
            return None
    
    def generate_context_for_turbo(self, monitor_data):
        """Gera contexto para ChatContextualTurbo"""
        if not monitor_data:
            return ""
        
        context_parts = []
        
        # Informações gerais
        context_parts.append("# CONTEXTO DE MONITORAMENTO")
        context_parts.append(f"Período: {monitor_data.get('generated_at', 'N/A')}")
        
        # Estatísticas
        stats = monitor_data.get('statistics', {})
        context_parts.append(f"\n## ESTATÍSTICAS")
        context_parts.append(f"Arquivos monitorados: {stats.get('monitored_files', 0)}")
        context_parts.append(f"Total de mudanças: {stats.get('total_changes', 0)}")
        
        # Resumo de mudanças
        summary = monitor_data.get('change_summary', {})
        if summary:
            context_parts.append(f"\n## RESUMO DE MUDANÇAS")
            for change_type, count in summary.items():
                context_parts.append(f"{change_type}: {count}")
        
        # Mudanças recentes
        recent_changes = stats.get('recent_changes', [])
        if recent_changes:
            context_parts.append(f"\n## MUDANÇAS RECENTES")
            for change in recent_changes[-10:]:  # Últimas 10
                context_parts.append(f"- {change['type']} {Path(change['file']).name} ({change['timestamp'][:19]})")
        
        # Recomendações
        recommendations = monitor_data.get('recommendations', [])
        if recommendations:
            context_parts.append(f"\n## RECOMENDAÇÕES")
            for rec in recommendations:
                context_parts.append(f"- {rec}")
        
        return "\n".join(context_parts)
    
    def query_with_monitor_context(self, question):
        """Consulta com contexto de monitoramento"""
        if not self.chat_turbo:
            return "❌ ChatContextualTurbo não disponível"
        
        # Carregar dados de monitoramento
        monitor_data = self.load_monitor_data()
        if not monitor_data:
            return "❌ Dados de monitoramento não disponíveis"
        
        # Gerar contexto
        context = self.generate_context_for_turbo(monitor_data)
        
        # Formular pergunta com contexto
        full_question = f"""{context}

PERGUNTA DO USUÁRIO: {question}

Com base no contexto de monitoramento acima, responda de forma técnica e útil.
Forneça insights sobre padrões de mudança, recomendações e análise de impacto."""

        # Consultar chat turbo
        return self.chat_turbo.query_kobold_turbo(full_question)
    
    def interactive_mode(self):
        """Modo interativo com contexto de monitoramento"""
        console.print(Panel.fit("🔗 TURBO MONITOR - Modo Interativo", style="bold blue"))
        console.print("🤖 Chat com contexto de monitoramento ativo")
        console.print("💡 Pergunte sobre mudanças, padrões ou recomendações")
        console.print("⌨️ Digite 'sair' para encerrar")
        
        while True:
            try:
                question = Prompt.ask("\n💭 Pergunta sobre monitoramento")
                
                if question.lower() in ['sair', 'exit', 'quit']:
                    console.print("👋 Até logo!", style="green")
                    break
                
                if not question.strip():
                    continue
                
                console.print("[dim]🔍 Processando com contexto de monitoramento...[/dim]")
                
                response = self.query_with_monitor_context(question)
                
                console.print("\n" + "="*60)
                console.print(f"## 🤖 Resposta\n\n{response}")
                console.print("="*60)
                
            except KeyboardInterrupt:
                console.print("\n👋 Até logo!", style="green")
                break
            except Exception as e:
                console.print(f"❌ Erro: {e}", style="red")

def main():
    """Função principal"""
    console.print(Panel("""🔗 INTEGRAÇÃO TURBO MONITOR
=======================
Conecta monitoramento com chat contextual avançado

Recursos:
• Contexto de mudanças em tempo real
• Análise de padrões de desenvolvimento
• Recomendações inteligentes
• Insights técnicos avançados
    """, style="bold magenta"))
    
    integration = TurboMonitorIntegration()
    
    # Modo interativo
    integration.interactive_mode()

if __name__ == "__main__":
    main()