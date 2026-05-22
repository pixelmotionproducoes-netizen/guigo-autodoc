#!/usr/bin/env python3
# filepath: c:\Projetos\guigo_autodoc\core\documentation_generator.py
"""
📚 DOCUMENTATION GENERATOR - Gerador de Documentação Rica
========================================================
Gera documentação detalhada usando EnhancedAnalyzer + AIEnhancer
"""

import os
import json
import ast
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

try:
    from core.enhanced_analyzerv2 import EnhancedAnalyzer
    from core.ai_enhancer import AIEnhancer
    ENHANCED_ANALYSIS_AVAILABLE = True
except ImportError:
    ENHANCED_ANALYSIS_AVAILABLE = False
    EnhancedAnalyzer = None
    AIEnhancer = None

class DocumentationGenerator:
    """Gerador de documentação rica e detalhada"""
    
    def __init__(self, config_path: str = None):
        if ENHANCED_ANALYSIS_AVAILABLE:
            try:
                self.analyzer = EnhancedAnalyzer(config_path)
                self.enhancer = AIEnhancer(config_path)
            except Exception as e:
                print(f"⚠️ Erro ao inicializar análise avançada: {e}")
                self.analyzer = None
                self.enhancer = None
        else:
            self.analyzer = None
            self.enhancer = None
    
    def generate_rich_documentation(self, file_path: str, output_dir: str = None) -> Dict[str, Any]:
        """Gera documentação rica usando análise avançada"""
        if output_dir is None:
            output_dir = "./auto_doc/outputs"
        
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        try:
            # 1. ANÁLISE AVANÇADA DO ARQUIVO
            analysis_result = {}
            if self.analyzer:
                try:
                    analysis_result = self.analyzer.analyze_file(file_path)
                except Exception as e:
                    print(f"⚠️ Erro na análise avançada: {e}")
                    analysis_result = self._quick_analysis(file_path)
            else:
                analysis_result = self._quick_analysis(file_path)
            
            # 2. GERAR DOCUMENTAÇÃO RICA
            doc_content = self._create_rich_documentation(analysis_result, file_path)
            
            # 3. ENRIQUECER COM IA (se disponível)
            if self.enhancer:
                try:
                    doc_content = self.enhancer.enrich(
                        title=f"Documentação: {Path(file_path).name}",
                        body=doc_content,
                        context=analysis_result.get("enhanced_analysis", {})
                    )
                except Exception as e:
                    print(f"⚠️ IA não disponível: {e}")
            
            # 4. SALVAR DOCUMENTO
            doc_filename = f"doc_rico_{Path(file_path).stem}.md"
            doc_path = Path(output_dir) / doc_filename
            
            with open(doc_path, 'w', encoding='utf-8') as f:
                f.write(doc_content)
            
            # 5. SALVAR ANÁLISE NA KNOWLEDGE BASE
            kb_path = Path("./auto_doc/knowledge_base")
            kb_path.mkdir(parents=True, exist_ok=True)
            
            kb_filename = f"{Path(file_path).stem}_analysis.json"
            kb_file = kb_path / kb_filename
            
            kb_data = {
                "file_path": file_path,
                "documentation_path": str(doc_path),
                "analysis": analysis_result,
                "timestamp": datetime.now().isoformat(),
                "generator": "DocumentationGenerator"
            }
            
            with open(kb_file, 'w', encoding='utf-8') as f:
                json.dump(kb_data, f, ensure_ascii=False, indent=2)
            
            return {
                "success": True,
                "documentation_file": str(doc_path),
                "analysis_file": str(kb_file),
                "analysis_rich": self.analyzer is not None
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "file_path": file_path
            }
    
    def _quick_analysis(self, file_path: str) -> Dict[str, Any]:
        """Análise rápida quando EnhancedAnalyzer não está disponível"""
        try:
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
            
            # Análise básica de Python
            if file_path.endswith('.py'):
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
                        "functions": functions[:10],  # Limitar a 10
                        "classes": classes[:5],       # Limitar a 5
                        "imports": imports[:20],      # Limitar a 20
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
                except SyntaxError:
                    pass
            
            return {
                "file_info": file_info,
                "language": "Unknown",
                "type": "generic",
                "preview": content[:500],
                "enhanced_analysis": {
                    "semantic_purpose": {
                        "primary": "generic",
                        "confidence": 0.5,
                        "all": ["generic"]
                    },
                    "key_features": ["text_content"],
                    "complexity_score": 1.0
                }
            }
            
        except Exception as e:
            return {
                "file_info": {
                    "name": Path(file_path).name,
                    "path": file_path,
                    "error": str(e)
                },
                "language": "Error",
                "type": "error"
            }
    
    def _format_size(self, size_bytes: int) -> str:
        """Formata tamanho em bytes para formato legível"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"
    
    def _create_rich_documentation(self, analysis: Dict[str, Any], file_path: str) -> str:
        """Cria documentação rica baseada na análise"""
        file_info = analysis.get("file_info", {})
        enhanced = analysis.get("enhanced_analysis", {})
        
        # Informações básicas
        content = f"""# 📚 Documentação Detalhada - {file_info.get('name', 'Arquivo')}

## 🎯 Propósito Semântico
**Tipo Principal**: {enhanced.get('semantic_purpose', {}).get('primary', 'Desconhecido')}
**Confiança**: {enhanced.get('semantic_purpose', {}).get('confidence', 0) * 100}%
**Todos os Propósitos**: {', '.join(enhanced.get('semantic_purpose', {}).get('all', []))}

## 📊 Informações do Arquivo
- **Caminho Completo**: {file_info.get('path', 'N/A')}
- **Tamanho**: {file_info.get('size_human', 'N/A')} ({file_info.get('size_bytes', 0)} bytes)
- **Linhas**: {file_info.get('line_count', 0)} total, {file_info.get('non_empty_lines', 0)} não vazias
- **Criado**: {file_info.get('created', 'N/A')}
- **Modificado**: {file_info.get('modified', 'N/A')}

## 🏗️ Arquitetura e Características
"""
        
        # Características principais
        features = enhanced.get('key_features', [])
        if features:
            content += "**Características Identificadas**:\n"
            for feature in features:
                content += f"- {feature}\n"
            content += "\n"
        
        # Análise específica da linguagem
        language = analysis.get('language', 'Desconhecida')
        content += f"## 🔍 Análise {language}\n\n"
        
        if language == "Python":
            content += self._add_python_analysis(analysis)
        else:
            content += f"**Tipo**: {analysis.get('type', 'Genérico')}\n"
            if 'preview' in analysis:
                content += f"**Preview**: {analysis.get('preview', '')[:500]}...\n"
        
        # Recomendações
        recommendations = enhanced.get('recommendations', [])
        if recommendations:
            content += "## 💡 Recomendações de Melhoria\n"
            for i, rec in enumerate(recommendations, 1):
                content += f"{i}. {rec}\n"
            content += "\n"
        
        # Complexidade
        complexity = enhanced.get('complexity_score', 0)
        content += f"## 📈 Complexidade\n"
        content += f"**Score**: {complexity}/5.0\n"
        if complexity <= 2:
            content += "*(Baixa complexidade - código simples)*\n"
        elif complexity <= 3:
            content += "*(Complexidade média - bem estruturado)*\n"
        else:
            content += "*(Alta complexidade - considerar refatoração)*\n"
        
        # Footer
        content += f"""
---
*Documentação gerada automaticamente por G.U.I.G.O em {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
*Usando análise semântica avançada e IA*
"""
        
        return content
    
    def _add_python_analysis(self, analysis: Dict[str, Any]) -> str:
        """Adiciona análise específica de Python"""
        content = ""
        
        # Imports
        imports = analysis.get('imports', [])
        if imports:
            content += "### 📦 Imports\n"
            imports_by_category = {}
            for imp in imports:
                category = self._categorize_import(imp.get('module', ''))
                if category not in imports_by_category:
                    imports_by_category[category] = []
                imports_by_category[category].append(imp)
            
            for category, category_imports in imports_by_category.items():
                content += f"**{category.upper().replace('_', ' ')}**:\n"
                for imp in category_imports[:5]:  # Limitar a 5 por categoria
                    if imp['type'] == 'import':
                        content += f"- `import {imp['module']}`"
                        if imp['alias']:
                            content += f" as {imp['alias']}"
                    else:
                        content += f"- `from {imp['module']} import {imp['name']}`"
                        if imp['alias']:
                            content += f" as {imp['alias']}"
                    content += "\n"
                content += "\n"
        
        # Classes
        classes = analysis.get('classes', [])
        if classes:
            content += "### 🏛️ Classes\n"
            for cls in classes[:10]:  # Limitar a 10 classes
                content += f"**{cls.get('name', 'Unknown')}**"
                content += f" - {cls.get('method_count', 0)} métodos"
                if cls.get('has_docstring'):
                    content += " 📝"
                content += "\n"
            content += "\n"
        
        # Funções
        functions = analysis.get('functions', [])
        if functions:
            content += "### ⚙️ Funções\n"
            for func in functions[:15]:  # Limitar a 15 funções
                content += f"**{func.get('name', 'Unknown')}**"
                if func.get('is_async'):
                    content += " ⚡"
                content += f" - {func.get('args_count', 0)} argumentos"
                if func.get('has_docstring'):
                    content += " 📝"
                content += "\n"
            content += "\n"
        
        return content
    
    def _categorize_import(self, module_name: str) -> str:
        """Categoriza imports por tipo"""
        if not module_name:
            return "other"
        
        web_modules = ['flask', 'django', 'fastapi', 'tornado', 'aiohttp']
        db_modules = ['sqlalchemy', 'psycopg2', 'mysql', 'sqlite3', 'pymongo']
        ai_modules = ['tensorflow', 'pytorch', 'sklearn', 'numpy', 'pandas']
        util_modules = ['os', 'sys', 'pathlib', 'datetime', 'json']
        
        if any(web in module_name.lower() for web in web_modules):
            return "web"
        elif any(db in module_name.lower() for db in db_modules):
            return "database"
        elif any(ai in module_name.lower() for ai in ai_modules):
            return "ai_ml"
        elif any(util in module_name.lower() for util in util_modules):
            return "utils"
        else:
            return "other"