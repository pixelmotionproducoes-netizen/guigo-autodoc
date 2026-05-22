#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔍 MONITOR GUI.GO COM AUDITOR INTEGRADO
========================================
Monitoramento inteligente + Auditoria automática
"""

import os
import sys
import time
import json
import threading
from pathlib import Path
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Adiciona o diretório core ao path para importar o auditor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

class MonitorGUISGO(FileSystemEventHandler):
    """Monitoramento inteligente de arquivos e diretórios COM AUDITOR"""
    
    def __init__(self, directory=".", output_path="./auto_doc/outputs", sensitivity="medium"):
        self.directory = Path(directory).resolve()
        self.output_path = Path(output_path).resolve()
        self.sensitivity = sensitivity
        self.observer = None
        self.active = False
        self.changes_detected = 0
        self.docs_generated = 0
        self.auto_doc_system = None
        self.chat_system = None
        
        # ============ NOVO: CONFIGURAÇÃO DO AUDITOR ============
        self.auditor = None
        self.audit_enabled = True  # Ativar auditoria automática
        self.last_audit_time = None
        self.audit_interval = 300  # 5 minutos entre auditorias completas
        self.audit_output_path = Path(output_path).parent / "audit_reports"
        self.audit_output_path.mkdir(exist_ok=True, parents=True)
        self.audit_alerts = []
        self.max_alerts = 50  # Mantém apenas os últimos 50 alertas
        
        # Callbacks
        self.callbacks = {
            'on_change': None,
            'on_doc_generated': None,
            'on_error': None,
            'on_audit_alert': None,      # NOVO: alerta de auditoria
            'on_audit_complete': None    # NOVO: auditoria completa
        }
        
        # Criar diretório de saída se não existir
        self.output_path.mkdir(parents=True, exist_ok=True)
        
        # Configurações de sensibilidade
        self.sensitivity_config = {
            'low': {'delay': 5.0, 'extensions': ['.py', '.js', '.java', '.cpp', '.cs']},
            'medium': {'delay': 2.0, 'extensions': ['.py', '.js', '.java', '.cpp', '.cs', '.html', '.css', '.md']},
            'high': {'delay': 0.5, 'extensions': ['.py', '.js', '.java', '.cpp', '.cs', '.html', '.css', '.md', '.txt', '.json', '.xml']}
        }
        
        print(f"✅ MonitorGUISGO inicializado para: {self.directory}")
        print(f"🔍 Auditoria automática: {'ATIVADA' if self.audit_enabled else 'DESATIVADA'}")
    
    def set_auto_doc_system(self, auto_doc_system):
        """Definir sistema de documentação automática"""
        self.auto_doc_system = auto_doc_system
        print("✅ Sistema de documentação automática conectado")
    
    def set_chat_system(self, chat_system):
        """Definir sistema de chat contextual"""
        self.chat_system = chat_system
        print("✅ Sistema de chat contextual conectado")
    
    def set_callback(self, event_type, callback):
        """Definir callback para eventos"""
        if event_type in self.callbacks:
            self.callbacks[event_type] = callback
            print(f"✅ Callback '{event_type}' definido")
    
    # ============ NOVO: MÉTODOS DO AUDITOR ============
    
    def _initialize_auditor(self):
        """Inicializa auditor se não existir"""
        if self.auditor is None:
            try:
                from core.auditor_universal import AuditorUniversal
                self.auditor = AuditorUniversal()
                print("✅ Auditor Universal integrado ao monitor")
            except ImportError as e:
                print(f"⚠️  Auditor não pôde ser inicializado: {e}")
                self.audit_enabled = False
                return False
        return True
    
    def enable_audit(self, enable=True):
        """Ativar/desativar auditoria automática"""
        self.audit_enabled = enable
        status = "ativada" if enable else "desativada"
        print(f"✅ Auditoria automática {status}")
        return True
    
    def set_audit_interval(self, seconds):
        """Definir intervalo entre auditorias completas"""
        self.audit_interval = seconds
        print(f"✅ Intervalo de auditoria definido para {seconds} segundos")
        return True
    
    def get_audit_status(self):
        """Obter status da auditoria integrada"""
        return {
            "audit_enabled": self.audit_enabled,
            "audit_interval": self.audit_interval,
            "last_audit_time": self.last_audit_time,
            "audit_reports_path": str(self.audit_output_path),
            "auditor_available": self.auditor is not None,
            "alerts_count": len(self.audit_alerts)
        }
    
    def run_audit_now(self, full_project=True):
        """Executa auditoria manualmente"""
        if not self._initialize_auditor():
            return {"success": False, "error": "Auditor não disponível"}
        
        try:
            if full_project:
                print("🔍 Executando auditoria completa do projeto...")
                resultados = self.auditor.analisar_projeto(str(self.directory))
                self.auditor.gerar_relatorio_console(resultados)
                
                # Salva relatório
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                report_file = self.audit_output_path / f"auditoria_completa_{timestamp}.json"
                self.auditor.exportar_json(resultados, str(report_file))
                
                # Gera HTML também
                html_file = self.audit_output_path / f"auditoria_{timestamp}.html"
                self.auditor.exportar_html(resultados, str(html_file))
                
                # Atualiza timestamp
                self.last_audit_time = time.time()
                
                # Callback
                if self.callbacks['on_audit_complete']:
                    self.callbacks['on_audit_complete'](resultados)
                
                return {
                    "success": True,
                    "type": "full",
                    "report_file": str(report_file),
                    "html_file": str(html_file),
                    "problems": len(resultados.get("problemas", [])),
                    "health_score": resultados.get("saude", 0)
                }
            else:
                # Auditoria rápida (apenas estatísticas)
                print("🔍 Auditoria rápida...")
                return {"success": True, "type": "quick", "message": "Auditoria rápida executada"}
                
        except Exception as e:
            print(f"❌ Erro na auditoria: {e}")
            return {"success": False, "error": str(e)}
    
    # ============ MÉTODOS ORIGINAIS MODIFICADOS ============
    
    def start_monitoring(self):
        """Iniciar monitoramento de arquivos"""
        if not self.directory or not os.path.exists(self.directory):
            print("❌ Diretório de monitoramento inválido")
            return False
        
        try:
            # Inicializa auditor se ativado
            if self.audit_enabled:
                self._initialize_auditor()
                
                # Executa auditoria inicial
                if self.auditor:
                    print("🔍 Executando auditoria inicial do projeto...")
                    threading.Thread(target=self.run_audit_now, daemon=True).start()
            
            # Configurar o observador
            self.observer = Observer()
            
            # Criar handler personalizado
            event_handler = GUISGOFileHandler(
                auto_doc_system=self.auto_doc_system,
                chat_system=self.chat_system,
                output_path=self.output_path,
                sensitivity=self.sensitivity,
                monitor_instance=self  # Passa instância do monitor
            )
            
            # Adicionar filtros
            allowed_extensions = {'.py', '.html', '.java', '.css', '.js', '.ts', '.json'}
            excluded_dirs = {'venv', '__pycache__', 'node_modules', '.git', '.idea', 'build', 'dist', '.audit_reports'}
            
            class FilteredEventHandler(GUISGOFileHandler):
                def dispatch(self, event):
                    # Verificar profundidade
                    relative_path = os.path.relpath(event.src_path, self.directory)
                    depth = len(Path(relative_path).parts)
                    if depth > 5:
                        return
                    
                    # Verificar se está em diretório excluído
                    if any(part in excluded_dirs for part in Path(relative_path).parts):
                        return
                    
                    # Verificar extensão
                    if os.path.splitext(event.src_path)[1].lower() in allowed_extensions:
                        super().dispatch(event)
            
            # Aplicar filtros
            filtered_handler = FilteredEventHandler(
                auto_doc_system=self.auto_doc_system,
                chat_system=self.chat_system,
                output_path=self.output_path,
                sensitivity=self.sensitivity,
                monitor_instance=self
            )
            
            self.observer.schedule(filtered_handler, self.directory, recursive=True)
            self.observer.start()
            self.active = True
            
            print(f"✅ Monitoramento iniciado em: {self.directory}")
            if self.audit_enabled:
                print("🔍 Auditoria automática: ATIVA")
                print(f"   • Intervalo: {self.audit_interval}s")
                print(f"   • Relatórios: {self.audit_output_path}")
            
            return True
        except Exception as e:
            print(f"❌ Erro ao iniciar monitoramento: {e}")
            return False
    
    def _process_file_change(self, file_path, event_type):
        """Processar mudança em arquivo - MODIFICADO PARA INCLUIR AUDITORIA"""
        self.changes_detected += 1
        print(f"🔍 Alteração detectada: {file_path} ({event_type})")
        
        # Chamar callback de mudança
        if self.callbacks['on_change']:
            self.callbacks['on_change']({
                'file_path': str(file_path),
                'event_type': event_type,
                'timestamp': datetime.now().isoformat()
            })
        
        # ============ NOVO: AUDITORIA AUTOMÁTICA ============
        if self.audit_enabled and file_path.suffix == '.py' and event_type in ['modified', 'created']:
            threading.Thread(
                target=self._trigger_smart_audit,
                args=(file_path, event_type),
                daemon=True
            ).start()
        
        # Gerar documentação automaticamente se sistema estiver disponível
        if self.auto_doc_system:
            threading.Thread(
                target=self._generate_auto_doc,
                args=(file_path,),
                daemon=True
            ).start()
    
    def _trigger_smart_audit(self, file_path, event_type):
        """Dispara auditoria inteligente baseada na mudança"""
        try:
            if not self._initialize_auditor():
                return
            
            print(f"🔎 Auditoria rápida de: {file_path.name}")
            
            # 1. Análise instantânea do arquivo
            analise = self.auditor._analisar_python(file_path)
            
            if "erro" in analise:
                return
            
            # 2. Verificar problemas críticos
            problemas = []
            
            # Tamanho do arquivo
            if analise.get("linhas", 0) > 500:
                problemas.append({
                    "tipo": "arquivo_muito_grande",
                    "gravidade": "alta",
                    "descricao": f"Arquivo muito grande ({analise['linhas']} linhas)",
                    "sugestao": "Considere dividir em módulos menores",
                    "limite": "> 500 linhas"
                })
            elif analise.get("linhas", 0) > 300:
                problemas.append({
                    "tipo": "arquivo_grande",
                    "gravidade": "media",
                    "descricao": f"Arquivo grande ({analise['linhas']} linhas)",
                    "sugestao": "Monitorar crescimento, considerar refatoração",
                    "limite": "> 300 linhas"
                })
            
            # Funções muito longas
            for func in analise.get("funcoes_detalhes", []):
                if func.get("linhas", 0) > 50:
                    problemas.append({
                        "tipo": "funcao_muito_longa",
                        "gravidade": "media",
                        "descricao": f"Função '{func['nome']}' tem {func['linhas']} linhas",
                        "sugestao": "Dividir em funções menores (máx 30 linhas)",
                        "limite": "> 50 linhas"
                    })
            
            # 3. Se houver problemas, alertar
            if problemas:
                alert_message = f"⚠️  {len(problemas)} problema(s) detectado(s) em {file_path.name}"
                print(alert_message)
                
                for p in problemas:
                    gravidade = p.get("gravidade", "desconhecido")
                    cor = {"alta": "red", "media": "yellow", "baixa": "blue"}.get(gravidade, "white")
                    print(f"   • [{cor}]{gravidade.upper()}[/{cor}] {p['descricao']}")
                
                # Salvar alerta
                alert_data = {
                    "timestamp": datetime.now().isoformat(),
                    "arquivo": str(file_path),
                    "evento": event_type,
                    "problemas": problemas,
                    "analise": {
                        "linhas": analise.get("linhas", 0),
                        "funcoes": analise.get("funcoes", 0),
                        "classes": analise.get("classes", 0)
                    }
                }
                
                self._save_audit_alert(alert_data)
                
                # Callback
                if self.callbacks['on_audit_alert']:
                    self.callbacks['on_audit_alert'](alert_data)
            
            # 4. Auditoria completa periódica (a cada X minutos)
            current_time = time.time()
            if (self.last_audit_time is None or 
                (current_time - self.last_audit_time) > self.audit_interval):
                print("⏰ Hora da auditoria periódica...")
                threading.Thread(target=self._run_full_project_audit, daemon=True).start()
                self.last_audit_time = current_time
                
        except Exception as e:
            print(f"⚠️  Auditoria rápida falhou: {e}")
    
    def _save_audit_alert(self, alert_data):
        """Salva alerta de auditoria"""
        try:
            # Adiciona à lista de alertas
            self.audit_alerts.append(alert_data)
            
            # Mantém apenas os últimos N alertas
            if len(self.audit_alerts) > self.max_alerts:
                self.audit_alerts = self.audit_alerts[-self.max_alerts:]
            
            # Salva em arquivo
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            alert_file = self.audit_output_path / f"alerta_{timestamp}.json"
            
            with open(alert_file, 'w', encoding='utf-8') as f:
                json.dump(alert_data, f, indent=2, ensure_ascii=False)
            
            print(f"📝 Alerta salvo: {alert_file}")
            return str(alert_file)
            
        except Exception as e:
            print(f"❌ Erro ao salvar alerta: {e}")
            return None
    
    def _run_full_project_audit(self):
        """Executa auditoria completa do projeto"""
        if not self.auditor or not self.audit_enabled:
            return
        
        try:
            print("🔍 Executando auditoria completa do projeto...")
            
            resultados = self.auditor.analisar_projeto(str(self.directory))
            
            # Salvar relatório completo
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            report_file = self.audit_output_path / f"auditoria_completa_{timestamp}.json"
            
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(resultados, f, indent=2, ensure_ascii=False)
            
            # Gera HTML também
            html_file = self.audit_output_path / f"auditoria_{timestamp}.html"
            self.auditor.exportar_html(resultados, str(html_file))
            
            print(f"✅ Auditoria completa salva em: {report_file}")
            print(f"📊 Saúde do projeto: {resultados.get('saude', 0)}/100")
            print(f"⚠️  Problemas: {len(resultados.get('problemas', []))}")
            
            # Callback se existir
            if self.callbacks.get('on_audit_complete'):
                self.callbacks['on_audit_complete'](resultados)
                
        except Exception as e:
            print(f"❌ Erro na auditoria completa: {e}")
    
    def _generate_auto_doc(self, file_path):
        """Gerar documentação automática para arquivo"""
        try:
            print(f"📝 Gerando documentação para: {file_path}")
            
            # Usar o sistema de documentação automática real
            if hasattr(self.auto_doc_system, 'process_file'):
                doc_filename = f"doc_auto_{self.docs_generated + 1}_{file_path.stem}.md"
                doc_path = self.output_path / doc_filename
                
                # Simular processamento real
                with open(doc_path, 'w', encoding='utf-8') as f:
                    f.write(f"# Documentação Automática\n\n")
                    f.write(f"**Arquivo:** {file_path}\n\n")
                    f.write(f"**Data:** {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n\n")
                    f.write(f"**Tipo de Alteração:** Modificação automática\n\n")
                    f.write(f"## Auditoria Rápida\n\n")
                    f.write(f"*Este arquivo foi analisado pelo Auditor Universal*\n\n")
                    
                    # Adiciona informações da auditoria se disponível
                    if self.auditor:
                        try:
                            analise = self.auditor._analisar_python(file_path)
                            if "erro" not in analise:
                                f.write(f"**Estatísticas:**\n")
                                f.write(f"- Linhas: {analise.get('linhas', 0)}\n")
                                f.write(f"- Funções: {analise.get('funcoes', 0)}\n")
                                f.write(f"- Classes: {analise.get('classes', 0)}\n")
                                f.write(f"- Tamanho: {analise.get('tamanho_kb', 0):.1f} KB\n\n")
                        except:
                            pass
                
                self.docs_generated += 1
                print(f"✅ Documentação gerada: {doc_path}")
                
                # Integrar com chat contextual
                if self.chat_system:
                    try:
                        with open(doc_path, 'r', encoding='utf-8') as f:
                            doc_content = f.read()
                        self.chat_system.add_document_context(doc_path, doc_content)
                        print("💬 Documentação adicionada ao contexto do chat")
                    except Exception as e:
                        print(f"❌ Erro ao adicionar documento ao chat: {e}")
                
                # Chamar callback de documento gerado
                if self.callbacks['on_doc_generated']:
                    self.callbacks['on_doc_generated']({
                        'doc_path': str(doc_path),
                        'file_path': str(file_path),
                        'timestamp': datetime.now().isoformat()
                    })
            else:
                # Método alternativo
                self._generate_simple_doc(file_path)
                
        except Exception as e:
            print(f"❌ Erro ao gerar documentação automática: {e}")
            if self.callbacks['on_error']:
                self.callbacks['on_error'](f"Erro ao gerar documentação: {e}")
    
    def _generate_simple_doc(self, file_path):
        """Gerar documentação simples (fallback)"""
        doc_filename = f"doc_auto_{self.docs_generated + 1}_{file_path.stem}.md"
        doc_path = self.output_path / doc_filename
        
        with open(doc_path, 'w', encoding='utf-8') as f:
            f.write(f"# Documentação Automática\n\n")
            f.write(f"**Arquivo:** {file_path}\n\n")
            f.write(f"**Data:** {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n\n")
        
        self.docs_generated += 1
        print(f"✅ Documentação simples gerada: {doc_path}")
    
    def get_status(self):
        """Obter status do monitoramento"""
        status = {
            'active': self.active,
            'directory': str(self.directory),
            'output_path': str(self.output_path),
            'sensitivity': self.sensitivity,
            'changes_detected': self.changes_detected,
            'docs_generated': self.docs_generated,
            'supported_extensions': self.sensitivity_config[self.sensitivity]['extensions']
        }
        
        # Adiciona status do auditor
        status.update(self.get_audit_status())
        return status
    
    def set_sensitivity(self, sensitivity):
        """Definir sensibilidade do monitoramento"""
        if sensitivity in self.sensitivity_config:
            self.sensitivity = sensitivity
            print(f"✅ Sensibilidade alterada para: {sensitivity}")
            return True
        else:
            print(f"❌ Sensibilidade inválida: {sensitivity}")
            return False
    
    def stop_monitoring(self):
        """Parar monitoramento"""
        if not self.active:
            print("⚠️  Monitoramento já está inativo")
            return False
        
        try:
            if self.observer:
                self.observer.stop()
                self.observer.join()
            self.active = False
            
            # Executa auditoria final
            if self.audit_enabled and self.auditor:
                print("🔍 Executando auditoria final...")
                self.run_audit_now()
            
            print("✅ Monitoramento parado")
            return True
        except Exception as e:
            print(f"❌ Erro ao parar monitoramento: {e}")
            if self.callbacks['on_error']:
                self.callbacks['on_error'](f"Erro ao parar monitoramento: {e}")
            return False


class GUISGOFileHandler(FileSystemEventHandler):
    """Handler personalizado para eventos de arquivos"""
    
    def __init__(self, auto_doc_system=None, chat_system=None, output_path=None, 
                 sensitivity="medium", monitor_instance=None):
        super().__init__()
        self.auto_doc_system = auto_doc_system
        self.chat_system = chat_system
        self.output_path = output_path
        self.sensitivity = sensitivity
        self.monitor_instance = monitor_instance  # Referência ao monitor principal
        self.changes_detected = 0
        
        # Configurações de sensibilidade
        self.sensitivity_config = {
            'low': {'delay': 5.0, 'extensions': ['.py', '.js', '.java', '.cpp', '.cs']},
            'medium': {'delay': 2.0, 'extensions': ['.py', '.js', '.java', '.cpp', '.cs', '.html', '.css', '.md']},
            'high': {'delay': 0.5, 'extensions': ['.py', '.js', '.java', '.cpp', '.cs', '.html', '.css', '.md', '.txt', '.json', '.xml']}
        }
    
    def on_any_event(self, event):
        """Handler para qualquer evento do sistema de arquivos"""
        if not self.monitor_instance or not self.monitor_instance.active:
            return
        
        # Ignorar eventos de diretórios
        if event.is_directory:
            return
        
        # Verificar extensão do arquivo
        file_path = Path(event.src_path)
        config = self.sensitivity_config[self.sensitivity]
        
        if file_path.suffix.lower() not in config['extensions']:
            return
        
        # Adicionar delay baseado na sensibilidade
        time.sleep(config['delay'])
        
        # Processar evento através do monitor principal
        self.monitor_instance._process_file_change(file_path, event.event_type)


def main():
    """Função de teste com auditoria integrada"""
    print("🔍 Testando MonitorGUISGO com Auditoria Integrada...")
    print("=" * 60)
    
    # Criar instância de teste
    monitor = MonitorGUISGO(directory=".", sensitivity="medium")
    
    # Callbacks de teste
    def on_change(event):
        print(f"🔄 Evento detectado: {event['file_path']} ({event['event_type']})")
    
    def on_doc_generated(event):
        print(f"📄 Documento gerado: {event['doc_path']}")
    
    def on_error(error):
        print(f"❌ Erro: {error}")
    
    def on_audit_alert(alert):
        print(f"🔔 ALERTA AUDITORIA: {alert['arquivo']}")
        for problema in alert['problemas']:
            print(f"   • {problema['descricao']}")
    
    def on_audit_complete(resultados):
        print(f"✅ AUDITORIA COMPLETA: Saúde {resultados.get('saude', 0)}/100")
        print(f"   Problemas: {len(resultados.get('problemas', []))}")
    
    monitor.set_callback('on_change', on_change)
    monitor.set_callback('on_doc_generated', on_doc_generated)
    monitor.set_callback('on_error', on_error)
    monitor.set_callback('on_audit_alert', on_audit_alert)
    monitor.set_callback('on_audit_complete', on_audit_complete)
    
    # Configurar auditoria
    monitor.enable_audit(True)
    monitor.set_audit_interval(180)  # 3 minutos para teste
    
    # Iniciar monitoramento
    if monitor.start_monitoring():
        print("\n✅ Monitoramento iniciado com sucesso!")
        print("📊 Status auditoria:", monitor.get_audit_status())
        print("\nPressione Ctrl+C para parar...")
        print("=" * 60)
        
        try:
            # Executar auditoria inicial manualmente
            print("\n🔍 Executando auditoria inicial...")
            resultado = monitor.run_audit_now()
            if resultado.get("success"):
                print(f"✅ Auditoria inicial concluída!")
                print(f"📁 Relatório: {resultado.get('report_file', 'N/A')}")
            
            # Manter o programa rodando
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n👋 Parando monitoramento...")
            monitor.stop_monitoring()
            
            # Mostrar resumo
            status = monitor.get_status()
            print(f"\n📊 RESUMO FINAL:")
            print(f"• Alterações detectadas: {status['changes_detected']}")
            print(f"• Documentos gerados: {status['docs_generated']}")
            print(f"• Alertas de auditoria: {status['alerts_count']}")
            print(f"• Relatórios em: {status['audit_reports_path']}")


if __name__ == "__main__":
    main()