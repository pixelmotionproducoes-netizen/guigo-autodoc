#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
⚙️ Config Manager - Gerenciador de configurações do AutoDoc
=========================================================

Gerencia configurações do sistema AutoDoc.
"""

import json
import os
from pathlib import Path

class ConfigManager:
    def __init__(self, config_path: str = None):
        # ✅ USAR PATH ABSOLUTO PARA EVITAR PROBLEMAS DE RELATIVO
        if config_path is None:
            # Procurar config.json em vários lugares possíveis
            possible_paths = [
                "./auto_doc/config.json",
                "../auto_doc/config.json", 
                "../../auto_doc/config.json",
                "./config.json"
            ]
            
            for path in possible_paths:
                abs_path = os.path.abspath(path)
                if os.path.exists(abs_path):
                    config_path = abs_path
                    break
            else:
                # Se não encontrar, usar padrão absoluto
                config_path = os.path.abspath("./auto_doc/config.json")
        
        self.config_path = Path(config_path)
        self.config = self._load_config()
    
    def _load_config(self):
        """Carrega configuração do arquivo"""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"⚠️  Erro ao carregar config: {e}")
                return self._get_default_config()
        else:
            return self._get_default_config()
    
    def _get_default_config(self):
        """Retorna configuração padrão"""
        return {
            "project_name": "AutoDoc Project",
            "project_description": "Sistema de Documentação Automática",
            "watch_paths": ["./src"],
            "include_extensions": [".py", ".js", ".html", ".css", ".md"],
            "exclude_patterns": [
                "venv/*", ".venv/*", "__pycache__/*", "*.pyc",
                ".git/*", "node_modules/*", 
                "outputs/*", "auto_doc/outputs/*",
                "*_doc.md", "info_execucao.json", 
                "relatorio_*.json", "*temp*", "*session*",
                "*_2025*", "*_2024*", "*session_*"
            ],
            "output_path": "./auto_doc/outputs",
            "output_settings": {
                "base_path": "./auto_doc/outputs",
                "versioned": True,
                "max_versions": 10
            },
            "ai_settings": {
                "ollama_enabled": True,
                "ollama_model": "phi3:14b",
                "ollama_url": "http://localhost:11434",
                "enhance_level": "detailed"
            }
        }
    
    def get(self, key, default=None):
        """Obtém valor da configuração"""
        return self.config.get(key, default)
    
    def set(self, key, value):
        """Define valor na configuração"""
        self.config[key] = value
        self._save_config()
    
    def _save_config(self):
        """Salva configuração no arquivo"""
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"❌ Erro ao salvar config: {e}")
    
    # MÉTODOS ESPECÍFICOS
    def get_project_name(self):
        """Obtém nome do projeto"""
        return self.config.get("project_name", "AutoDoc Project")
    
    def get_project_description(self):
        """Obtém descrição do projeto"""
        return self.config.get("project_description", "Sistema de Documentação Automática")
    
    def get_watch_paths(self):
        """Obtém caminhos para monitorar"""
        return self.config.get("watch_paths", ["./src"])
    
    def get_include_extensions(self):
        """Obtém extensões para incluir"""
        return self.config.get("include_extensions", [".py", ".js", ".html", ".css", ".md"])
    
    def get_exclude_patterns(self):
        """Obtém padrões para excluir"""
        return self.config.get("exclude_patterns", [
            "venv/*", ".venv/*", "__pycache__/*", "*.pyc",
            ".git/*", "node_modules/*", 
            "outputs/*", "auto_doc/outputs/*",
            "*_doc.md", "info_execucao.json", 
            "relatorio_*.json", "*temp*", "*session*",
            "*_2025*", "*_2024*", "*session_*"
        ])
    
    def get_output_path(self):
        """Obtém caminho de saída"""
        # ✅ BUSCAR DIRETAMENTE DO output_path OU output_settings
        if "output_path" in self.config:
            return self.config["output_path"]
        elif "output_settings" in self.config:
            return self.config["output_settings"].get("base_path", "./auto_doc/outputs")
        return "./auto_doc/outputs"
    
    def is_ollama_enabled(self):
        """Verifica se Ollama está habilitado"""
        return self.config.get("ollama_enabled", True)
    
    def get_ollama_model(self):
        """Obtém modelo Ollama"""
        return self.config.get("ollama_model", "phi3:14b")
    
    def get_ollama_url(self):
        """Obtém URL do Ollama"""
        return self.config.get("ollama_url", "http://localhost:11434")
