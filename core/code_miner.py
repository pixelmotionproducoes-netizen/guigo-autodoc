#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
⛏️ Code Miner - Mineração de Insights do Código
===============================================

Extrai padrões, métricas e insights da base de código.
"""

import os
import json
from pathlib import Path
from typing import List, Dict, Any
from collections import defaultdict

class CodeMiner:
    """Minerador de insights da base de código"""
    
    def __init__(self, config_path: str = None):
        self.config_path = config_path
        # Carregar configurações se necessário
        self.config = {}
        if config_path and os.path.exists(config_path):
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
            except:
                pass
    
    def mine_codebase(self, watch_paths: List[str]) -> Dict[str, Any]:
        """Minera a base de código para extrair insights"""
        insights = {
            "summary": {},
            "components": [],
            "patterns": [],
            "recommendations": []
        }
        
        # Coletar estatísticas gerais
        stats = self._collect_statistics(watch_paths)
        insights["summary"] = stats
        
        # Identificar padrões
        patterns = self._identify_patterns(watch_paths)
        insights["patterns"] = patterns
        
        # Gerar recomendações
        recommendations = self._generate_recommendations(stats, patterns)
        insights["recommendations"] = recommendations
        
        return insights
    
    def _collect_statistics(self, watch_paths: List[str]) -> Dict[str, Any]:
        """Coleta estatísticas da base de código"""
        total_files = 0
        total_lines = 0
        languages = defaultdict(int)
        
        for path in watch_paths:
            if not os.path.exists(path):
                continue
            for root, _, files in os.walk(path):
                for file in files:
                    file_path = os.path.join(root, file)
                    # Verificar se é um arquivo que deve ser processado
                    if self._should_process_file(file_path):
                        total_files += 1
                        
                        # Contar linhas
                        try:
                            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                                lines = sum(1 for _ in f)
                                total_lines += lines
                        except:
                            pass
                        
                        # Identificar linguagem
                        ext = Path(file_path).suffix.lower()
                        if ext == '.py':
                            languages['Python'] += 1
                        elif ext == '.json':
                            languages['JSON'] += 1
                        elif ext == '.md':
                            languages['Markdown'] += 1
                        elif ext in ['.txt', '.text']:
                            languages['Text'] += 1
                        elif ext in ['.yml', '.yaml']:
                            languages['YAML'] += 1
                        else:
                            languages['Outros'] += 1
        
        stats = {
            "total_files": total_files,
            "total_lines": total_lines,
            "languages": dict(languages)
        }
        
        if total_files > 0:
            stats["average_lines_per_file"] = round(total_lines / total_files, 2)
        
        return stats
    
    def _should_process_file(self, file_path: str) -> bool:
        """Verifica se o arquivo deve ser processado"""
        # Verificar padrões de exclusão
        exclude_patterns = self.config.get("exclude_patterns", [])
        
        for pattern in exclude_patterns:
            if pattern in file_path:
                return False
        
        return True
    
    def _identify_patterns(self, watch_paths: List[str]) -> List[str]:
        """Identifica padrões na base de código"""
        patterns = []
        
        # Verificar presença de arquivos de configuração
        has_config = False
        has_requirements = False
        has_readme = False
        has_tests = False
        
        for path in watch_paths:
            if not os.path.exists(path):
                continue
            for root, _, files in os.walk(path):
                for file in files:
                    file_lower = file.lower()
                    if file_lower in ['config.json', 'settings.py', 'config.py']:
                        has_config = True
                    elif file_lower in ['requirements.txt', 'pyproject.toml', 'setup.py']:
                        has_requirements = True
                    elif file_lower in ['readme.md', 'readme.txt', 'readme']:
                        has_readme = True
                    elif 'test' in file_lower or 'tests' in root.lower():
                        has_tests = True
        
        if has_config:
            patterns.append("Possui arquivos de configuração")
        if has_requirements:
            patterns.append("Possui dependências definidas")
        if has_readme:
            patterns.append("Possui documentação inicial")
        if has_tests:
            patterns.append("Possui testes")
            
        # Verificar estrutura de pastas
        if len(watch_paths) > 1:
            patterns.append("Projeto com múltiplas pastas monitoradas")
            
        return patterns
    
    def _generate_recommendations(self, stats: Dict[str, Any], patterns: List[str]) -> List[str]:
        """Gera recomendações baseadas nas estatísticas e padrões"""
        recommendations = []
        
        if stats.get("total_files", 0) == 0:
            recommendations.append("Nenhum arquivo encontrado para análise")
            return recommendations
            
        avg_lines = stats.get("average_lines_per_file", 0)
        if avg_lines > 500:
            recommendations.append("Arquivos muito grandes (>500 linhas) podem ser divididos para melhor manutenção")
        elif avg_lines < 50:
            recommendations.append("Arquivos muito pequenos podem ser consolidados")
            
        if "Possui arquivos de configuração" not in patterns:
            recommendations.append("Adicionar arquivos de configuração para melhor organização")
            
        if "Possui documentação inicial" not in patterns:
            recommendations.append("Adicionar um arquivo README.md para documentar o projeto")
            
        if "Possui testes" not in patterns:
            recommendations.append("Adicionar testes para garantir a qualidade do código")
            
        return recommendations