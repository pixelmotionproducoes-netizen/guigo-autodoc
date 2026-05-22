#!/usr/bin/env python3
# filepath: c:\Projetos\guigo_autodoc\core\documentation_generator.py
"""
📚 DOCUMENTATION GENERATOR - Gerador de Documentação Rica
========================================================
Gera documentação detalhada usando EnhancedAnalyzer + AIEnhancer
"""

import os
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

try:
    from core.enhanced_analyzer import EnhancedAnalyzer
    from core.ai_enhancer import AIEnhancer
    ENHANCED_ANALYSIS_AVAILABLE = True
except ImportError:
    ENHANCED_ANALYSIS_AVAILABLE = False
    EnhancedAnalyzer = None
    AIEnhancer = None

class DocumentationGenerator:
    """Gerador de documentação rica e detalhada"""
    
    def __init__(self, config_path: str = None):
        self.analyzer = EnhancedAnalyzer(config_path) if ENHANCED_ANALYSIS_AVAILABLE else None
        self.enhancer = AIEnhancer(config_path) if ENHANCED_ANALYSIS_AVAILABLE else None
    
    def generate_rich_documentation(self, file_path: str, output_dir: str = None) -> Dict[str, Any]:
        """Gera documentação rica usando análise avançada"""
        if output_dir is None:
            output_dir = "./auto_doc/outputs"
        
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        try:
            # 1. ANÁLISE AVANÇADA DO ARQUIVO
            if self.analyzer:
                analysis_result = self.analyzer.analyze_file(file_path)
                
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
            else:
                # Fallback se EnhancedAnalyzer não estiver disponível
                doc_content = self._create_basic_documentation(file_path)
            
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
                "analysis": analysis_result if self.analyzer else {},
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
        
        # Pontos de integração
        integrations = enhanced.get('integration_points', [])
        if integrations:
            content += "**Pontos de Integração**:\n"
            for point in integrations:
                content += f"- {point}\n"
            content += "\n"
        
        # Análise específica da linguagem
        language = analysis.get('language', 'Desconhecida')
        content += f"## 🔍 Análise {language}\n\n"
        
        if language == "Python":
            content += self._add_python_analysis(analysis)
        elif language == "JavaScript":
            content += self._add_javascript_analysis(analysis)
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
                category = imp.get('category', 'other')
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
                if cls.get('base_count', 0) > 0:
                    content += f" (herda de {cls.get('base_count')} classes)"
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
                if func.get('has_decorators'):
                    content += f" - {func.get('decorator_count', 0)} decorators"
                if func.get('has_docstring'):
                    content += " 📝"
                content += "\n"
            content += "\n"
        
        # APIs e Rotas (se aplicável)
        endpoints = analysis.get('api_endpoints', [])
        if endpoints:
            content += "### 🌐 Endpoints API\n"
            for endpoint in endpoints:
                content += f"- **{endpoint.get('method', 'GET')}** {endpoint.get('path', '/')} ({endpoint.get('framework', 'Unknown')})\n"
            content += "\n"
        
        return content
    
    def _add_javascript_analysis(self, analysis: Dict[str, Any]) -> str:
        """Adiciona análise específica de JavaScript"""
        content = ""
        
        functions = analysis.get('functions', [])
        if functions:
            content += f"### ⚙️ Funções ({len(functions)} encontradas)\n"
            for func in functions[:10]:
                content += f"- {func}\n"
            content += "\n"
        
        classes = analysis.get('classes', [])
        if classes:
            content += f"### 🏛️ Classes ({len(classes)} encontradas)\n"
            for cls in classes[:5]:
                content += f"- {cls}\n"
            content += "\n"
        
        return content
    
    def _create_basic_documentation(self, file_path: str) -> str:
        """Fallback para documentação básica"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                file_content = f.read()
            
            return f"""# Documentação Básica - {Path(file_path).name}

## 📋 Informações
- **Arquivo**: {file_path}
- **Tamanho**: {len(file_content)} caracteres
- **Data**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 📝 Conteúdo
```
{file_content[:2000]}{'...' if len(file_content) > 2000 else ''}
```

---
*Documentação básica gerada por G.U.I.G.O*
"""
        except Exception:
            return f"# Erro ao processar arquivo: {file_path}"