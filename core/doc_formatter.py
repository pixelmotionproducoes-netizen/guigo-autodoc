# doc_formatter.py - COPIAR PARA core/doc_formatter.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🎨 DOC FORMATTER - Formatador Inteligente de Documentação
========================================================
Transforma análise técnica em documentação rica para diferentes perfis.
"""

import os
from datetime import datetime
from typing import Dict, Any, List
from textwrap import dedent


class DocumentationFormatter:
    def __init__(self, style: str = "comprehensive", language: str = "pt"):
        self.style = style
        self.language = language
        self.templates = self._load_templates()
    
    def _load_templates(self) -> Dict[str, Any]:
        """Carrega templates de formatação"""
        return {
            "comprehensive": self._template_comprehensive,
            "executive": self._template_executive,
            "technical": self._template_technical,
            "user_friendly": self._template_user_friendly,
            "quick": self._template_quick
        }
    
    def format(self, analysis: Dict[str, Any]) -> str:
        """Formata análise baseada no estilo escolhido"""
        if self.style in self.templates:
            return self.templates[self.style](analysis)
        return self._template_comprehensive(analysis)
    
    def _template_comprehensive(self, analysis: Dict[str, Any]) -> str:
        """Template abrangente com todas as seções"""
        
        file_info = analysis.get("file_info", {})
        enhanced = analysis.get("enhanced_analysis", {})
        
        # Seção 1: Cabeçalho Executivo
        header = f"""# 🏢 DOCUMENTAÇÃO COMPLETA: {file_info.get('name', 'Arquivo')}

## 🎯 RESUMO EXECUTIVO
*(Para gestores e stakeholders)*

### 💼 Propósito Principal
{self._format_purpose(enhanced.get('semantic_purpose', {}))}

### 📈 Valor de Negócio
{self._format_business_value(analysis)}

### ⚡ Principais Funcionalidades
{self._format_features_bullet(enhanced.get('key_features', []))}

---

## 🔧 VISÃO TÉCNICA DETALHADA
*(Para desenvolvedores e arquitetos)*

### 🏗️ Estrutura do Arquivo
{self._format_file_structure(analysis)}

### 🔗 Dependências e Integrações
{self._format_dependencies(analysis)}

### 🎨 Padrões e Arquitetura
{self._format_architecture(analysis)}

---

## 👤 GUIA PRÁTICO
*(Para usuários e implementadores)*

### 🚀 Como Usar
{self._format_usage_guide(analysis)}

### 📋 Exemplos de Uso
{self._format_usage_examples(analysis)}

### 🔍 Testes e Verificação
{self._format_testing_info(analysis)}

---

## ⚠️ CONSIDERAÇÕES IMPORTANTES

### 🚨 Pontos de Atenção
{self._format_warnings(enhanced.get('recommendations', []))}

### 🔧 Manutenção e Evolução
{self._format_maintenance_tips(analysis)}

### 📚 Recursos Relacionados
{self._format_related_resources(analysis)}

---

## 📊 METADADOS TÉCNICOS

### 📈 Estatísticas
{self._format_statistics(file_info)}

### 🔤 Detalhes do Arquivo
- **Localização**: `{file_info.get('path', 'N/A')}`
- **Tamanho**: {file_info.get('size_human', 'N/A')}
- **Linhas**: {file_info.get('line_count', 0)} ({file_info.get('non_empty_lines', 0)} não vazias)
- **Última modificação**: {datetime.fromisoformat(file_info.get('modified', datetime.now().isoformat())).strftime('%d/%m/%Y %H:%M')}

---

*Documentação gerada automaticamente por G.U.I.G.O - Sistema Inteligente de Documentação*
*Análise realizada em: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}*
"""
        
        return header
    
    def _format_purpose(self, purpose_info: Dict) -> str:
        """Formata propósito do arquivo"""
        primary = purpose_info.get('primary', 'módulo')
        
        purpose_map = {
            'main_application': '**Aplicação Principal** - Ponto de entrada do sistema',
            'configuration': '**Arquivo de Configuração** - Define parâmetros do sistema',
            'api_controller': '**Controlador API** - Gerencia endpoints REST',
            'data_model': '**Modelo de Dados** - Define estrutura de dados',
            'utility': '**Utilitário** - Funções auxiliares e helpers',
            'test': '**Arquivo de Teste** - Verifica funcionalidades',
            'module': '**Módulo** - Componente do sistema'
        }
        
        return purpose_map.get(primary, f'**{primary.title()}** - Componente do sistema')
    
    def _format_business_value(self, analysis: Dict) -> str:
        """Formata valor de negócio"""
        features = analysis.get('enhanced_analysis', {}).get('key_features', [])
        
        value_points = []
        
        if any('api' in f.lower() for f in features):
            value_points.append("✅ **Expõe APIs** para integração com outros sistemas")
        
        if any('database' in f.lower() or 'orm' in f.lower() for f in features):
            value_points.append("✅ **Gerencia dados** persistentes do sistema")
        
        if any('authentication' in f.lower() or 'jwt' in f.lower() for f in features):
            value_points.append("✅ **Fornece segurança** com autenticação")
        
        if any('web_framework' in f.lower() for f in features):
            value_points.append("✅ **Oferece interface web** para usuários")
        
        if any('ai_ml' in f.lower() for f in features):
            value_points.append("✅ **Incorpora inteligência artificial**")
        
        if not value_points:
            value_points.append("✅ **Componente funcional** do sistema")
            value_points.append("✅ **Base para extensões** futuras")
        
        return '\n'.join(value_points)
    
    def _format_features_bullet(self, features: List[str]) -> str:
        """Formata features como bullet points"""
        if not features:
            return "*Funcionalidades básicas do módulo*"
        
        feature_groups = {}
        for feature in features:
            if '/' in feature:
                category, name = feature.split('/', 1)
                if category not in feature_groups:
                    feature_groups[category] = []
                feature_groups[category].append(name)
        
        formatted = []
        for category, names in feature_groups.items():
            formatted.append(f"**{category.upper()}**")
            for name in names[:5]:  # Limitar a 5 por categoria
                formatted.append(f"  • {name}")
        
        return '\n'.join(formatted)
    
    def _format_file_structure(self, analysis: Dict) -> str:
        """Formata estrutura do arquivo"""
        structure = []
        
        if 'functions' in analysis:
            funcs = analysis['functions']
            if isinstance(funcs, list) and len(funcs) > 0:
                structure.append(f"**Funções**: {len(funcs)} definidas")
                
                # Agrupar por tipo
                if any(f.get('is_async') for f in funcs if isinstance(f, dict)):
                    async_count = sum(1 for f in funcs if isinstance(f, dict) and f.get('is_async'))
                    structure.append(f"  - {async_count} funções assíncronas")
                
                # Mostrar principais funções
                main_funcs = [f for f in funcs[:5] if isinstance(f, dict) and 'name' in f]
                if main_funcs:
                    structure.append(f"  - Principais: {', '.join(f['name'] for f in main_funcs)}")
        
        if 'classes' in analysis:
            classes = analysis['classes']
            if isinstance(classes, list) and len(classes) > 0:
                structure.append(f"**Classes**: {len(classes)} definidas")
                
                # Mostrar principais classes
                main_classes = [c for c in classes[:3] if isinstance(c, dict) and 'name' in c]
                if main_classes:
                    structure.append(f"  - Principais: {', '.join(c['name'] for c in main_classes)}")
        
        if not structure:
            structure.append("*Estrutura básica de código*")
        
        return '\n'.join(structure)
    
    def _format_dependencies(self, analysis: Dict) -> str:
        """Formata dependências"""
        deps = []
        
        if 'imports' in analysis:
            imports = analysis['imports']
            if isinstance(imports, list) and len(imports) > 0:
                # Agrupar por categoria
                categories = {}
                for imp in imports:
                    if isinstance(imp, dict) and 'category' in imp:
                        cat = imp['category']
                        if cat not in categories:
                            categories[cat] = []
                        mod_name = imp.get('module') or imp.get('name', '')
                        if mod_name:
                            categories[cat].append(mod_name)
                
                for category, modules in categories.items():
                    unique_mods = list(set(modules))[:5]  # Limitar a 5 por categoria
                    deps.append(f"**{category}**: {', '.join(unique_mods)}")
        
        if not deps:
            deps.append("*Dependências básicas da linguagem*")
        
        return '\n'.join(deps)
    
    def _format_usage_guide(self, analysis: Dict) -> str:
        """Formata guia de uso"""
        guide = []
        
        purpose = analysis.get('enhanced_analysis', {}).get('semantic_purpose', {})
        primary = purpose.get('primary', '')
        
        if primary == 'main_application':
            guide.append("### 🚀 Execução")
            guide.append("```bash")
            guide.append(f"python {analysis.get('file_info', {}).get('name', 'app.py')}")
            guide.append("```")
            guide.append("")
            guide.append("### 🌐 Acesso")
            guide.append("- Servidor local: http://localhost:5000")
            guide.append("- API: http://localhost:5000/api")
        
        elif primary == 'module':
            guide.append("### 📦 Importação")
            guide.append("```python")
            module_name = analysis.get('file_info', {}).get('name', '').replace('.py', '')
            guide.append(f"import {module_name}")
            guide.append(f"from {module_name} import *")
            guide.append("```")
        
        elif primary == 'api_controller':
            guide.append("### 🔌 Uso da API")
            guide.append("```bash")
            guide.append("# Exemplo de requisição")
            guide.append("curl -X GET http://localhost:5000/api/endpoint")
            guide.append("```")
        
        if not guide:
            guide.append("### 📋 Modo de Uso")
            guide.append("1. Importe o módulo no seu código")
            guide.append("2. Use as funções disponíveis conforme documentação")
            guide.append("3. Consulte exemplos na seção abaixo")
        
        return '\n'.join(guide)
    
    def _format_warnings(self, recommendations: List[str]) -> str:
        """Formata avisos e recomendações"""
        if not recommendations:
            return "*Nenhum ponto crítico identificado*"
        
        warnings = []
        for i, rec in enumerate(recommendations[:5], 1):  # Limitar a 5
            if 'sen' in rec.lower() or 'secret' in rec.lower() or 'key' in rec.lower():
                warnings.append(f"🚨 **CRÍTICO**: {rec}")
            elif 'dividir' in rec.lower() or 'grande' in rec.lower():
                warnings.append(f"⚠️ **ALERTA**: {rec}")
            else:
                warnings.append(f"💡 **SUGESTÃO**: {rec}")
        
        return '\n'.join(warnings)
    
    def _format_statistics(self, file_info: Dict) -> str:
        """Formata estatísticas"""
        stats = []
        
        stats.append(f"- **Tamanho do arquivo**: {file_info.get('size_human', 'N/A')}")
        stats.append(f"- **Total de linhas**: {file_info.get('line_count', 0)}")
        
        non_empty = file_info.get('non_empty_lines', 0)
        total = file_info.get('line_count', 1)
        if total > 0:
            stats.append(f"- **Linhas de código**: {non_empty} ({non_empty/total*100:.1f}% do total)")
            stats.append(f"- **Média por linha**: {file_info.get('avg_line_length', 0):.1f} caracteres")
        
        return '\n'.join(stats)
    
    # Métodos auxiliares para outros templates
    def _template_executive(self, analysis: Dict[str, Any]) -> str:
        """Template executivo (apenas informações de negócio)"""
        file_info = analysis.get("file_info", {})
        enhanced = analysis.get("enhanced_analysis", {})
        
        return f"""# 📋 RESUMO EXECUTIVO: {file_info.get('name', 'Arquivo')}

## 🎯 O QUE ESTE ARQUIVO FAZ?
{self._format_purpose(enhanced.get('semantic_purpose', {}))}

## 🔑 VALOR PARA O NEGÓCIO
{self._format_business_value(analysis)}

## ⚡ FUNCIONALIDADES PRINCIPAIS
{self._format_features_bullet(enhanced.get('key_features', []))}

## 🚀 COMO UTILIZAR
1. Localize o arquivo em: `{file_info.get('path', 'N/A')}`
2. Siga as instruções de configuração
3. Integre com o sistema principal

## ⚠️ PONTOS DE ATENÇÃO
{self._format_warnings(enhanced.get('recommendations', []))}

---

*Documentação executiva gerada em: {datetime.now().strftime('%d/%m/%Y %H:%M')}*
"""
    
    def _template_technical(self, analysis: Dict[str, Any]) -> str:
        """Template técnico detalhado"""
        return self._template_comprehensive(analysis)
    
    def _template_user_friendly(self, analysis: Dict[str, Any]) -> str:
        """Template amigável para usuários"""
        return f"""# 📖 GUIA DO USUÁRIO: {analysis.get('file_info', {}).get('name', 'Arquivo')}

## 👋 O QUE ISSO FAZ?
Este arquivo é parte do sistema e ajuda a:
{self._format_business_value_simple(analysis)}

## 🚀 COMO COMEÇAR?
{self._format_simple_usage(analysis)}

## 💡 DICAS PRÁTICAS
{self._format_simple_tips(analysis)}

## ❓ PRECISA DE AJUDA?
- Consulte a documentação técnica
- Verifique exemplos de uso
- Contate a equipe de desenvolvimento

---

*Guia simplificado - Para dúvidas técnicas, consulte documentação completa*
"""
    
    def _template_quick(self, analysis: Dict[str, Any]) -> str:
        """Template rápido (1 página)"""
        return f"""# 🏃 RESUMO RÁPIDO: {analysis.get('file_info', {}).get('name', 'Arquivo')}

**Propósito**: {analysis.get('enhanced_analysis', {}).get('semantic_purpose', {}).get('primary', 'N/A')}
**Tamanho**: {analysis.get('file_info', {}).get('size_human', 'N/A')}
**Linhas**: {analysis.get('file_info', {}).get('line_count', 0)}
**Funções**: {len(analysis.get('functions', []))}
**Classes**: {len(analysis.get('classes', []))}

**Principais Características**:
{chr(10).join(f'- {f}' for f in analysis.get('enhanced_analysis', {}).get('key_features', [])[:3])}

**Recomendações**:
{chr(10).join(f'- {r}' for r in analysis.get('enhanced_analysis', {}).get('recommendations', [])[:2])}

---

*Última atualização: {datetime.now().strftime('%d/%m/%Y %H:%M')}*
"""
    
    # Métodos auxiliares (stubs)
    def _format_architecture(self, analysis: Dict) -> str:
        return "*Padrões de arquitetura serão detectados automaticamente*"
    
    def _format_usage_examples(self, analysis: Dict) -> str:
        return "```python\n# Exemplos de uso serão gerados aqui\n```"
    
    def _format_testing_info(self, analysis: Dict) -> str:
        return "*Informações de teste serão incluídas aqui*"
    
    def _format_maintenance_tips(self, analysis: Dict) -> str:
        return "*Dicas de manutenção serão sugeridas aqui*"
    
    def _format_related_resources(self, analysis: Dict) -> str:
        return "*Recursos relacionados serão listados aqui*"
    
    def _format_business_value_simple(self, analysis: Dict) -> str:
        return "- Realizar tarefas específicas do sistema\n- Integrar com outros componentes\n- Fornecer funcionalidades essenciais"
    
    def _format_simple_usage(self, analysis: Dict) -> str:
        return "1. Siga as instruções de instalação\n2. Configure conforme necessário\n3. Execute conforme documentado"
    
    def _format_simple_tips(self, analysis: Dict) -> str:
        return "- Leia a documentação completa\n- Teste em ambiente controlado\n- Consulte a equipe técnica para dúvidas"