#!/usr/bin/env python3
# filepath: c:\Projetos\guigo_autodoc\core\enhanced_analyzer.py
"""
🤖 ENHANCED ANALYZER - Analisador Avançado de Código BÁSICO
===========================================================
Versão básica para evitar erros de importação
"""

import os
import ast
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any

class EnhancedAnalyzer:
    """Analisador avançado básico"""
    
    def __init__(self, config_path: str = None):
        self.config = self._load_config(config_path)
        
    def _load_config(self, config_path: str = None) -> Dict:
        """Carrega configuração básica"""
        return {
            "analysis_depth": "basic",
            "max_content_length": 5000,
            "include_code_samples": True
        }
    
    def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """Análise básica de um arquivo"""
        try:
            return self._quick_analysis(file_path)
        except Exception as e:
            return {
                "error": str(e),
                "file_path": file_path
            }
    
    def _quick_analysis(self, file_path: str) -> Dict[str, Any]:
        """Análise rápida básica"""
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        file_info = {
            "name": Path(file_path).name,
            "path": file_path,
            "size_bytes": len(content),
            "size_human": self._format_size(len(content)),
            "line_count": len(content.splitlines()),
            "non_empty_lines": len([l for l in content.splitlines() if l.strip()]),
            "created": datetime.fromtimestamp(Path(file_path).stat().st_ctime).isoformat(),
            "modified": datetime.fromtimestamp(Path(file_path).stat().st_mtime).isoformat()
        }
        
        if file_path.endswith('.py'):
            return self._analyze_python(content, file_path, file_info)
        else:
            return {
                "file_info": file_info,
                "language": "Unknown",
                "type": "generic",
                "enhanced_analysis": {
                    "semantic_purpose": {"primary": "generic", "confidence": 0.5, "all": ["generic"]},
                    "key_features": ["text_content"],
                    "complexity_score": 1.0
                }
            }
    
    def _analyze_python(self, content: str, file_path: str, file_info: Dict) -> Dict[str, Any]:
        """Análise básica de Python"""
        try:
            tree = ast.parse(content)
            functions = []
            classes = []
            imports = []
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    functions.append({
                        "name": node.name,
                        "args_count": len(node.args.args),
                        "is_async": isinstance(node, ast.AsyncFunctionDef),
                        "has_docstring": ast.get_docstring(node) is not None
                    })
                elif isinstance(node, ast.ClassDef):
                    classes.append({
                        "name": node.name,
                        "method_count": len([n for n in node.body if isinstance(n, ast.FunctionDef)]),
                        "has_docstring": ast.get_docstring(node) is not None
                    })
                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.append({
                            "module": alias.name,
                            "alias": alias.asname,
                            "type": "import"
                        })
                elif isinstance(node, ast.ImportFrom):
                    for alias in node.names:
                        imports.append({
                            "module": node.module,
                            "name": alias.name,
                            "alias": alias.asname,
                            "type": "from_import"
                        })
            
            return {
                "file_info": file_info,
                "language": "Python",
                "type": "source",
                "functions": functions,
                "classes": classes,
                "imports": imports,
                "enhanced_analysis": {
                    "semantic_purpose": {
                        "primary": "module",
                        "confidence": 0.7,
                        "all": ["module"]
                    },
                    "key_features": ["python_code"],
                    "complexity_score": min(len(functions) + len(classes), 5)
                }
            }
        except SyntaxError as e:
            return {
                "file_info": file_info,
                "language": "Python",
                "type": "source_with_errors",
                "error": str(e),
                "enhanced_analysis": {
                    "semantic_purpose": {"primary": "error", "confidence": 0.1, "all": ["error"]},
                    "key_features": ["syntax_error"],
                    "complexity_score": 1.0
                }
            }
    
    def _format_size(self, size_bytes: int) -> str:
        """Formata tamanho em bytes"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"