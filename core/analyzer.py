#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔍 Code Analyzer - Analisador Profissional de Código
====================================================

Analisa código fonte e extrai informações estruturadas.
"""

import os
import json
import ast
import re
from datetime import datetime
from typing import Dict, List, Any
from core.config import ConfigManager
from core import safe_makedirs, is_forbidden_path, sanitize_name

class CodeAnalyzer:
    def __init__(self, config_path: str = None):
        self.config_manager = ConfigManager(config_path)
        self.supported_extensions = {
            '.py': self._analyze_python,
            '.js': self._analyze_javascript,
            '.html': self._analyze_html,
            '.css': self._analyze_css,
            '.md': self._analyze_markdown,
            '.txt': self._analyze_text,
            '.json': self._analyze_json
        }
    
    def process_all_files(self, enhancer=None):
        """Processa todos os arquivos configurados - APENAS UMA VEZ"""
        watch_paths = self.config_manager.get_watch_paths()
        
        if not watch_paths:
            print("⚠️ Nenhum caminho configurado para análise")
            return
        
        # ✅ PROCESSAR CADA CAMINHO APENAS UMA VEZ
        processed_files = set()  # Para evitar processamento duplicado
        
        # Processar cada caminho
        for path in watch_paths:
            if os.path.exists(path):
                self._process_path_once(path, enhancer, processed_files)
            else:
                print(f"❌ Caminho não encontrado: {path}")

    def _process_path_once(self, path: str, enhancer=None, processed_files=None):
        """Processa um caminho (arquivo ou diretório) apenas uma vez"""
        if processed_files is None:
            processed_files = set()
            
        if os.path.isfile(path):
            if self._should_process_file(path) and path not in processed_files:
                processed_files.add(path)
                self._process_file(path, enhancer)
        elif os.path.isdir(path):
            for root, dirs, files in os.walk(path):
                # Filtrar diretórios excluídos
                dirs[:] = [d for d in dirs if self._should_process_file(os.path.join(root, d))]
                
                for file in files:
                    file_path = os.path.join(root, file)
                    if self._should_process_file(file_path) and file_path not in processed_files:
                        processed_files.add(file_path)
                        self._process_file(file_path, enhancer)
    
    def _should_process_file(self, file_path: str) -> bool:
        """Verifica se arquivo deve ser processado - PROTEÇÃO MÁXIMA"""
        try:
            # ✅ NÃO PROCESSAR ARQUIVOS DE DOCUMENTAÇÃO OU TEMPORÁRIOS
            filename = os.path.basename(file_path)
            if (filename.endswith('_doc.md') or 
                filename == 'info_execucao.json' or 
                filename.startswith('relatorio_') or
                filename == 'temp_config.json' or
                'temp_config' in filename or
                'session_config' in filename or
                filename.startswith('session_')):
                return False
                
            # ✅ NÃO PROCESSAR PASTAS DE SAÍDA
            abs_file_path = os.path.abspath(file_path)
            outputs_path = os.path.abspath("./auto_doc/outputs")
            if outputs_path.lower() in abs_file_path.lower():
                return False
                
            # Verificar extensão
            _, ext = os.path.splitext(file_path)
            if ext.lower() not in self.config_manager.get_include_extensions():
                return False
            
            # Verificar padrões de exclusão
            relative_path = os.path.relpath(file_path)
            for pattern in self.config_manager.get_exclude_patterns():
                if pattern in relative_path or pattern in file_path:
                    return False
            
            return True
        except:
            return False
    
    def _process_file(self, file_path: str, enhancer=None):
        """Processa arquivo individual"""
        try:
            print(f"🎯 Processando: {file_path}")
            
            # Ler conteúdo do arquivo
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Analisar código
            analysis = self._analyze_file(file_path, content)
            
            # Enriquecer com IA (se disponível)
            # seguro: usar AIEnhancer.enrich se disponível, senão fallback para analysis bruto
            if enhancer and hasattr(enhancer, "enrich"):
                try:
                    enhanced_analysis = enhancer.enrich(analysis.get("file_info", {}).get("name", "file"), str(analysis))
                except Exception:
                    enhanced_analysis = analysis
            else:
                enhanced_analysis = analysis
            
            # Gerar documentação
            documentation = self._generate_documentation(analysis)
            
            # Salvar documentação
            outputs_base = os.path.abspath(self.config_manager.get_output_path() or "./auto_doc/outputs")
            if is_forbidden_path(outputs_base):
                print(f"⚠️ Saída bloqueada (nome proibido): {outputs_base}")
                return
            safe_makedirs(outputs_base, exist_ok=True)

            # gerar nome do arquivo de documentação sanitizado
            base_name = sanitize_name(os.path.splitext(os.path.basename(file_path))[0])
            doc_file = os.path.join(outputs_base, f"{base_name}.md")
            
            with open(doc_file, 'w', encoding='utf-8') as f:
                f.write(documentation)
            
            print(f"✅ Documentação salva: {doc_file}")
            
        except Exception as e:
            print(f"❌ Erro processando {file_path}: {e}")
    
    def _analyze_file(self, file_path: str, content: str) -> Dict[str, Any]:
        """Analisa arquivo e extrai informações"""
        _, ext = os.path.splitext(file_path)
        analysis_func = self.supported_extensions.get(ext.lower(), self._analyze_generic)
        
        # Informações básicas do arquivo
        stat = os.stat(file_path)
        basic_info = {
            "file_info": {
                "path": file_path,
                "name": os.path.basename(file_path),
                "extension": ext,
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat()
            },
            "content_info": {
                "lines": len(content.split('\n')),
                "characters": len(content),
                "words": len(content.split())
            }
        }
        
        # Análise específica por tipo de arquivo
        try:
            specific_analysis = analysis_func(content)
            return {**basic_info, **specific_analysis}
        except Exception as e:
            return {**basic_info, "error": str(e)}
    
    def _analyze_python(self, content: str) -> Dict[str, Any]:
        """Analisa código Python"""
        try:
            tree = ast.parse(content)
            return {
                "language": "Python",
                "imports": self._extract_imports(tree),
                "functions": self._extract_functions(tree),
                "classes": self._extract_classes(tree),
                "docstrings": self._extract_docstrings(tree)
            }
        except SyntaxError as e:
            return {"language": "Python", "error": f"Syntax error: {str(e)}"}
    
    def _extract_imports(self, tree: ast.AST) -> List[Dict[str, str]]:
        """Extrai imports do código Python"""
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append({
                        "type": "import",
                        "name": alias.name,
                        "alias": alias.asname
                    })
            elif isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    imports.append({
                        "type": "from_import",
                        "module": node.module or "",
                        "name": alias.name,
                        "alias": alias.asname
                    })
        return imports
    
    def _extract_functions(self, tree: ast.AST) -> List[Dict[str, Any]]:
        """Extrai funções do código Python"""
        functions = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                func_info = {
                    "name": node.name,
                    "line": node.lineno,
                    "args": [arg.arg for arg in node.args.args]
                }
                
                # Extrair docstring
                if (node.body and 
                    isinstance(node.body[0], ast.Expr) and 
                    isinstance(node.body[0].value, ast.Str)):
                    func_info["docstring"] = node.body[0].value.s
                
                functions.append(func_info)
        return functions
    
    def _extract_classes(self, tree: ast.AST) -> List[Dict[str, Any]]:
        """Extrai classes do código Python"""
        classes = []
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                class_info = {
                    "name": node.name,
                    "line": node.lineno,
                    "bases": [getattr(base, 'id', str(base)) for base in node.bases],
                    "methods": []
                }
                
                # Extrair métodos
                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        method_info = {
                            "name": item.name,
                            "line": item.lineno,
                            "args": [arg.arg for arg in item.args.args]
                        }
                        class_info["methods"].append(method_info)
                
                # Extrair docstring
                if (node.body and 
                    isinstance(node.body[0], ast.Expr) and 
                    isinstance(node.body[0].value, ast.Str)):
                    class_info["docstring"] = node.body[0].value.s
                
                classes.append(class_info)
        return classes
    
    def _extract_docstrings(self, tree: ast.AST) -> Dict[str, str]:
        """Extrai docstrings do código Python"""
        docstrings = {}
        
        # Docstring do módulo
        if (tree.body and 
            isinstance(tree.body[0], ast.Expr) and 
            isinstance(tree.body[0].value, ast.Str)):
            docstrings["module"] = tree.body[0].value.s
        
        return docstrings
    
    def _analyze_javascript(self, content: str) -> Dict[str, Any]:
        """Analisa código JavaScript"""
        functions = re.findall(r'function\s+(\w+)\s*\([^)]*\)', content)
        arrow_functions = re.findall(r'(\w+)\s*=\s*\([^)]*\)\s*=>', content)
        classes = re.findall(r'class\s+(\w+)', content)
        
        return {
            "language": "JavaScript",
            "functions": [{"name": f} for f in functions + arrow_functions],
            "classes": [{"name": c} for c in classes]
        }
    
    def _analyze_html(self, content: str) -> Dict[str, Any]:
        """Analisa código HTML"""
        tags = list(set(re.findall(r'<(\w+)', content)))
        return {
            "language": "HTML",
            "tags": tags[:20]  # Limitar para não sobrecarregar
        }
    
    def _analyze_css(self, content: str) -> Dict[str, Any]:
        """Analisa código CSS"""
        selectors = re.findall(r'^[^{]+(?={)', content, re.MULTILINE)
        return {
            "language": "CSS",
            "selectors": [sel.strip() for sel in selectors[:30]]
        }
    
    def _analyze_markdown(self, content: str) -> Dict[str, Any]:
        """Analisa documento Markdown"""
        headers = re.findall(r'^(#{1,6})\s+(.*)', content, re.MULTILINE)
        return {
            "language": "Markdown",
            "headers": [{"level": len(h[0]), "text": h[1]} for h in headers[:20]]
        }
    
    def _analyze_text(self, content: str) -> Dict[str, Any]:
        """Analisa arquivo de texto"""
        lines = content.split('\n')
        return {
            "language": "Text",
            "paragraphs": len([line for line in lines if line.strip()]),
            "preview": content[:500]
        }
    
    def _analyze_json(self, content: str) -> Dict[str, Any]:
        """Analisa arquivo JSON"""
        try:
            data = json.loads(content)
            return {
                "language": "JSON",
                "keys": list(data.keys()) if isinstance(data, dict) else []
            }
        except json.JSONDecodeError as e:
            return {"language": "JSON", "error": str(e)}
    
    def _analyze_generic(self, content: str) -> Dict[str, Any]:
        """Análise genérica para arquivos não suportados"""
        return {
            "language": "Generic",
            "size_category": self._categorize_size(len(content)),
            "preview": content[:500]
        }
    
    def _categorize_size(self, size: int) -> str:
        """Categoriza tamanho do arquivo"""
        if size < 1024:
            return "small (<1KB)"
        elif size < 1024 * 1024:
            return "medium (<1MB)"
        else:
            return "large (>1MB)"
    
    def _generate_documentation(self, analysis: Dict[str, Any]) -> str:
        """Gera documentação formatada"""
        file_info = analysis.get("file_info", {})
        content_info = analysis.get("content_info", {})
        
        # Cabeçalho
        doc = f"""# 📄 {file_info.get('name', 'Documento')} - Documentação Automática

📅 **Gerado em:** {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}
📁 **Arquivo:** {file_info.get('path', 'N/A')}
🔧 **Tipo:** {file_info.get('extension', 'N/A').upper()}
📏 **Tamanho:** {file_info.get('size', 0)} bytes
📊 **Linhas:** {content_info.get('lines', 0)}
🔤 **Palavras:** {content_info.get('words', 0)}

---

"""
        
        # Informações específicas por linguagem
        language = analysis.get("language", "Generic")
        doc += f"## 🌐 Linguagem: {language}\n\n"
        
        if language == "Python":
            # Imports
            imports = analysis.get("imports", [])
            if imports:
                doc += "### 📦 Imports\n\n"
                for imp in imports[:15]:  # Limitar para não sobrecarregar
                    if imp["type"] == "import":
                        doc += f"- `import {imp['name']}`" + (f" as `{imp['alias']}`" if imp["alias"] else "") + "\n"
                    else:
                        doc += f"- `from {imp['module']} import {imp['name']}`" + (f" as `{imp['alias']}`" if imp["alias"] else "") + "\n"
                if len(imports) > 15:
                    doc += f"\n... e mais {len(imports) - 15} imports\n"
                doc += "\n"
            
            # Funções
            functions = analysis.get("functions", [])
            if functions:
                doc += "### ⚙️ Funções\n\n"
                for func in functions[:10]:
                    doc += f"#### `{func['name']}`\n"
                    if func.get("args"):
                        doc += f"- **Parâmetros:** {', '.join(func['args'])}\n"
                    if func.get("docstring"):
                        doc += f"- **Descrição:** {func['docstring'][:200]}{'...' if len(func['docstring']) > 200 else ''}\n"
                    doc += "\n"
                if len(functions) > 10:
                    doc += f"... e mais {len(functions) - 10} funções\n\n"
            
            # Classes
            classes = analysis.get("classes", [])
            if classes:
                doc += "### 🏗️ Classes\n\n"
                for cls in classes[:5]:
                    doc += f"#### `class {cls['name']}`\n"
                    if cls.get("bases") and cls["bases"][0]:
                        doc += f"- **Herança:** {', '.join(cls['bases'])}\n"
                    if cls.get("docstring"):
                        doc += f"- **Descrição:** {cls['docstring'][:200]}{'...' if len(cls['docstring']) > 200 else ''}\n"
                    if cls.get("methods"):
                        doc += f"- **Métodos:** {', '.join([m['name'] for m in cls['methods'][:10]])}\n"
                    doc += "\n"
                if len(classes) > 5:
                    doc += f"... e mais {len(classes) - 5} classes\n\n"
        
        elif language == "JavaScript":
            functions = analysis.get("functions", [])
            classes = analysis.get("classes", [])
            
            if functions:
                doc += "### ⚙️ Funções\n\n"
                for func in functions[:15]:
                    doc += f"- `{func['name']}`\n"
                if len(functions) > 15:
                    doc += f"\n... e mais {len(functions) - 15} funções\n"
                doc += "\n"
            
            if classes:
                doc += "### 🏗️ Classes\n\n"
                for cls in classes[:10]:
                    doc += f"- `class {cls['name']}`\n"
                if len(classes) > 10:
                    doc += f"\n... e mais {len(classes) - 10} classes\n"
                doc += "\n"
        
        # Análise com IA
        ai_enhancement = analysis.get("ai_enhancement", {})
        if ai_enhancement:
            doc += "## 🤖 Análise com Inteligência Artificial\n\n"
            
            # Explicação
            explanation = ai_enhancement.get("explanation", "")
            if explanation:
                doc += f"### 🎯 Visão Geral\n\n{explanation}\n\n"
            
            # Componentes
            components = ai_enhancement.get("components", [])
            if components:
                doc += "### 🧩 Componentes Identificados\n\n"
                for component in components[:10]:
                    doc += f"- **{component.get('name', 'desconhecido')}** ({component.get('type', 'componente')})\n"
                    doc += f"  - Propósito: {component.get('purpose', 'não especificado')}\n"
                    if component.get('usage_example'):
                        doc += f"  - Exemplo: `{component['usage_example']}`\n"
                if len(components) > 10:
                    doc += f"\n... e mais {len(components) - 10} componentes\n"
                doc += "\n"
            
            # Padrões
            patterns = ai_enhancement.get("patterns", [])
            if patterns and patterns != ["Nenhum padrão específico identificado"]:
                doc += "### 🎨 Padrões de Design\n\n"
                for pattern in patterns[:15]:
                    doc += f"- {pattern}\n"
                if len(patterns) > 15:
                    doc += f"\n... e mais {len(patterns) - 15} padrões\n"
                doc += "\n"
        
        # Conteúdo de amostra
        preview = None
        if "preview" in analysis:
            preview = analysis["preview"]
        elif "content_info" in analysis:
            # Para arquivos genéricos, mostrar início do conteúdo
            file_path = file_info.get("path", "")
            if file_path and os.path.exists(file_path):
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        preview = f.read()[:500]
                except:
                    pass
        
        if preview:
            doc += "## 📝 Conteúdo de Amostra\n\n"
            doc += "```" + file_info.get('extension', '')[1:] + "\n"
            doc += preview
            doc += "\n```\n\n"
        
        # Rodapé
        doc += "---\n\n"
        doc += f"📄 *Documento gerado automaticamente por AutoDoc Pro*\n"
        doc += f"⏰ *Processado em: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}*\n"
        
        return doc
    
    def _save_documentation(self, file_path: str, documentation: str):
        """Salva documentação - MODO SEGURO E ÚNICO"""
        try:
            # ✅ USAR O OUTPUT_PATH CORRETO
            output_path = self.config_manager.get_output_path()
            
            # ✅ SEMPRE SALVAR DIRETAMENTE NO OUTPUT_PATH (sem subpastas)
            filename = os.path.basename(file_path)
            name_without_ext = os.path.splitext(filename)[0]
            doc_file = os.path.join(output_path, f"{name_without_ext}_doc.md")
            
            with open(doc_file, 'w', encoding='utf-8') as f:
                f.write(documentation)
            
            print(f"✅ Documentação salva: {doc_file}")
            
        except Exception as e:
            print(f"❌ Erro ao salvar documentação: {e}")
