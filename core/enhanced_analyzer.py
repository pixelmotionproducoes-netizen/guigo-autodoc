# enhanced_analyzer.py - VERSÃO CORRIGIDA
# Substitua o arquivo inteiro por esta versão:

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🤖 ENHANCED ANALYZER - Analisador Avançado de Código CORRIGIDO
===============================================================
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
                analysis = self._analyze_python_safe(content, file_path)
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
    
    def _analyze_python_safe(self, content: str, file_path: str) -> Dict[str, Any]:
        """Análise segura de Python com fallbacks"""
        try:
            tree = ast.parse(content)
            
            # Usar métodos seguros
            imports = self._extract_python_imports_safe(tree)
            functions = self._extract_python_functions_safe(tree)
            classes = self._extract_python_classes_safe(tree)
            
            return {
                "language": "Python",
                "imports": imports,
                "functions": functions,
                "classes": classes,
                "decorators": self._extract_decorators(content),
                "async_functions": self._count_async_functions(content),
                "exceptions": self._extract_exceptions(content),
                "comments": self._analyze_comments(content),
                "docstrings": self._extract_docstrings_simple(content),
                "flask_routes": self._extract_flask_routes(content),
                "api_endpoints": self._find_api_endpoints(content),
                "database_operations": self._find_database_operations(content)
            }
        except SyntaxError as e:
            return {
                "language": "Python",
                "error": f"Syntax error: {str(e)}",
                "raw_analysis": self._quick_python_analysis(content)
            }
        except Exception as e:
            # Fallback para análise básica
            return {
                "language": "Python",
                "error": f"AST error: {str(e)}",
                "simple_analysis": self._simple_python_analysis(content)
            }
    
    def _extract_python_imports_safe(self, tree: ast.AST) -> List[Dict]:
        """Extrai imports Python de forma segura"""
        imports = []
        
        try:
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.append({
                            "type": "import",
                            "module": alias.name,
                            "alias": alias.asname or "",
                            "category": self._categorize_import(alias.name)
                        })
                elif isinstance(node, ast.ImportFrom):
                    module_name = node.module or ""
                    for alias in node.names:
                        imports.append({
                            "type": "from_import",
                            "module": module_name,
                            "name": alias.name,
                            "alias": alias.asname or "",
                            "level": node.level,
                            "category": self._categorize_import(module_name)
                        })
        except:
            # Fallback para regex se AST falhar
            imports = self._extract_imports_regex(ast.unparse(tree) if hasattr(ast, 'unparse') else str(tree))
        
        return imports
    
    def _extract_python_functions_safe(self, tree: ast.AST) -> List[Dict]:
        """Extrai funções Python de forma segura"""
        functions = []
        
        try:
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    try:
                        func_info = {
                            "name": node.name,
                            "line": getattr(node, 'lineno', 0),
                            "is_async": isinstance(node, ast.AsyncFunctionDef),
                            "args_count": len(node.args.args) if hasattr(node.args, 'args') else 0,
                            "has_decorators": len(node.decorator_list) > 0,
                            "decorator_count": len(node.decorator_list)
                        }
                        
                        # Extrair docstring simples
                        if node.body and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant):
                            docstring = node.body[0].value.value
                            if isinstance(docstring, str):
                                func_info["has_docstring"] = True
                                func_info["docstring_preview"] = docstring[:100]
                        
                        functions.append(func_info)
                    except:
                        # Fallback para informações básicas
                        functions.append({
                            "name": node.name,
                            "is_async": isinstance(node, ast.AsyncFunctionDef)
                        })
        except:
            # Se AST falhar, usar regex
            functions = self._extract_functions_regex(ast.unparse(tree) if hasattr(ast, 'unparse') else str(tree))
        
        return functions[:50]  # Limitar a 50 funções
    
    def _extract_python_classes_safe(self, tree: ast.AST) -> List[Dict]:
        """Extrai classes Python de forma segura"""
        classes = []
        
        try:
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    try:
                        class_info = {
                            "name": node.name,
                            "line": getattr(node, 'lineno', 0),
                            "base_count": len(node.bases),
                            "method_count": 0,
                            "has_decorators": len(node.decorator_list) > 0
                        }
                        
                        # Contar métodos
                        for item in node.body:
                            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                                class_info["method_count"] += 1
                        
                        # Extrair docstring
                        if node.body and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant):
                            docstring = node.body[0].value.value
                            if isinstance(docstring, str):
                                class_info["has_docstring"] = True
                                class_info["docstring_preview"] = docstring[:100]
                        
                        classes.append(class_info)
                    except:
                        # Fallback básico
                        classes.append({"name": node.name})
        except:
            # Se AST falhar, usar regex
            classes = self._extract_classes_regex(ast.unparse(tree) if hasattr(ast, 'unparse') else str(tree))
        
        return classes[:20]  # Limitar a 20 classes
    
    def _simple_python_analysis(self, content: str) -> Dict[str, Any]:
        """Análise simples de Python usando regex"""
        return {
            "function_count": len(re.findall(r'^def\s+(\w+)', content, re.MULTILINE)),
            "class_count": len(re.findall(r'^class\s+(\w+)', content, re.MULTILINE)),
            "import_count": len(re.findall(r'^(?:from|import)\s+', content, re.MULTILINE)),
            "decorator_count": len(re.findall(r'^@\w+', content, re.MULTILINE)),
            "async_count": len(re.findall(r'async\s+def', content)),
            "function_names": re.findall(r'^def\s+(\w+)', content, re.MULTILINE)[:10],
            "class_names": re.findall(r'^class\s+(\w+)', content, re.MULTILINE)[:10]
        }
    
    def _extract_imports_regex(self, content: str) -> List[Dict]:
        """Extrai imports usando regex"""
        imports = []
        
        # Padrão para imports
        import_pattern = r'^import\s+([\w\., ]+)'
        from_pattern = r'^from\s+(\w+(?:\.\w+)*)\s+import\s+([\w\., *]+)'
        
        lines = content.split('\n')
        for line in lines:
            line = line.strip()
            
            # Import simples
            import_match = re.match(import_pattern, line)
            if import_match:
                modules = import_match.group(1).split(',')
                for module in modules:
                    module = module.strip()
                    if module:
                        imports.append({
                            "type": "import",
                            "module": module,
                            "alias": "",
                            "category": self._categorize_import(module)
                        })
            
            # From import
            from_match = re.match(from_pattern, line)
            if from_match:
                module = from_match.group(1)
                imports_list = from_match.group(2).split(',')
                for imp in imports_list:
                    imp = imp.strip()
                    if imp:
                        # Verificar se tem alias
                        if ' as ' in imp:
                            name, alias = imp.split(' as ')
                            name, alias = name.strip(), alias.strip()
                        else:
                            name, alias = imp, ""
                        
                        imports.append({
                            "type": "from_import",
                            "module": module,
                            "name": name,
                            "alias": alias,
                            "category": self._categorize_import(module)
                        })
        
        return imports
    
    def _extract_functions_regex(self, content: str) -> List[Dict]:
        """Extrai funções usando regex"""
        functions = []
        
        # Padrão para funções (incluindo async)
        func_pattern = r'^(async\s+)?def\s+(\w+)\s*\([^)]*\)\s*:'
        
        lines = content.split('\n')
        current_line = 0
        
        for i, line in enumerate(lines):
            line = line.strip()
            match = re.match(func_pattern, line)
            if match:
                is_async = bool(match.group(1))
                func_name = match.group(2)
                
                functions.append({
                    "name": func_name,
                    "line": i + 1,
                    "is_async": is_async,
                    "args_count": self._count_args_from_line(line)
                })
        
        return functions
    
    def _extract_classes_regex(self, content: str) -> List[Dict]:
        """Extrai classes usando regex"""
        classes = []
        
        # Padrão para classes
        class_pattern = r'^class\s+(\w+)(?:\(([^)]*)\))?\s*:'
        
        lines = content.split('\n')
        
        for i, line in enumerate(lines):
            line = line.strip()
            match = re.match(class_pattern, line)
            if match:
                class_name = match.group(1)
                bases = match.group(2) or ""
                
                classes.append({
                    "name": class_name,
                    "line": i + 1,
                    "base_count": len([b for b in bases.split(',') if b.strip()]) if bases else 0
                })
        
        return classes
    
    def _count_args_from_line(self, line: str) -> int:
        """Conta argumentos a partir da linha de função"""
        # Extrair conteúdo entre parênteses
        match = re.search(r'\(([^)]*)\)', line)
        if not match:
            return 0
        
        args_str = match.group(1)
        if not args_str.strip():
            return 0
        
        # Contar argumentos (simplificado)
        args = [arg.strip() for arg in args_str.split(',') if arg.strip()]
        return len(args)
    
    def _categorize_import(self, module_name: str) -> str:
        """Categoriza imports"""
        if not module_name:
            return "unknown"
        
        categories = {
            "web_framework": ["flask", "django", "fastapi", "tornado"],
            "database": ["sqlalchemy", "psycopg2", "mysql", "sqlite3"],
            "ai_ml": ["tensorflow", "torch", "sklearn", "transformers"],
            "data_science": ["pandas", "numpy", "matplotlib", "seaborn"],
            "async": ["asyncio", "aiohttp", "asyncpg"],
            "utils": ["os", "sys", "json", "datetime", "pathlib", "typing"],
            "testing": ["pytest", "unittest", "mock"],
            "cli": ["click", "argparse", "typer"]
        }
        
        module_lower = module_name.lower()
        for category, modules in categories.items():
            if any(mod in module_lower for mod in modules):
                return category
        
        return "other"
    
    def _infer_semantic_purpose(self, content: str, filename: str) -> Dict[str, Any]:
        """Infere propósito semântico do arquivo"""
        content_lower = content.lower()
        filename_lower = filename.lower()
        
        # Verificar padrões
        is_main_app = any(pattern in content_lower for pattern in [
            "if __name__ == '__main__'", 
            "app.run(", 
            "flask(__name__)"
        ]) or filename in ["app.py", "main.py", "server.py"]
        
        is_config = any(pattern in content_lower for pattern in [
            "config", "settings", "configuration", "DEBUG ="
        ]) or "config" in filename_lower or "settings" in filename_lower
        
        is_api = any(pattern in content_lower for pattern in [
            "@app.route", "@api.route", "def get_", "def post_", "def put_", "def delete_"
        ])
        
        is_test = "test" in filename_lower or "def test_" in content_lower or "import pytest" in content_lower
        
        # Determinar propósito
        purposes = []
        if is_main_app:
            purposes.append("main_application")
        if is_config:
            purposes.append("configuration")
        if is_api:
            purposes.append("api_controller")
        if is_test:
            purposes.append("test")
        
        if not purposes:
            if "class" in content_lower and "def " in content_lower:
                purposes.append("module")
            elif "def " in content_lower:
                purposes.append("utility")
            else:
                purposes.append("data_file")
        
        return {
            "primary": purposes[0] if purposes else "unknown",
            "all": purposes,
            "confidence": 0.8 if purposes else 0.5
        }
    
    def _extract_key_features(self, content: str, extension: str) -> List[str]:
        """Extrai características principais"""
        features = []
        content_lower = content.lower()
        
        # Verificar características comuns
        if "@app.route" in content_lower:
            features.append("web_framework/flask")
        
        if "flask_restful" in content_lower:
            features.append("api/rest")
        
        if "sqlalchemy" in content_lower or "db.session" in content_lower:
            features.append("database/orm")
        
        if "jwt" in content_lower or "jwt_required" in content_lower:
            features.append("authentication/jwt")
        
        if "async def" in content_lower:
            features.append("async/await")
        
        if "import pandas" in content_lower or "import numpy" in content_lower:
            features.append("data_science/analysis")
        
        if "import tensorflow" in content_lower or "import torch" in content_lower:
            features.append("ai_ml/deep_learning")
        
        # Verificar por extensão
        if extension == '.py':
            if "@click" in content_lower:
                features.append("cli/command_line")
            if "def test_" in content_lower:
                features.append("testing/unit_tests")
        
        return features[:10]
    
    def _calculate_complexity_score(self, content: str) -> float:
        """Calcula pontuação de complexidade"""
        lines = content.split('\n')
        line_count = len(lines)
        
        if line_count < 50:
            return 1.0
        elif line_count < 200:
            return 2.0
        elif line_count < 500:
            return 3.0
        elif line_count < 1000:
            return 4.0
        else:
            return 5.0
    
    def _find_integration_points(self, content: str) -> List[str]:
        """Encontra pontos de integração"""
        points = []
        
        if "@app.route" in content:
            points.append("HTTP endpoints")
        
        if "requests.get" in content or "requests.post" in content:
            points.append("External API calls")
        
        if "sql" in content.lower() or "database" in content.lower():
            points.append("Database connections")
        
        if "redis" in content.lower() or "rabbitmq" in content.lower():
            points.append("Message queues")
        
        if "import socket" in content or "websocket" in content.lower():
            points.append("Network sockets")
        
        return points
    
    def _generate_recommendations(self, content: str, filename: str) -> List[str]:
        """Gera recomendações para o código"""
        recommendations = []
        content_lower = content.lower()
        
        # Verificar docstrings
        if not ('"""' in content_lower[:500] or "'''" in content_lower[:500]):
            recommendations.append("Adicionar docstring no início do arquivo")
        
        # Verificar imports desorganizados
        import_lines = [i for i, line in enumerate(content.split('\n')) 
                       if line.strip().startswith(('import ', 'from '))]
        
        if import_lines and max(import_lines) - min(import_lines) > 10:
            recommendations.append("Organizar imports em seções lógicas")
        
        # Verificar arquivos muito grandes
        if len(content) > 5000:
            recommendations.append("Considerar dividir arquivo muito grande em módulos")
        
        # Verificar configurações hardcoded
        sensitive_patterns = [
            r'api_key\s*=\s*["\'][^"\']+["\']',
            r'password\s*=\s*["\'][^"\']+["\']',
            r'secret\s*=\s*["\'][^"\']+["\']'
        ]
        
        for pattern in sensitive_patterns:
            if re.search(pattern, content_lower):
                recommendations.append("Mover valores sensíveis para variáveis de ambiente")
                break
        
        # Verificar funções muito longas
        function_pattern = r'def \w+\([^)]*\):'
        functions = re.finditer(function_pattern, content)
        
        for match in functions:
            func_start = match.start()
            # Encontrar fim da função (próxima função ou fim do arquivo)
            next_func = re.search(r'\ndef \w+\(', content[func_start + 1:])
            if next_func:
                func_end = func_start + next_func.start() + 1
            else:
                func_end = len(content)
            
            func_content = content[func_start:func_end]
            if func_content.count('\n') > 50:
                recommendations.append("Funções muito longas (>50 linhas) podem ser divididas")
                break
        
        return recommendations[:5]  # Limitar a 5 recomendações
    
    def _format_size(self, size_bytes: int) -> str:
        """Formata tamanho em bytes para humano"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"
    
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
    
    # Métodos auxiliares
    def _extract_decorators(self, content: str) -> List[str]:
        return re.findall(r'@(\w+)', content)[:10]
    
    def _count_async_functions(self, content: str) -> int:
        return len(re.findall(r'async\s+def', content))
    
    def _extract_exceptions(self, content: str) -> List[str]:
        return re.findall(r'except (\w+):', content)
    
    def _analyze_comments(self, content: str) -> Dict:
        lines = content.split('\n')
        comment_lines = [l for l in lines if l.strip().startswith('#')]
        return {
            "count": len(comment_lines),
            "percentage": len(comment_lines) / max(1, len(lines)) * 100
        }
    
    def _extract_docstrings_simple(self, content: str) -> Dict:
        """Extrai docstrings de forma simples"""
        docstrings = {}
        
        # Procurar docstring de módulo
        module_docstring_match = re.search(r'^["\']{3}(.*?)["\']{3}', content, re.DOTALL)
        if module_docstring_match:
            docstrings["module"] = module_docstring_match.group(1).strip()
        
        return docstrings
    
    def _extract_flask_routes(self, content: str) -> List[str]:
        routes = re.findall(r'@app\.route\(["\']([^"\']+)["\']\)', content)
        return routes[:20]
    
    def _find_api_endpoints(self, content: str) -> List[Dict]:
        endpoints = []
        
        # Procurar rotas Flask
        route_matches = re.finditer(r'@app\.(get|post|put|delete|patch)\(["\']([^"\']+)["\']\)', content)
        for match in route_matches:
            endpoints.append({
                "method": match.group(1).upper(),
                "path": match.group(2),
                "framework": "Flask"
            })
        
        return endpoints[:10]
    
    def _find_database_operations(self, content: str) -> List[str]:
        ops = []
        patterns = [
            r'db\.session\.',
            r'\.query\(', 
            r'\.filter\(',
            r'\.all\(\)',
            r'\.first\(\)'
        ]
        
        for pattern in patterns:
            if re.search(pattern, content):
                ops.append(pattern.replace('\\', ''))
        
        return ops
    
    def _quick_python_analysis(self, content: str) -> Dict[str, Any]:
        """Análise rápida de Python (fallback)"""
        return {
            "function_count": len(re.findall(r'^def\s+(\w+)', content, re.MULTILINE)),
            "class_count": len(re.findall(r'^class\s+(\w+)', content, re.MULTILINE)),
            "import_count": len(re.findall(r'^(?:from|import)\s+', content, re.MULTILINE)),
            "decorator_count": len(re.findall(r'^@\w+', content, re.MULTILINE))
        }