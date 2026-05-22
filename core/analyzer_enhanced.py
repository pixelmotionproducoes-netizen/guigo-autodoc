#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🤖 ENHANCED ANALYZER - Analisador Avançado de Código
==================================================
Análise semântica rica e completa para documentação profissional.
"""

import ast
import re
import os
import json
from pathlib import Path
from typing import Dict, List, Any, Tuple
from datetime import datetime
from collections import defaultdict


class EnhancedAnalyzer:
    """Analisador avançado com compreensão semântica"""
    
    def __init__(self, config_path: str = None):
        self.config = self._load_config(config_path)
        
    def _load_config(self, config_path: str = None) -> Dict:
        """Carrega configuração"""
        default_config = {
            "analysis_depth": "deep",
            "max_content_length": 5000,
            "include_code_samples": True,
            "detect_patterns": True,
            "generate_recommendations": True
        }
        
        if config_path and os.path.exists(config_path):
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                    return {**default_config, **user_config}
            except:
                pass
        
        return default_config
    
    def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """Análise completa de um arquivo"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            filename = os.path.basename(file_path)
            extension = os.path.splitext(filename)[1].lower()
            
            # Análise básica do arquivo
            file_info = self._get_file_info(file_path, content)
            
            # Análise específica por tipo
            if extension == '.py':
                analysis = self._analyze_python(content, file_path)
            elif extension == '.js':
                analysis = self._analyze_javascript(content, file_path)
            elif extension == '.md':
                analysis = self._analyze_markdown(content, file_path)
            elif extension == '.json':
                analysis = self._analyze_json(content, file_path)
            else:
                analysis = self._analyze_generic(content, file_path)
            
            # Combinar resultados
            return {
                **file_info,
                **analysis,
                "enhanced_analysis": {
                    "semantic_purpose": self._infer_semantic_purpose(content, filename),
                    "key_features": self._extract_key_features(content, extension),
                    "complexity_score": self._calculate_complexity_score(content),
                    "integration_points": self._find_integration_points(content),
                    "recommendations": self._generate_recommendations(content, filename)
                }
            }
            
        except Exception as e:
            return {
                "error": str(e),
                "file": file_path,
                "timestamp": datetime.now().isoformat()
            }
    
    def _get_file_info(self, file_path: str, content: str) -> Dict[str, Any]:
        """Informações básicas do arquivo"""
        stat = os.stat(file_path)
        
        lines = content.split('\n')
        non_empty_lines = [line for line in lines if line.strip()]
        
        return {
            "file_info": {
                "path": file_path,
                "name": os.path.basename(file_path),
                "extension": os.path.splitext(file_path)[1],
                "directory": os.path.dirname(file_path),
                "size_bytes": stat.st_size,
                "size_human": self._format_size(stat.st_size),
                "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "line_count": len(lines),
                "non_empty_lines": len(non_empty_lines),
                "empty_line_percentage": (len(lines) - len(non_empty_lines)) / max(1, len(lines)) * 100,
                "avg_line_length": sum(len(line) for line in lines) / max(1, len(lines))
            }
        }
    
    def _analyze_python(self, content: str, file_path: str) -> Dict[str, Any]:
        """Análise profunda de Python"""
        try:
            tree = ast.parse(content)
            
            return {
                "language": "Python",
                "imports": self._extract_python_imports(tree),
                "functions": self._extract_python_functions(tree),
                "classes": self._extract_python_classes(tree),
                "decorators": self._extract_decorators(content),
                "async_functions": self._extract_async_functions(tree),
                "exceptions": self._extract_exceptions(content),
                "comments": self._analyze_comments(content),
                "docstrings": self._extract_docstrings_complete(tree),
                "flask_routes": self._extract_flask_routes(content),
                "django_patterns": self._detect_django_patterns(content),
                "api_endpoints": self._find_api_endpoints(content),
                "database_operations": self._find_database_operations(content)
            }
        except SyntaxError as e:
            return {
                "language": "Python",
                "error": f"Syntax error: {str(e)}",
                "raw_analysis": self._quick_python_analysis(content)
            }
    
    def _extract_python_imports(self, tree: ast.AST) -> List[Dict]:
        """Extrai imports Python com contexto"""
        imports = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append({
                        "type": "import",
                        "module": alias.name,
                        "alias": alias.asname,
                        "category": self._categorize_import(alias.name),
                        "is_standard": self._is_standard_library(alias.name)
                    })
            elif isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    imports.append({
                        "type": "from_import",
                        "module": node.module or "",
                        "name": alias.name,
                        "alias": alias.asname,
                        "level": node.level,
                        "category": self._categorize_import(node.module or ""),
                        "is_standard": self._is_standard_library(node.module or "")
                    })
        
        return imports
    
    def _categorize_import(self, module_name: str) -> str:
        """Categoriza imports"""
        categories = {
            "web_framework": ["flask", "django", "fastapi", "tornado"],
            "database": ["sqlalchemy", "psycopg2", "mysql", "sqlite3"],
            "ai_ml": ["tensorflow", "torch", "sklearn", "transformers"],
            "data_science": ["pandas", "numpy", "matplotlib", "seaborn"],
            "async": ["asyncio", "aiohttp", "asyncpg"],
            "utils": ["os", "sys", "json", "datetime", "pathlib"]
        }
        
        for category, modules in categories.items():
            if any(mod in module_name.lower() for mod in modules):
                return category
        
        return "other"
    
    def _extract_python_functions(self, tree: ast.AST) -> List[Dict]:
        """Extrai funções Python detalhadas"""
        functions = []
        
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                func_info = {
                    "name": node.name,
                    "line": node.lineno,
                    "is_async": isinstance(node, ast.AsyncFunctionDef),
                    "args": self._extract_function_args(node),
                    "decorators": [d.id for d in node.decorator_list if hasattr(d, 'id')],
                    "returns": self._extract_return_type(node),
                    "complexity": self._calculate_function_complexity(node)
                }
                
                # Extrair docstring
                docstring = ast.get_docstring(node)
                if docstring:
                    func_info["docstring"] = docstring
                    func_info["docstring_summary"] = docstring.split('\n')[0] if '\n' in docstring else docstring
                
                # Extrair primeiras linhas do corpo
                if node.body:
                    func_info["body_preview"] = self._extract_body_preview(node.body)
                
                functions.append(func_info)
        
        return functions
    
    def _extract_function_args(self, node: ast.AST) -> Dict:
        """Extrai argumentos de função"""
        args = {
            "positional": [arg.arg for arg in node.args.args],
            "defaults": len(node.args.defaults),
            "varargs": node.args.vararg.arg if node.args.vararg else None,
            "kwargs": node.args.kwarg.arg if node.args.kwarg else None,
            "total": len(node.args.args) + len(node.args.defaults)
        }
        
        # Adicionar tipos se disponíveis (Python 3.5+)
        if hasattr(node.args, 'annotations'):
            args["annotations"] = [
                self._extract_annotation(arg.annotation) 
                for arg in node.args.args 
                if arg.annotation
            ]
        
        return args
    
    def _extract_python_classes(self, tree: ast.AST) -> List[Dict]:
        """Extrai classes Python detalhadas"""
        classes = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                class_info = {
                    "name": node.name,
                    "line": node.lineno,
                    "bases": [self._extract_base(base) for base in node.bases],
                    "methods": self._extract_class_methods(node),
                    "attributes": self._extract_class_attributes(node),
                    "decorators": [d.id for d in node.decorator_list if hasattr(d, 'id')]
                }
                
                # Docstring da classe
                docstring = ast.get_docstring(node)
                if docstring:
                    class_info["docstring"] = docstring
                    class_info["purpose"] = docstring.split('\n')[0] if '\n' in docstring else docstring
                
                # Identificar padrões
                class_info["patterns"] = self._identify_class_patterns(node)
                
                classes.append(class_info)
        
        return classes
    
    def _extract_class_methods(self, node: ast.ClassDef) -> List[Dict]:
        """Extrai métodos da classe"""
        methods = []
        
        for item in node.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                method_info = {
                    "name": item.name,
                    "is_async": isinstance(item, ast.AsyncFunctionDef),
                    "decorators": [d.id for d in item.decorator_list if hasattr(d, 'id')],
                    "args": len(item.args.args),
                    "is_magic": item.name.startswith('__') and item.name.endswith('__'),
                    "is_property": any('property' in str(d).lower() for d in item.decorator_list)
                }
                methods.append(method_info)
        
        return methods
    
    def _infer_semantic_purpose(self, content: str, filename: str) -> Dict[str, Any]:
        """Infere propósito semântico do arquivo"""
        content_lower = content.lower()
        filename_lower = filename.lower()
        
        purposes = {
            "main_application": self._is_main_application(content_lower, filename_lower),
            "configuration": self._is_configuration_file(content_lower, filename_lower),
            "api_controller": self._is_api_controller(content_lower, filename_lower),
            "data_model": self._is_data_model(content_lower, filename_lower),
            "utility": self._is_utility_file(content_lower, filename_lower),
            "test": self._is_test_file(content_lower, filename_lower),
            "migration": self._is_migration_file(content_lower, filename_lower),
            "cli_tool": self._is_cli_tool(content_lower, filename_lower)
        }
        
        # Determinar propósito principal
        primary_purpose = [p for p, is_true in purposes.items() if is_true]
        
        return {
            "primary": primary_purpose[0] if primary_purpose else "module",
            "all": primary_purpose,
            "confidence": self._calculate_purpose_confidence(content_lower, purposes)
        }
    
    def _is_main_application(self, content: str, filename: str) -> bool:
        """Verifica se é aplicação principal"""
        patterns = [
            r"if __name__ == ['\"]__main__['\"]",
            r"app\.run\(",
            r"main\(",
            r"flask\(.+app\b"
        ]
        
        return (any(re.search(p, content) for p in patterns) or 
                filename in ["app.py", "main.py", "server.py", "application.py"])
    
    def _is_api_controller(self, content: str, filename: str) -> bool:
        """Verifica se é controlador API"""
        patterns = [
            r"@app\.route",
            r"@api\.route",
            r"def (get|post|put|delete|patch)_",
            r"from flask_restful import",
            r"class.*Resource.*:"
        ]
        
        return any(re.search(p, content) for p in patterns)
    
    def _extract_key_features(self, content: str, extension: str) -> List[str]:
        """Extrai características principais"""
        features = []
        content_lower = content.lower()
        
        feature_map = {
            "web_framework": [
                ("flask", r"from flask import|flask\(|@app\.route"),
                ("django", r"from django|django\.|@login_required"),
                ("fastapi", r"from fastapi import|@app\.get|@app\.post")
            ],
            "database": [
                ("sqlalchemy", r"sqlalchemy|db\.session|Base = declarative_base"),
                ("orm", r"class.*\(.*Model.*\)|db\.Column"),
                ("migrations", r"alembic|migrate|upgrade\(|downgrade\(")
            ],
            "authentication": [
                ("jwt", r"jwt_required|jwt_encode|jwt_decode"),
                ("oauth", r"oauth|authlib"),
                ("session_auth", r"session\[|login_user|logout_user")
            ],
            "api": [
                ("rest_api", r"@app\.route|def (get|post|put|delete)_"),
                ("graphql", r"graphene|GraphQL"),
                ("websocket", r"websocket|@socketio")
            ],
            "async": [
                ("async_await", r"async def|await "),
                ("asyncio", r"asyncio\."),
                ("celery", r"celery|@task")
            ],
            "ai_ml": [
                ("tensorflow", r"tensorflow|tf\."),
                ("pytorch", r"torch|nn\."),
                ("scikit", r"sklearn|from sklearn")
            ]
        }
        
        for category, patterns in feature_map.items():
            for feature_name, pattern in patterns:
                if re.search(pattern, content_lower):
                    features.append(f"{category}/{feature_name}")
        
        # Features específicas por extensão
        if extension == '.py':
            if re.search(r"class.*Test.*:|def test_", content_lower):
                features.append("testing/pytest")
            if re.search(r"@click|argparse", content_lower):
                features.append("cli/command_line")
        
        return features[:10]  # Limitar a 10 features
    
    def _generate_recommendations(self, content: str, filename: str) -> List[str]:
        """Gera recomendações para o código"""
        recommendations = []
        content_lower = content.lower()
        
        # Verificar docstrings
        if not re.search(r'\"\"\"|\'\'\'', content_lower[:500]):
            recommendations.append("Adicionar docstring no início do arquivo")
        
        # Verificar imports organizados
        lines = content.split('\n')
        import_lines = [i for i, line in enumerate(lines) if line.strip().startswith(('import ', 'from '))]
        
        if import_lines:
            if max(import_lines) - min(import_lines) > 20:
                recommendations.append("Organizar imports em seções lógicas")
        
        # Verificar funções muito grandes
        if len(content) > 1000:
            recommendations.append("Considerar dividir arquivo muito grande em módulos")
        
        # Verificar configuração hardcoded
        hardcoded_patterns = [
            r"password\s*=\s*['\"].+?['\"]",
            r"api_key\s*=\s*['\"].+?['\"]",
            r"secret\s*=\s*['\"].+?['\"]"
        ]
        
        for pattern in hardcoded_patterns:
            if re.search(pattern, content_lower):
                recommendations.append("Mover valores sensíveis para variáveis de ambiente")
                break
        
        return recommendations
    
    def _quick_python_analysis(self, content: str) -> Dict[str, Any]:
        """Análise rápida de Python (fallback)"""
        # Contar funções e classes básicas
        functions = re.findall(r'def\s+(\w+)\s*\(', content)
        classes = re.findall(r'class\s+(\w+)\s*(?:\(|:)', content)
        imports = re.findall(r'^(?:from|import)\s+.+', content, re.MULTILINE)
        
        return {
            "function_count": len(functions),
            "class_count": len(classes),
            "import_count": len(imports),
            "functions": functions[:10],
            "classes": classes[:10]
        }
    
    def _format_size(self, size_bytes: int) -> str:
        """Formata tamanho em bytes para humano"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"
    
    # Métodos para outras linguagens (simplificados)
    def _analyze_javascript(self, content: str, file_path: str) -> Dict[str, Any]:
        functions = re.findall(r'(?:function\s+(\w+)|const\s+(\w+)\s*=\s*(?:\([^)]*\)\s*=>|function)|let\s+(\w+)\s*=\s*(?:\([^)]*\)\s*=>|function))', content)
        classes = re.findall(r'class\s+(\w+)', content)
        imports = re.findall(r'import\s+.+from|require\(', content)
        
        return {
            "language": "JavaScript",
            "functions": [f for match in functions for f in match if f][:20],
            "classes": classes[:10],
            "imports": imports[:10]
        }
    
    def _analyze_markdown(self, content: str, file_path: str) -> Dict[str, Any]:
        headers = re.findall(r'^(#{1,6})\s+(.+)$', content, re.MULTILINE)
        links = re.findall(r'\[([^\]]+)\]\(([^)]+)\)', content)
        code_blocks = content.count('```')
        
        return {
            "language": "Markdown",
            "headers": [{"level": len(h[0]), "text": h[1]} for h in headers],
            "link_count": len(links),
            "code_blocks": code_blocks
        }
    
    def _analyze_json(self, content: str, file_path: str) -> Dict[str, Any]:
        try:
            data = json.loads(content)
            return {
                "language": "JSON",
                "is_valid": True,
                "type": "array" if isinstance(data, list) else "object",
                "keys": list(data.keys()) if isinstance(data, dict) else ["array_items"],
                "item_count": len(data) if isinstance(data, (dict, list)) else 1
            }
        except:
            return {
                "language": "JSON",
                "is_valid": False
            }
    
    def _analyze_generic(self, content: str, file_path: str) -> Dict[str, Any]:
        return {
            "language": "Generic",
            "preview": content[:500],
            "has_code": any(char in content for char in ['{', '}', '=', ';', '<', '>'])
        }