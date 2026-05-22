#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
⚙️ AutoDoc System - Sistema Principal de Coordenação
===================================================

Coordena todas as funcionalidades do AutoDoc Pro.
"""

import os
import json
import re
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path
from rich.console import Console
from rich.panel import Panel

# Importações ajustadas para funcionar via CMD
from core import safe_makedirs, is_forbidden_path, sanitize_name
from core.config import ConfigManager
from core.analyzer import CodeAnalyzer
from core.ai_enhancer import AIEnhancer
from core.file_watcher import FileWatcher
from core.code_miner import CodeMiner
from core.debugger import debugger, debug_step, start_debug_cycle, end_debug_cycle

# 🔧 Import do Ollama Keeper
try:
    from core.ollama_keeper import initialize_ollama_keeper, start_ollama_keeper, stop_ollama_keeper
    OLLAMA_KEEPER_AVAILABLE = True
except ImportError:
    OLLAMA_KEEPER_AVAILABLE = False
    print("⚠️ Ollama Keeper não encontrado - continuar sem keep-alive")

class AutoDocSystem:
    def __init__(self, config_path: Optional[str] = None):
        self.console = Console()
        self.config_manager = ConfigManager(config_path) if hasattr(ConfigManager, "__init__") else None
        self.enhancer = AIEnhancer(config_path)
        # Inicializar componentes principais
        self.analyzer = CodeAnalyzer(config_path)
        self.miner = CodeMiner(config_path)
        # base outputs
        self.outputs_base = Path(self.config_manager.get_output_path() if self.config_manager and hasattr(self.config_manager, "get_output_path") else "./auto_doc/outputs")
        safe_makedirs(str(self.outputs_base), exist_ok=True)

        # 🔧 Inicializar Ollama Keeper se IA estiver habilitada
        self.ollama_keeper = None
        try:
            # ✅ USAR O CONFIG DIRETAMENTE COMO NO CÓDIGO ORIGINAL
            ai_settings = self.config_manager.config.get("ai_settings", {})
            ollama_enabled = ai_settings.get("ollama_enabled", False)
            
            if OLLAMA_KEEPER_AVAILABLE and ollama_enabled:
                self.ollama_keeper = initialize_ollama_keeper(
                    model=ai_settings.get("ollama_model", "phi3:14b"),
                    url=ai_settings.get("ollama_url", "http://localhost:11434")
                )
                start_ollama_keeper()
                self.console.print("🛡️ Ollama Keeper ativado - mantendo conexão ativa", style="bold green")
        except Exception as e:
            self.console.print(f"⚠️ Erro ao configurar Ollama Keeper: {e}", style="yellow")
    
    @debug_step("Processar Todos os Arquivos")
    def process_all_files(self):
        """Processa todos os arquivos configurados"""
        cycle = start_debug_cycle("process_all_files", "Processamento completo de todos os arquivos")
        
        try:
            self.console.print(Panel("🔄 PROCESSANDO TODOS OS ARQUIVOS", style="blue"))
            
            watch_paths = self.config_manager.get_watch_paths()
            if not watch_paths:
                self.console.print("⚠️ Nenhum caminho configurado", style="yellow")
                return
            
            self.analyzer.process_all_files(self.enhancer)
            self.console.print("✅ Processamento concluíído!", style="green")
            
        except Exception as e:
            if cycle:
                cycle.add_error(str(e), "process_all_files")
            self.console.print(f"❌ Erro: {e}", style="red")
        finally:
            end_debug_cycle()
    
    @debug_step("Iniciar Monitoramento")
    def start_file_watcher(self):
        """Inicia o monitoramento de arquivos"""
        cycle = start_debug_cycle("file_watcher", "Monitoramento em tempo real de arquivos")
        
        try:
            self.console.print(Panel("📡 INICIANDO MONITORAMENTO", style="green"))
            
            watch_paths = self.config_manager.get_watch_paths()
            if not watch_paths:
                self.console.print("⚠️ Nenhum caminho configurado", style="yellow")
                return
            
            # Criar e iniciar watcher
            watcher = FileWatcher(None, self.analyzer, self.enhancer)
            watcher.start_watching(watch_paths)
            
        except Exception as e:
            if cycle:
                cycle.add_error(str(e), "start_file_watcher")
            self.console.print(f"❌ Erro no monitoramento: {e}", style="red")
        finally:
            end_debug_cycle()
    
    @debug_step("Gerar Insights de Código")
    def generate_code_insights(self):
        """Gera insights avançados da base de código"""
        cycle = start_debug_cycle("code_insights", "Geração de insights da base de código")
        
        try:
            self.console.print(Panel("⛏️ MINERANDO INSIGHTS DA BASE DE CÓDIGO", style="magenta"))
            
            watch_paths = self.config_manager.get_watch_paths()
            if not watch_paths:
                self.console.print("⚠️ Nenhum caminho configurado", style="yellow")
                return
            
            insights = self.miner.mine_codebase(watch_paths)
            self._display_insights(insights)
            self._save_insights(insights)
            
        except Exception as e:
            if cycle:
                cycle.add_error(str(e), "generate_code_insights")
            self.console.print(f"❌ Erro: {e}", style="red")
        finally:
            end_debug_cycle()
    
    def _display_insights(self, insights: Dict[str, Any]):
        """Exibe insights formatados"""
        # Resumo
        summary = insights.get("summary", {})
        self.console.print("\n📊 RESUMO DA BASE DE CÓDIGO:", style="bold cyan")
        self.console.print(f"   📁 Arquivos: {summary.get('total_files', 0)}")
        self.console.print(f"   📏 Linhas: {summary.get('total_lines', 0)}")
        if "average_lines_per_file" in summary:
            self.console.print(f"   📊 Média de linhas por arquivo: {summary['average_lines_per_file']}")
        
        # Linguagens
        languages = summary.get("languages", {})
        if languages:
            self.console.print("\n🔤 LINGUAGENS DETECTADAS:", style="bold blue")
            for lang, count in languages.items():
                self.console.print(f"   {lang}: {count} arquivos")
        
        # Componentes
        components = insights.get("components", [])
        if components:
            self.console.print(f"\n🧩 COMPONENTES IDENTIFICADOS ({len(components)}):", style="bold green")
            for component in components[:10]:  # Limitar para não sobrecarregar
                self.console.print(f"   • {component.get('type', 'desconhecido')}: {component.get('name', 'sem nome')}")
            if len(components) > 10:
                self.console.print(f"   ... e mais {len(components) - 10} componentes", style="dim")
        
        # Padrões
        patterns = insights.get("patterns", [])
        if patterns:
            self.console.print("\n🎨 PADRÕES IDENTIFICADOS:", style="bold yellow")
            for pattern in patterns:
                self.console.print(f"   • {pattern}")
        
        # Recomendações
        recommendations = insights.get("recommendations", [])
        if recommendations:
            self.console.print("\n💡 RECOMENDAÇÕES:", style="bold magenta")
            for rec in recommendations:
                self.console.print(f"   • {rec}")
    
    def _save_insights(self, insights: Dict[str, Any]):
        """Salva insights em arquivo"""
        try:
            output_path = self.config_manager.get_output_path()
            insights_path = os.path.join(output_path, "insights.json")
            os.makedirs(os.path.dirname(insights_path), exist_ok=True)
            
            with open(insights_path, 'w', encoding='utf-8') as f:
                json.dump(insights, f, indent=2, ensure_ascii=False)
            
            self.console.print(f"\n✅ Insights salvos em: {insights_path}", style="green")
        except Exception as e:
            self.console.print(f"❌ Erro ao salvar insights: {e}", style="red")
    
    def get_system_status(self) -> Dict[str, Any]:
        """Obtém status do sistema"""
        return {
            "ollama_connected": self.enhancer._check_ollama_connection(),
            "ollama_model": self.enhancer.model,
            "watch_paths": self.config_manager.get_watch_paths(),
            "output_path": self.config_manager.get_output_path(),
            "versioned_output": self.config_manager.config.get("output_settings", {}).get("versioned", True)
        }
    
    @debug_step("Processar Pastas Selecionadas")
    def process_selected_folders(self, folder_paths):
        """Processa pastas selecionadas e salva em pastas organizadas - ESTRUTURA SEGURA"""
        cycle = start_debug_cycle("selected_folders", f"Processamento de {len(folder_paths)} pastas selecionadas")
        
        try:
            from datetime import datetime
            import os
            import json
            import re
            
            # Criar nome amigável ÚNICO
            def _create_friendly_folder_name(paths):
                folder_names = []
                for path in paths:
                    name = os.path.basename(path.rstrip('/\\'))
                    clean_name = re.sub(r'[^a-zA-Z0-9_]', '_', name)
                    clean_name = re.sub(r'_+', '_', clean_name)
                    folder_names.append(clean_name)
                
                if len(folder_names) == 1:
                    base_name = folder_names[0]
                elif len(folder_names) <= 3:
                    base_name = "_e_".join(folder_names)
                else:
                    base_name = f"{folder_names[0]}_e_{len(folder_names)-1}_outros"
                
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")  # ✅ TIMESTAMP PRECISO
                return f"session_{base_name}_{timestamp}"  # ✅ PREFIXO ÚNICO
        
            friendly_name = _create_friendly_folder_name(folder_paths)
            
            # ✅ CAMINHO FIXO E GARANTIDO - SEMPRE DENTRO DE auto_doc/outputs
            outputs_base = "./auto_doc/outputs"
            organized_path = os.path.join(outputs_base, friendly_name)
            os.makedirs(organized_path, exist_ok=True)
            
            # Salvar informações da execução DENTRO da pasta organizada
            execution_info = {
                "executed_at": datetime.now().isoformat(),
                "folders_processed": folder_paths,
                "folder_names": [os.path.basename(path) for path in folder_paths],
                "friendly_name": friendly_name,
                "total_folders": len(folder_paths)
            }
            
            info_file = os.path.join(organized_path, "info_execucao.json")
            with open(info_file, 'w', encoding='utf-8') as f:
                json.dump(execution_info, f, indent=2, ensure_ascii=False)
            
            # ✅ TAMBÉM SALVAR UM RELATÓRIO RESUMIDO NA PASTA PRINCIPAL
            summary_info = {
                "friendly_name": friendly_name,
                "executed_at": execution_info["executed_at"],
                "folders": execution_info["folder_names"],
                "total_folders": execution_info["total_folders"]
            }
            
            summary_file = os.path.join(outputs_base, f"relatorio_{friendly_name}.json")
            with open(summary_file, 'w', encoding='utf-8') as f:
                json.dump(summary_info, f, indent=2, ensure_ascii=False)
            
            # ✅ SOLUÇÃO SEGURA: CRIAR CONFIGURAÇÃO TEMPORÁRIA COM EXCLUSÕES RÍGIDAS
            self.console.print(f"🔄 Processando {len(folder_paths)} pasta(s)...", style="blue")
            
            # Criar configuração temporária
            temp_config_path = os.path.join(organized_path, "session_config.json")
            
            # Copiar e modificar configuração
            temp_config = self.config_manager.config.copy()
            temp_config["output_path"] = organized_path
            temp_config["watch_paths"] = folder_paths
            
            # ✅ ADICIONAR EXCLUSÕES ABSOLUTAS PARA EVITAR QUALQUER CONFLITO
            exclude_patterns = temp_config.get("exclude_patterns", [])
            exclude_patterns.extend([
                "*_doc.md", "info_execucao.json", "relatorio_*.json",
                "session_config.json", "temp_*", "*session*",
                "outputs/*", "auto_doc/outputs/*",
                "*_2025*", "*_2024*", "*session_*"
            ])
            temp_config["exclude_patterns"] = list(set(exclude_patterns))
            
            # Salvar configuração temporária
            with open(temp_config_path, 'w', encoding='utf-8') as f:
                json.dump(temp_config, f, indent=2, ensure_ascii=False)
            
            # Criar instâncias temporárias isoladas
            temp_analyzer = CodeAnalyzer(temp_config_path)
            temp_enhancer = AIEnhancer(temp_config_path)
            
            # Processar arquivos
            temp_analyzer.process_all_files(temp_enhancer)
            
            self.console.print(f"✅ Documentação salva em: {friendly_name}/", style="green")
            self.console.print(f"📄 Relatórios salvos: info_execucao.json e relatorio_{friendly_name}.json", style="green")
            
        except Exception as e:
            if cycle:
                cycle.add_error(str(e), "process_selected_folders")
            self.console.print(f"❌ Erro no processamento: {e}", style="red")
        finally:
            # Limpar configuração temporária com delay garantido
            import time
            time.sleep(1)
            temp_config_path = os.path.join(organized_path, "session_config.json")
            if os.path.exists(temp_config_path):
                try:
                    os.remove(temp_config_path)
                except:
                    pass
            end_debug_cycle()
    
    @debug_step("Documentação Seletiva")
    def document_selective(self, target_path: str):
        """Varre target_path e gera documentação por arquivo, ignorando venv/site-packages."""
        cycle = start_debug_cycle("selective_doc", f"Documentação seletiva de {target_path}")
        
        try:
            tp = Path(target_path).resolve()
            if not tp.exists():
                self.console.print(f"⚠️ Caminho não existe: {tp}", style="yellow")
                return
            if is_forbidden_path(str(tp)):
                self.console.print(f"⚠️ Caminho proibido (bloqueado): {tp}", style="yellow")
                return

            out_dir = self.outputs_base / sanitize_name(tp.name or "project_docs")
            safe_makedirs(str(out_dir), exist_ok=True)

            enhancer_fn = getattr(self.enhancer, "enrich", None)
            count = 0
            forbidden_dir_names = {"venv", ".venv", "site-packages", "__pycache__"}

            for root, dirs, files in os.walk(tp, topdown=True):
                # evitar entrar em venvs e site-packages
                dirs[:] = [d for d in dirs if d not in forbidden_dir_names]
                # se a própria raiz é proibida, pule
                rel_parts = Path(root).parts
                if any(p in forbidden_dir_names for p in rel_parts):
                    continue
                for fn in files:
                    try:
                        p = Path(root) / fn
                        if p.suffix.lower() not in {".py", ".md", ".txt", ".json", ".yaml", ".yml"}:
                            continue
                        text = p.read_text(encoding="utf-8", errors="ignore")
                        title = str(p.relative_to(tp))
                        if callable(enhancer_fn):
                            enriched = enhancer_fn(title, text)
                        else:
                            # fallback simple summary
                            enriched = "# " + title + "\n\n" + "\n".join(text.splitlines()[:40])
                        out_name = sanitize_name(p.stem) + ".md"
                        out_path = out_dir / out_name
                        out_path.write_text(enriched, encoding="utf-8")
                        count += 1
                    except Exception as e:
                        self.console.print(f"⚠️ Erro ao documentar {p}: {e}", style="red")
            self.console.print(f"✅ Documentação seletiva concluída: {count} arquivos -> {out_dir}", style="green")
        except Exception as e:
            if cycle:
                cycle.add_error(str(e), "document_selective")
            self.console.print(f"❌ Erro na documentação seletiva: {e}", style="red")
        finally:
            end_debug_cycle()

