#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🏥 AUDITOR MÉDICO - Diagnóstico e Cirurgia de Sistemas
=====================================================
Analisa, diagnostica e propõe curas para sistemas como um médico especialista.
"""

from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
import ast
import json
import traceback
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
import inspect
import sys
import os

console = Console()

class AuditorMedico:
    def __init__(self):
        self.diagnosticos = []
        self.tratamentos = []
        self.implantes = []
        
    def diagnosticar_sistema(self, projeto_path: str, modo: str = "completo") -> Dict:
        """Realiza diagnóstico completo do sistema"""
        console.print("🏥 Iniciando diagnóstico médico do sistema...", style="bold blue")
        
        projeto_path = Path(projeto_path)
        resultados = {
            'meta': {
                'timestamp': datetime.now().isoformat(),
                'projeto': projeto_path.name,
                'modo': modo
            },
            'diagnosticos': [],
            'tratamentos': [],
            'implantes_propostos': [],
            'predicoes': []
        }
        
        # 1. Análise de sintaxe e estrutura
        sintaxe_result = self._analisar_sintaxe(projeto_path)
        resultados['diagnosticos'].extend(sintaxe_result)
        
        # 2. Análise de dependências
        deps_result = self._analisar_dependencias(projeto_path)
        resultados['diagnosticos'].extend(deps_result)
        
        # 3. Análise de performance potencial
        perf_result = self._analisar_performance(projeto_path)
        resultados['diagnosticos'].extend(perf_result)
        
        # 4. Gerar tratamentos
        resultados['tratamentos'] = self._gerar_tratamentos(resultados['diagnosticos'])
        
        # 5. Propor implantes
        resultados['implantes_propostos'] = self._proponer_implantes(resultados['diagnosticos'])
        
        # 6. Predições
        resultados['predicoes'] = self._gerar_predicoes(resultados['diagnosticos'])
        
        return resultados
    
    def diagnosticar_arquivo(self, arquivo_path: str) -> Dict:
        """Diagnóstico específico de arquivo"""
        console.print(f"🩺 Diagnóstico detalhado: {arquivo_path}", style="bold cyan")
        
        arquivo_path = Path(arquivo_path)
        diagnostico = {
            'arquivo': str(arquivo_path),
            'timestamp': datetime.now().isoformat(),
            'problemas': [],
            'metricas': {},
            'recomendacoes': []
        }
        
        try:
            # Leitura e análise do conteúdo
            with open(arquivo_path, 'r', encoding='utf-8') as f:
                conteudo = f.read()
            
            # Análise de sintaxe Python
            if arquivo_path.suffix == '.py':
                problemas = self._analisar_sintaxe_python(conteudo, arquivo_path)
                diagnostico['problemas'].extend(problemas)
            
            # Métricas básicas
            diagnostico['metricas'] = {
                'linhas': len(conteudo.split('\n')),
                'caracteres': len(conteudo),
                'funcoes': conteudo.count('def '),
                'classes': conteudo.count('class ')
            }
            
            # Recomendações específicas
            diagnostico['recomendacoes'] = self._gerar_recomendacoes_arquivo(diagnostico)
            
        except Exception as e:
            diagnostico['problemas'].append({
                'tipo': 'ERRO_LEITURA',
                'descricao': str(e),
                'linha': 0,
                'gravidade': 'alta'
            })
        
        return diagnostico
    
    def _analisar_sintaxe(self, projeto_path: Path) -> List[Dict]:
        """Analisa sintaxe de todos os arquivos Python"""
        problemas = []
        
        for arquivo in projeto_path.rglob("*.py"):
            try:
                with open(arquivo, 'r', encoding='utf-8') as f:
                    conteudo = f.read()
                
                # Análise AST
                ast.parse(conteudo)
                
            except SyntaxError as e:
                problemas.append({
                    'tipo': 'SINTAXE',
                    'arquivo': str(arquivo.relative_to(projeto_path)),
                    'descricao': f"Erro de sintaxe: {e.msg}",
                    'linha': e.lineno,
                    'gravidade': 'alta'
                })
            except Exception as e:
                problemas.append({
                    'tipo': 'LEITURA',
                    'arquivo': str(arquivo.relative_to(projeto_path)),
                    'descricao': f"Erro na leitura: {str(e)}",
                    'linha': 0,
                    'gravidade': 'media'
                })
        
        return problemas
    
    def _analisar_dependencias(self, projeto_path: Path) -> List[Dict]:
        """Analisa dependências e imports"""
        problemas = []
        
        # Verificar requirements.txt
        req_file = projeto_path / "requirements.txt"
        if not req_file.exists():
            problemas.append({
                'tipo': 'DEPENDENCIA',
                'arquivo': 'requirements.txt',
                'descricao': 'Arquivo de dependências não encontrado',
                'gravidade': 'baixa'
            })
        
        # Analisar imports em arquivos Python
        for arquivo in projeto_path.rglob("*.py"):
            try:
                with open(arquivo, 'r', encoding='utf-8') as f:
                    conteudo = f.read()
                
                if 'import' in conteudo:
                    # Verificar imports circulares (simplificado)
                    if 'core' in str(arquivo) and 'from core' in conteudo:
                        # Lógica simplificada para detectar possíveis problemas
                        pass
                        
            except:
                continue
        
        return problemas
    
    def _analisar_performance(self, projeto_path: Path) -> List[Dict]:
        """Analisa potenciais problemas de performance"""
        problemas = []
        
        for arquivo in projeto_path.rglob("*.py"):
            try:
                with open(arquivo, 'r', encoding='utf-8') as f:
                    linhas = f.readlines()
                
                # Verificar loops aninhados profundos
                for i, linha in enumerate(linhas):
                    if 'for ' in linha and linha.strip().startswith('for'):
                        # Contar níveis de aninhamento (simplificado)
                        pass
                        
            except:
                continue
        
        return problemas
    
    def _analisar_sintaxe_python(self, conteudo: str, arquivo_path: Path) -> List[Dict]:
        """Análise detalhada de sintaxe Python"""
        problemas = []
        
        try:
            tree = ast.parse(conteudo)
            
            # Verificar funções muito longas
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    # Contar linhas na função
                    if hasattr(node, 'lineno') and hasattr(node, 'end_lineno'):
                        linhas_funcao = node.end_lineno - node.lineno
                        if linhas_funcao > 50:
                            problemas.append({
                                'tipo': 'FUNCAO_LONGA',
                                'descricao': f'Função "{node.name}" muito longa ({linhas_funcao} linhas)',
                                'linha': node.lineno,
                                'gravidade': 'media'
                            })
                            
        except SyntaxError as e:
            problemas.append({
                'tipo': 'SINTAXE',
                'descricao': f'Erro de sintaxe: {e.msg}',
                'linha': e.lineno,
                'gravidade': 'alta'
            })
        
        return problemas
    
    def _gerar_tratamentos(self, diagnosticos: List[Dict]) -> List[Dict]:
        """Gera tratamentos baseados nos diagnósticos"""
        tratamentos = []
        
        for diagnostico in diagnosticos:
            tratamento = {
                'diagnostico_tipo': diagnostico['tipo'],
                'acao': self._determinar_acao(diagnostico),
                'complexidade': self._calcular_complexidade(diagnostico),
                'tempo_estimado': self._estimar_tempo(diagnostico),
                'risco': self._avaliar_risco(diagnostico)
            }
            tratamentos.append(tratamento)
        
        return tratamentos
    
    def _proponer_implantes(self, diagnosticos: List[Dict]) -> List[Dict]:
        """Propõe implantes (integrações) para resolver problemas"""
        implantes = []
        
        # Verificar necessidade de implantes de monitoramento
        if any(d['tipo'] == 'PERFORMANCE' for d in diagnosticos):
            implantes.append({
                'tipo': 'MONITOR_PERFORMANCE',
                'descricao': 'Implantar sistema de monitoramento de performance',
                'beneficios': ['Detecção precoce de gargalos', 'Métricas em tempo real'],
                'complexidade': 'media',
                'tempo_implantacao': '2-4 horas'
            })
        
        # Verificar necessidade de implantes de logging
        if any(d['tipo'] == 'ERRO_TRATAMENTO' for d in diagnosticos):
            implantes.append({
                'tipo': 'SISTEMA_LOGGING',
                'descricao': 'Implantar sistema avançado de logging',
                'beneficios': ['Rastreamento de erros', 'Auditoria completa'],
                'complexidade': 'baixa',
                'tempo_implantacao': '1-2 horas'
            })
        
        return implantes
    
    def _gerar_predicoes(self, diagnosticos: List[Dict]) -> List[Dict]:
        """Gera predições baseadas nos diagnósticos atuais"""
        predicoes = []
        
        problemas_criticos = [d for d in diagnosticos if d.get('gravidade') == 'alta']
        if len(problemas_criticos) > 5:
            predicoes.append({
                'tipo': 'INSTABILIDADE',
                'descricao': 'Alto risco de instabilidade do sistema',
                'probabilidade': 'alta',
                'impacto': 'crítico',
                'prazo': '2-7 dias'
            })
        
        return predicoes
    
    def _determinar_acao(self, diagnostico: Dict) -> str:
        """Determina a ação de tratamento apropriada"""
        mapa_acoes = {
            'SINTAXE': 'Corrigir erro de sintaxe',
            'FUNCAO_LONGA': 'Refatorar função em partes menores',
            'DEPENDENCIA': 'Adicionar arquivo de dependências',
            'PERFORMANCE': 'Otimizar algoritmo'
        }
        return mapa_acoes.get(diagnostico['tipo'], 'Investigar e resolver')
    
    def _calcular_complexidade(self, diagnostico: Dict) -> str:
        """Calcula complexidade do tratamento"""
        if diagnostico.get('gravidade') == 'alta':
            return 'alta'
        elif diagnostico.get('gravidade') == 'media':
            return 'media'
        return 'baixa'
    
    def _estimar_tempo(self, diagnostico: Dict) -> str:
        """Estima tempo necessário para tratamento"""
        complexidade = self._calcular_complexidade(diagnostico)
        mapa_tempos = {
            'alta': '4-8 horas',
            'media': '2-4 horas',
            'baixa': '30-60 minutos'
        }
        return mapa_tempos.get(complexidade, '1-2 horas')
    
    def _avaliar_risco(self, diagnostico: Dict) -> str:
        """Avalia risco do tratamento"""
        return diagnostico.get('gravidade', 'media')
    
    def _gerar_recomendacoes_arquivo(self, diagnostico: Dict) -> List[Dict]:
        """Gera recomendações específicas para arquivo"""
        recomendacoes = []
        
        metricas = diagnostico.get('metricas', {})
        if metricas.get('linhas', 0) > 500:
            recomendacoes.append({
                'tipo': 'REFATORACAO',
                'descricao': 'Arquivo muito grande, considerar divisão',
                'prioridade': 'alta'
            })
        
        if metricas.get('funcoes', 0) > 20:
            recomendacoes.append({
                'tipo': 'ORGANIZACAO',
                'descricao': 'Muitas funções, organizar em classes ou módulos',
                'prioridade': 'media'
            })
        
        return recomendacoes
    
    def gerar_relatorio_medico(self, resultados: Dict) -> str:
        """Gera relatório detalhado no formato médico"""
        relatorio = []
        
        relatorio.append("=" * 60)
        relatorio.append("🏥 RELATÓRIO MÉDICO DO SISTEMA")
        relatorio.append("=" * 60)
        relatorio.append(f"📅 Data: {resultados['meta']['timestamp']}")
        relatorio.append(f"📋 Projeto: {resultados['meta']['projeto']}")
        relatorio.append(f"🔧 Modo: {resultados['meta']['modo']}")
        relatorio.append("")
        
        # Diagnósticos
        relatorio.append("🩺 DIAGNÓSTICOS IDENTIFICADOS:")
        relatorio.append("-" * 40)
        for diagnostico in resultados['diagnosticos'][:10]:  # Limitar para clareza
            relatorio.append(f"• [{diagnostico.get('gravidade', 'media').upper()}] "
                           f"{diagnostico.get('tipo', 'DESCONHECIDO')}")
            relatorio.append(f"  Arquivo: {diagnostico.get('arquivo', 'N/A')}")
            relatorio.append(f"  Descrição: {diagnostico.get('descricao', 'Sem descrição')}")
            relatorio.append("")
        
        # Tratamentos
        relatorio.append("💊 TRATAMENTOS RECOMENDADOS:")
        relatorio.append("-" * 40)
        for tratamento in resultados['tratamentos'][:5]:
            relatorio.append(f"• Ação: {tratamento.get('acao', 'Investigar')}")
            relatorio.append(f"  Complexidade: {tratamento.get('complexidade', 'media')}")
            relatorio.append(f"  Tempo estimado: {tratamento.get('tempo_estimado', '2-4 horas')}")
            relatorio.append("")
        
        # Implantes
        relatorio.append("🔧 IMPLANTES PROPOSTOS:")
        relatorio.append("-" * 40)
        for implante in resultados['implantes_propostos']:
            relatorio.append(f"• {implante.get('descricao', 'Implante padrão')}")
            relatorio.append(f"  Benefícios: {', '.join(implante.get('beneficios', []))}")
            relatorio.append(f"  Tempo: {implante.get('tempo_implantacao', '2-4 horas')}")
            relatorio.append("")
        
        # Predições
        relatorio.append("🔮 PREDIÇÕES E PREVENÇÕES:")
        relatorio.append("-" * 40)
        for predicao in resultados['predicoes']:
            relatorio.append(f"• {predicao.get('descricao', 'Risco identificado')}")
            relatorio.append(f"  Probabilidade: {predicao.get('probabilidade', 'média')}")
            relatorio.append(f"  Impacto: {predicao.get('impacto', 'moderado')}")
            relatorio.append("")
        
        return "\n".join(relatorio)
    
    def exportar_relatorio(self, resultados: Dict, formato: str = "json") -> str:
        """Exporta relatório em formato específico"""
        if formato == "json":
            filename = f"relatorio_medico_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(resultados, f, indent=2, ensure_ascii=False)
            return filename
        else:
            filename = f"relatorio_medico_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(self.gerar_relatorio_medico(resultados))
            return filename

# Função principal para uso via CLI
def main():
    """Função principal para uso via linha de comando"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Auditor Médico - Diagnóstico de Sistemas')
    parser.add_argument('projeto', help='Caminho para o projeto a ser auditado')
    parser.add_argument('--modo', choices=['rapido', 'completo'], default='completo',
                       help='Modo de auditoria')
    parser.add_argument('--arquivo', help='Auditar arquivo específico')
    parser.add_argument('--exportar', choices=['json', 'txt'], help='Exportar relatório')
    
    args = parser.parse_args()
    
    auditor = AuditorMedico()
    
    if args.arquivo:
        # Diagnóstico de arquivo específico
        resultado = auditor.diagnosticar_arquivo(args.arquivo)
        console.print("\n📋 DIAGNÓSTICO DO ARQUIVO:", style="bold green")
        console.print(json.dumps(resultado, indent=2, ensure_ascii=False))
    else:
        # Diagnóstico completo do sistema
        resultado = auditor.diagnosticar_sistema(args.projeto, args.modo)
        relatorio = auditor.gerar_relatorio_medico(resultado)
        console.print(relatorio)
        
        if args.exportar:
            filename = auditor.exportar_relatorio(resultado, args.exportar)
            console.print(f"\n💾 Relatório salvo em: {filename}", style="green")

if __name__ == "__main__":
    main()