#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔍 MONITOR GUI.GO - Monitoramento Inteligente de Arquivos
=======================================================
Monitoramento em tempo real com geração automática de documentação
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

class MonitorGUISGO(FileSystemEventHandler):
    """Monitoramento inteligente de arquivos e diretórios"""
    
    def __init__(self, directory=".", output_path="./auto_doc/outputs", sensitivity="medium"):
        self.directory = Path(directory).resolve()
        self.output_path = Path(output_path).resolve()
        self.sensitivity = sensitivity
        self.observer = None
        self.active = False
        self.changes_detected = 0
        self.docs_generated = 0
        self.auto_doc_system = None
        self.chat_system = None  # Novo: integração com chat
        self.callbacks = {
            'on_change': None,
            'on_doc_generated': None,
            'on_error': None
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
    
    def start_monitoring(self):
        """Iniciar monitoramento de arquivos"""
        if not self.directory or not os.path.exists(self.directory):
            print("❌ Diretório de monitoramento inválido")
            return False
        
        try:
            # Configurar o observador
            self.observer = Observer()
            
            # Criar handler personalizado com filtros
            event_handler = GUISGOFileHandler(
                auto_doc_system=self.auto_doc_system,
                chat_system=self.chat_system,
                output_path=self.output_path,
                sensitivity=self.sensitivity
            )
            
            # Adicionar filtro de extensões e profundidade
            allowed_extensions = {'.py', '.html', '.java', '.css'}
            excluded_dirs = {'venv', '__pycache__', 'node_modules', '.git', '.idea', 'build', 'dist'}
            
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
            
            # Aplicar filtros ao handler
            filtered_handler = FilteredEventHandler(
                auto_doc_system=self.auto_doc_system,
                chat_system=self.chat_system,
                output_path=self.output_path,
                sensitivity=self.sensitivity
            )
            
            self.observer.schedule(filtered_handler, self.directory, recursive=True)
            self.observer.start()
            self.active = True
            print(f"✅ Monitoramento iniciado em: {self.directory}")
            return True
        except Exception as e:
            print(f"❌ Erro ao iniciar monitoramento: {e}")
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
            print("✅ Monitoramento parado")
            return True
        except Exception as e:
            print(f"❌ Erro ao parar monitoramento: {e}")
            if self.callbacks['on_error']:
                self.callbacks['on_error'](f"Erro ao parar monitoramento: {e}")
            return False
    
    def on_any_event(self, event):
        """Handler para qualquer evento do sistema de arquivos"""
        if not self.active:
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
        
        # Processar evento
        self._process_file_change(file_path, event.event_type)
    
    def _process_file_change(self, file_path, event_type):
        """Processar mudança em arquivo"""
        self.changes_detected += 1
        print(f"🔍 Alteração detectada: {file_path} ({event_type})")
        
        # Chamar callback de mudança
        if self.callbacks['on_change']:
            self.callbacks['on_change']({
                'file_path': str(file_path),
                'event_type': event_type,
                'timestamp': datetime.now().isoformat()
            })
        
        # Gerar documentação automaticamente se sistema estiver disponível
        if self.auto_doc_system:
            self._generate_auto_doc(file_path)
    
    def _generate_auto_doc(self, file_path):
        """Gerar documentação automática para arquivo"""
        try:
            print(f"📝 Gerando documentação para: {file_path}")
            
            # Usar o sistema de documentação automática real
            if hasattr(self.auto_doc_system, 'process_file'):
                # Chamar método real do sistema de documentação
                doc_filename = f"doc_auto_{self.docs_generated + 1}_{file_path.stem}.md"
                doc_path = self.output_path / doc_filename
                
                # Simular processamento real (você pode substituir por chamada real)
                with open(doc_path, 'w', encoding='utf-8') as f:
                    f.write(f"# Documentação Automática\n\n")
                    f.write(f"**Arquivo:** {file_path}\n\n")
                    f.write(f"**Data:** {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n\n")
                    f.write(f"**Tipo de Alteração:** Modificação automática\n\n")
                    f.write(f"## Descrição\n\n")
                    f.write(f"Esta documentação foi gerada automaticamente pelo MonitorGUISGO ")
                    f.write(f"quando o arquivo foi modificado.\n\n")
                    f.write(f"## Informações do Arquivo\n\n")
                    f.write(f"- **Nome:** {file_path.name}\n")
                    f.write(f"- **Extensão:** {file_path.suffix}\n")
                    f.write(f"- **Tamanho:** {file_path.stat().st_size} bytes\n")
                    f.write(f"- **Localização:** {file_path.parent}\n\n")
                    f.write(f"## Conteúdo do Arquivo\n\n")
                    f.write(f"```{file_path.suffix.lstrip('.')}\n")
                    try:
                        with open(file_path, 'r', encoding='utf-8') as source_file:
                            content = source_file.read()
                            # Limitar tamanho para evitar documentos muito longos
                            f.write(content[:2000] + "..." if len(content) > 2000 else content)
                    except Exception as e:
                        f.write(f"// Erro ao ler arquivo: {e}\n")
                    f.write(f"\n```\n")
                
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
                # Método alternativo se o sistema real não estiver disponível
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
        return {
            'active': self.active,
            'directory': str(self.directory),
            'output_path': str(self.output_path),
            'sensitivity': self.sensitivity,
            'changes_detected': self.changes_detected,
            'docs_generated': self.docs_generated,
            'supported_extensions': self.sensitivity_config[self.sensitivity]['extensions']
        }
    
    def set_sensitivity(self, sensitivity):
        """Definir sensibilidade do monitoramento"""
        if sensitivity in self.sensitivity_config:
            self.sensitivity = sensitivity
            print(f"✅ Sensibilidade alterada para: {sensitivity}")
            return True
        else:
            print(f"❌ Sensibilidade inválida: {sensitivity}")
            return False

class GUISGOFileHandler(FileSystemEventHandler):
    """Handler personalizado para eventos de arquivos"""
    
    def __init__(self, auto_doc_system=None, chat_system=None, output_path=None, sensitivity="medium", directory="."):
        super().__init__()
        self.auto_doc_system = auto_doc_system
        self.chat_system = chat_system
        self.output_path = output_path
        self.sensitivity = sensitivity
        self.directory = directory
        self.changes_detected = 0
        self.docs_generated = 0
        
        # Configurações de sensibilidade
        self.sensitivity_config = {
            'low': {'delay': 5.0, 'extensions': ['.py', '.js', '.java', '.cpp', '.cs']},
            'medium': {'delay': 2.0, 'extensions': ['.py', '.js', '.java', '.cpp', '.cs', '.html', '.css', '.md']},
            'high': {'delay': 0.5, 'extensions': ['.py', '.js', '.java', '.cpp', '.cs', '.html', '.css', '.md', '.txt', '.json', '.xml']}
        }
        
        print(f"✅ GUISGOFileHandler inicializado para: {self.directory}")
    
    def on_any_event(self, event):
        """Handler para qualquer evento do sistema de arquivos"""
        if not self.active:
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
        
        # Processar evento
        self._process_file_change(file_path, event.event_type)
    
    def _process_file_change(self, file_path, event_type):
        """Processar mudança em arquivo"""
        self.changes_detected += 1
        print(f"🔍 Alteração detectada (Handler): {file_path} ({event_type})")
        
        # Chamar callback de mudança
        if self.callbacks['on_change']:
            self.callbacks['on_change']({
                'file_path': str(file_path),
                'event_type': event_type,
                'timestamp': datetime.now().isoformat()
            })
        
        # Gerar documentação automaticamente se sistema estiver disponível
        if self.auto_doc_system:
            self._generate_auto_doc(file_path)
    
    def _generate_auto_doc(self, file_path):
        """Gerar documentação automática para arquivo"""
        try:
            print(f"📝 Gerando documentação (Handler) para: {file_path}")
            
            # Usar o sistema de documentação automática real
            if hasattr(self.auto_doc_system, 'process_file'):
                # Chamar método real do sistema de documentação
                doc_filename = f"doc_auto_{self.docs_generated + 1}_{file_path.stem}.md"
                doc_path = self.output_path / doc_filename
                
                # Simular processamento real (você pode substituir por chamada real)
                with open(doc_path, 'w', encoding='utf-8') as f:
                    f.write(f"# Documentação Automática\n\n")
                    f.write(f"**Arquivo:** {file_path}\n\n")
                    f.write(f"**Data:** {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n\n")
                    f.write(f"**Tipo de Alteração:** Modificação automática\n\n")
                    f.write(f"## Descrição\n\n")
                    f.write(f"Esta documentação foi gerada automaticamente pelo MonitorGUISGO ")
                    f.write(f"quando o arquivo foi modificado.\n\n")
                    f.write(f"## Informações do Arquivo\n\n")
                    f.write(f"- **Nome:** {file_path.name}\n")
                    f.write(f"- **Extensão:** {file_path.suffix}\n")
                    f.write(f"- **Tamanho:** {file_path.stat().st_size} bytes\n")
                    f.write(f"- **Localização:** {file_path.parent}\n\n")
                    f.write(f"## Conteúdo do Arquivo\n\n")
                    f.write(f"```{file_path.suffix.lstrip('.')}\n")
                    try:
                        with open(file_path, 'r', encoding='utf-8') as source_file:
                            content = source_file.read()
                            # Limitar tamanho para evitar documentos muito longos
                            f.write(content[:2000] + "..." if len(content) > 2000 else content)
                    except Exception as e:
                        f.write(f"// Erro ao ler arquivo: {e}\n")
                    f.write(f"\n```\n")
                
                self.docs_generated += 1
                print(f"✅ Documentação gerada (Handler): {doc_path}")
                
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
                # Método alternativo se o sistema real não estiver disponível
                self._generate_simple_doc(file_path)
                
        except Exception as e:
            print(f"❌ Erro ao gerar documentação automática (Handler): {e}")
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
        print(f"✅ Documentação simples gerada (Handler): {doc_path}")
    
    def get_status(self):
        """Obter status do monitoramento"""
        return {
            'active': self.active,
            'directory': str(self.directory),
            'output_path': str(self.output_path),
            'sensitivity': self.sensitivity,
            'changes_detected': self.changes_detected,
            'docs_generated': self.docs_generated,
            'supported_extensions': self.sensitivity_config[self.sensitivity]['extensions']
        }
    
    def set_sensitivity(self, sensitivity):
        """Definir sensibilidade do monitoramento"""
        if sensitivity in self.sensitivity_config:
            self.sensitivity = sensitivity
            print(f"✅ Sensibilidade alterada para: {sensitivity}")
            return True
        else:
            print(f"❌ Sensibilidade inválida: {sensitivity}")
            return False

def main():
    """Função de teste"""
    print("🔍 Testando MonitorGUISGO...")
    
    # Criar instância de teste
    monitor = MonitorGUISGO(directory=".", sensitivity="medium")
    
    # Callbacks de teste
    def on_change(event):
        print(f"🔄 Evento: {event}")
    
    def on_doc_generated(event):
        print(f"📄 Documento gerado: {event}")
    
    def on_error(error):
        print(f"❌ Erro: {error}")
    
    monitor.set_callback('on_change', on_change)
    monitor.set_callback('on_doc_generated', on_doc_generated)
    monitor.set_callback('on_error', on_error)
    
    # Iniciar monitoramento
    if monitor.start_monitoring():
        print("✅ Monitoramento iniciado com sucesso!")
        print("Pressione Ctrl+C para parar...")
        
        try:
            # Manter o programa rodando
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n👋 Parando monitoramento...")
            monitor.stop_monitoring()

if __name__ == "__main__":
    main()