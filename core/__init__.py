#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
📦 Core Package - Funções utilitárias principais
================================================
Exporta funções comuns usadas por todos os módulos.
"""

from pathlib import Path
import os

def safe_makedirs(path: str, exist_ok: bool = True) -> None:
    """Criar diretórios de forma segura"""
    try:
        Path(path).mkdir(parents=True, exist_ok=exist_ok)
    except Exception as e:
        print(f"⚠️ Erro ao criar diretório {path}: {e}")

def is_forbidden_path(path: str) -> bool:
    """Verificar se o caminho é proibido"""
    forbidden_patterns = [
        '__pycache__',
        '.git',
        '.vscode',
        '.idea',
        'node_modules',
        '.venv',
        'venv'
    ]
    
    path_lower = str(path).lower()
    return any(pattern in path_lower for pattern in forbidden_patterns)

def sanitize_name(name: str) -> str:
    """Sanitizar nome para uso em arquivos"""
    if not name:
        return "unnamed"
    
    # Remover caracteres inválidos
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        name = name.replace(char, '_')
    
    # Limitar tamanho
    if len(name) > 100:
        name = name[:100]
    
    return name.strip() or "unnamed"

# Exportar funções
__all__ = ['safe_makedirs', 'is_forbidden_path', 'sanitize_name']