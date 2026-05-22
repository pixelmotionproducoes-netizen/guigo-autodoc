#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
👀 File Watcher - Monitor Profissional de Arquivos
=================================================

Monitora mudanças em arquivos e aciona processamento automático.
"""

import os
import time
import traceback
from rich.console import Console
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from core.analyzer import CodeAnalyzer
from core.ai_enhancer import AIEnhancer
from core.config import ConfigManager
from core import safe_makedirs, is_forbidden_path, sanitize_name

class FileWatcher:
    def __init__(self, config_path: str = None):
        self.console = Console()
        self.config_manager = ConfigManager(config_path)
        self.analyzer = CodeAnalyzer(config_path)
        self.enhancer = AIEnhancer(config_path)
        self.observer = Observer()
        self.watch_paths = self.config_manager.get_watch_paths() or []

    def start_watching(self):
        try:
            if not self.watch_paths:
                self.console.print("⚠️ Nenhum caminho configurado para monitoramento", style="yellow")
                return

            valid_paths = []
            for p in self.watch_paths:
                ap = os.path.abspath(p)
                if is_forbidden_path(ap):
                    self.console.print(f"⚠️ Ignorando caminho proibido: {ap}", style="yellow")
                    continue
                if not os.path.exists(ap):
                    self.console.print(f"⚠️ Caminho não existe: {ap}", style="yellow")
                    continue
                valid_paths.append(ap)

            if not valid_paths:
                self.console.print("⚠️ Nenhum caminho válido para monitoramento após validação", style="yellow")
                return

            handler = FileChangeHandler(self.analyzer, self.enhancer, self.config_manager)
            for ap in valid_paths:
                self.observer.schedule(handler, ap, recursive=True)
                self.console.print(f"📁 Monitorando: {ap}")

            self.observer.start()
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                self.console.print("🛑 Parando monitoramento (KeyboardInterrupt)", style="yellow")
            finally:
                self.observer.stop()
                self.observer.join()
        except Exception:
            self.console.print("🚨 Erro no FileWatcher.start_watching:", style="red")
            self.console.print(traceback.format_exc())

class FileChangeHandler(FileSystemEventHandler):
    def __init__(self, analyzer, enhancer, config_manager):
        super().__init__()
        self.analyzer = analyzer
        self.enhancer = enhancer
        self.config_manager = config_manager
        self.console = Console()

    def on_modified(self, event):
        try:
            if event.is_directory:
                return
            self.console.print(f"✏️  Arquivo modificado: {event.src_path}")
            self._process_file(event.src_path)
        except Exception:
            self.console.print(traceback.format_exc())

    def on_created(self, event):
        try:
            if event.is_directory:
                return
            self.console.print(f"🆕 Arquivo criado: {event.src_path}")
            self._process_file(event.src_path)
        except Exception:
            self.console.print(traceback.format_exc())

    def _process_file(self, file_path: str):
        try:
            if is_forbidden_path(file_path):
                self.console.print(f"⚠️ Arquivo em caminho proibido (ignorado): {file_path}")
                return
            # delega ao analyzer (usa método interno seguro)
            if hasattr(self.analyzer, "_process_file"):
                self.analyzer._process_file(file_path, enhancer=self.enhancer)
            else:
                self.console.print(f"⚠️ Analyzer não implementa _process_file; caminho: {file_path}", style="yellow")
        except Exception:
            self.console.print("🚨 Erro ao processar arquivo:")
            self.console.print(traceback.format_exc())
