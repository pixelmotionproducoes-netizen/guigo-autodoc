"""
🎯 AUDITOR UNIVERSAL - Analisador de Código Inteligente
======================================================
Analisa projetos em tempo real e gera recomendações acionáveis.
Integra-se perfeitamente com o sistema de monitoramento.
"""

from datetime import datetime
from pathlib import Path
import json
import ast
import re
import time
from typing import Dict, List, Optional, Any
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
import warnings
warnings.filterwarnings('ignore')

console = Console()

class AuditorUniversal:
    def __init__(self, config_path: Optional[str] = None):
        """Inicializa auditor minimalista"""
        self.console = console
        self.metricas = {}
        self.riscos = []
        self.recomendacoes = []
        self.audit_history = []
        self.project_stats = {}
        
        # Tenta carregar IA existente do G.U.I.G.O
        self.ai_enhancer = None
        try:
            from .ai_enhancer import AIEnhancer
            self.ai_enhancer = AIEnhancer()
            console.print("✅ IA do G.U.I.G.O detectada e integrada", style="green")
        except ImportError:
            console.print("⚠️  IA do G.U.I.G.O não disponível", style="yellow")
    
    def analisar_projeto(self, projeto_path: str) -> Dict[str, Any]:
        """
        Analisa qualquer projeto e retorna diagnóstico
        """
        try:
            path = Path(projeto_path)
            timestamp = datetime.now().isoformat()
            
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console
            ) as progress:
                task = progress.add_task("🔍 Analisando projeto...", total=5)
                
                # Estrutura básica de resultados
                resultados = {
                    "meta": {
                        "projeto": path.name,
                        "caminho": str(path.absolute()),
                        "timestamp": timestamp,
                        "auditor": "Auditor Universal v1.0",
                        "tempo_analise": None
                    },
                    "estatisticas": {},
                    "arquivos": [],
                    "problemas": [],
                    "recomendacoes": [],
                    "saude": 0
                }
                
                progress.update(task, advance=1, description="📁 Coletando arquivos...")
                time.sleep(0.5)
                
                # 1. COLETA BÁSICA
                arquivos_python = []
                outros_arquivos = []
                
                for arquivo in path.rglob("*"):
                    if arquivo.is_file():
                        # Ignora diretórios comuns
                        if any(part.startswith('.') or part in ['__pycache__', 'node_modules', 'venv', '.git'] 
                              for part in arquivo.parts):
                            continue
                        
                        if arquivo.suffix == '.py':
                            analise = self._analisar_python(arquivo)
                            if analise and "erro" not in analise:
                                arquivos_python.append(analise)
                        elif arquivo.suffix in ['.json', '.yaml', '.yml', '.toml', '.env']:
                            outros_arquivos.append(self._analisar_config(arquivo))
                        elif arquivo.suffix == '.md':
                            outros_arquivos.append(self._analisar_doc(arquivo))
                        elif arquivo.suffix in ['.js', '.ts', '.jsx', '.tsx']:
                            outros_arquivos.append(self._analisar_javascript(arquivo))
                
                progress.update(task, advance=1, description="📊 Calculando métricas...")
                time.sleep(0.5)
                
                # 2. CÁLCULO DE MÉTRICAS
                resultados["estatisticas"] = {
                    "total_arquivos": len(arquivos_python) + len(outros_arquivos),
                    "arquivos_python": len(arquivos_python),
                    "outros_arquivos": len(outros_arquivos),
                    "linhas_codigo": sum(a.get("linhas", 0) for a in arquivos_python),
                    "funcoes": sum(a.get("funcoes", 0) for a in arquivos_python),
                    "classes": sum(a.get("classes", 0) for a in arquivos_python),
                    "tamanho_total_kb": sum(a.get("tamanho_kb", 0) for a in arquivos_python + outros_arquivos)
                }
                
                progress.update(task, advance=1, description="⚠️  Detectando problemas...")
                time.sleep(0.5)
                
                # 3. DETECÇÃO DE PROBLEMAS
                problemas = []
                
                # Analisa cada arquivo Python
                for arquivo in arquivos_python:
                    # Problemas de tamanho
                    if arquivo.get("linhas", 0) > 500:
                        problemas.append({
                            "tipo": "arquivo_muito_grande",
                            "arquivo": arquivo["nome"],
                            "caminho": arquivo.get("caminho", ""),
                            "gravidade": "alta",
                            "descricao": f"Arquivo muito grande ({arquivo['linhas']} linhas)",
                            "sugestao": "Considere dividir em módulos menores (ideal: < 300 linhas)",
                            "impacto": "Alta manutenibilidade"
                        })
                    elif arquivo.get("linhas", 0) > 300:
                        problemas.append({
                            "tipo": "arquivo_grande",
                            "arquivo": arquivo["nome"],
                            "caminho": arquivo.get("caminho", ""),
                            "gravidade": "media",
                            "descricao": f"Arquivo grande ({arquivo['linhas']} linhas)",
                            "sugestao": "Considere refatorar se continuar crescendo",
                            "impacto": "Média manutenibilidade"
                        })
                    
                    # Funções muito longas
                    for func in arquivo.get("funcoes_detalhes", []):
                        if func.get("linhas", 0) > 50:
                            problemas.append({
                                "tipo": "funcao_muito_longa",
                                "arquivo": arquivo["nome"],
                                "elemento": func["nome"],
                                "caminho": arquivo.get("caminho", ""),
                                "gravidade": "media",
                                "descricao": f"Função '{func['nome']}' tem {func['linhas']} linhas",
                                "sugestao": "Divida em funções menores (máx 30 linhas)",
                                "impacto": "Legibilidade reduzida"
                            })
                    
                    # Imports complexos
                    if arquivo.get("imports", 0) > 20:
                        problemas.append({
                            "tipo": "muitos_imports",
                            "arquivo": arquivo["nome"],
                            "caminho": arquivo.get("caminho", ""),
                            "gravidade": "baixa",
                            "descricao": f"Muitos imports ({arquivo['imports']})",
                            "sugestao": "Considere refatorar dependências ou usar imports relativos",
                            "impacto": "Acoplamento alto"
                        })
                    
                    # Muitas funções em um arquivo
                    if arquivo.get("funcoes", 0) > 15:
                        problemas.append({
                            "tipo": "muitas_funcoes",
                            "arquivo": arquivo["nome"],
                            "caminho": arquivo.get("caminho", ""),
                            "gravidade": "baixa",
                            "descricao": f"Muitas funções ({arquivo['funcoes']}) em um arquivo",
                            "sugestao": "Agrupar funções relacionadas em módulos separados",
                            "impacto": "Baixa coesão"
                        })
                
                resultados["arquivos"] = arquivos_python[:20]  # Limita para não ficar enorme
                resultados["problemas"] = problemas
                
                progress.update(task, advance=1, description="🎯 Gerando recomendações...")
                time.sleep(0.5)
                
                # 4. CÁLCULO DE SAÚDE
                total_problemas = len(problemas)
                saude = 100
                
                # Conta problemas por gravidade corretamente
                problemas_altos = sum(1 for p in problemas if p.get("gravidade") == "alta")
                problemas_medios = sum(1 for p in problemas if p.get("gravidade") == "media")
                problemas_baixos = sum(1 for p in problemas if p.get("gravidade") == "baixa")
                
                # Penalidades por gravidade
                penalidade_alta = problemas_altos * 10
                penalidade_media = problemas_medios * 5
                penalidade_baixa = problemas_baixos * 2
                
                saude -= min(penalidade_alta + penalidade_media + penalidade_baixa, 50)
                resultados["saude"] = max(saude, 30)  # Mínimo 30%
                
                # 5. RECOMENDAÇÕES (com IA se disponível)
                if problemas and self.ai_enhancer:
                    recomendacoes = self._gerar_recomendacoes_ia(problemas, resultados["estatisticas"])
                else:
                    recomendacoes = self._gerar_recomendacoes_basicas(problemas)
                
                resultados["recomendacoes"] = recomendacoes
                
                progress.update(task, advance=1, description="📋 Gerando relatório...")
                time.sleep(0.5)
                
                # 6. RELATÓRIO RESUMIDO
                resultados["resumo"] = self._gerar_resumo(resultados)
                resultados["meta"]["tempo_analise"] = f"{datetime.now().timestamp() - time.time():.1f}s"
                
                # Salvar no histórico
                self.audit_history.append({
                    "timestamp": timestamp,
                    "projeto": path.name,
                    "problemas": len(problemas),
                    "saude": resultados["saude"]
                })
                
                # Manter apenas últimos 50 históricos
                if len(self.audit_history) > 50:
                    self.audit_history = self.audit_history[-50:]
                
                return resultados
                
        except Exception as e:
            console.print(f"❌ Erro na análise: {e}", style="red")
            return {
                "meta": {
                    "projeto": "ERRO",
                    "timestamp": datetime.now().isoformat(),
                    "erro": str(e)
                },
                "problemas": [{"tipo": "erro_auditoria", "descricao": str(e)}]
            }
    
    def analisar_arquivo(self, arquivo_path: str) -> Dict:
        """Analisa um único arquivo rapidamente"""
        try:
            path = Path(arquivo_path)
            
            if not path.exists():
                return {"erro": "Arquivo não encontrado"}
            
            if path.suffix == '.py':
                analise = self._analisar_python(path)
                
                # Verifica problemas específicos
                problemas = []
                if analise.get("linhas", 0) > 300:
                    problemas.append({
                        "tipo": "arquivo_grande",
                        "gravidade": "alta" if analise["linhas"] > 500 else "media",
                        "descricao": f"Arquivo com {analise['linhas']} linhas"
                    })
                
                for func in analise.get("funcoes_detalhes", []):
                    if func.get("linhas", 0) > 50:
                        problemas.append({
                            "tipo": "funcao_longa",
                            "gravidade": "media",
                            "descricao": f"Função '{func['nome']}' com {func['linhas']} linhas"
                        })
                
                return {
                    "arquivo": path.name,
                    "analise": analise,
                    "problemas": problemas,
                    "timestamp": datetime.now().isoformat()
                }
            
            return {"arquivo": path.name, "tipo": "não_python"}
            
        except Exception as e:
            return {"erro": str(e)}
    
    def _analisar_python(self, arquivo_path: Path) -> Dict:
        """Análise básica de arquivo Python"""
        try:
            with open(arquivo_path, 'r', encoding='utf-8', errors='ignore') as f:
                conteudo = f.read()
                linhas = conteudo.split('\n')
                
                # Contagens básicas
                linhas_nao_vazias = [l for l in linhas if l.strip()]
                imports = [l for l in linhas if re.match(r'^(import|from)\s+', l.strip())]
                funcoes = [l for l in linhas if l.strip().startswith('def ')]
                classes = [l for l in linhas if l.strip().startswith('class ')]
                
                # Detalhes das funções
                funcoes_detalhes = []
                try:
                    arvore = ast.parse(conteudo)
                    for node in ast.walk(arvore):
                        if isinstance(node, ast.FunctionDef):
                            # Calcula linhas da função
                            linha_inicio = node.lineno
                            linha_fim = node.end_lineno if hasattr(node, 'end_lineno') else linha_inicio
                            funcoes_detalhes.append({
                                "nome": node.name,
                                "linhas": linha_fim - linha_inicio + 1,
                                "args": len(node.args.args),
                                "linha_inicio": linha_inicio
                            })
                except:
                    pass  # Ignora erros de parse
                
                # Detecta imports específicos
                imports_detalhados = []
                for imp in imports[:10]:  # Limita para não ficar enorme
                    imports_detalhados.append(imp.strip())
                
                return {
                    "nome": arquivo_path.name,
                    "caminho": str(arquivo_path.relative_to(arquivo_path.parent.parent.parent)) 
                               if arquivo_path.is_relative_to(Path.cwd().parent.parent) 
                               else str(arquivo_path),
                    "linhas": len(linhas),
                    "linhas_nao_vazias": len(linhas_nao_vazias),
                    "imports": len(imports),
                    "imports_lista": imports_detalhados,
                    "funcoes": len(funcoes),
                    "classes": len(classes),
                    "tamanho_kb": arquivo_path.stat().st_size / 1024,
                    "funcoes_detalhes": funcoes_detalhes[:15],  # Limita
                    "ultima_modificacao": datetime.fromtimestamp(arquivo_path.stat().st_mtime).isoformat()
                }
        except Exception as e:
            return {
                "nome": arquivo_path.name,
                "erro": str(e),
                "linhas": 0
            }
    
    def _analisar_config(self, arquivo_path: Path) -> Dict:
        """Análise básica de arquivos de configuração"""
        try:
            return {
                "nome": arquivo_path.name,
                "tipo": "configuracao",
                "tamanho_kb": arquivo_path.stat().st_size / 1024,
                "ultima_modificacao": datetime.fromtimestamp(arquivo_path.stat().st_mtime).isoformat()
            }
        except:
            return {"nome": arquivo_path.name, "tipo": "configuracao"}
    
    def _analisar_doc(self, arquivo_path: Path) -> Dict:
        """Análise básica de documentação"""
        try:
            with open(arquivo_path, 'r', encoding='utf-8') as f:
                linhas = f.readlines()
                return {
                    "nome": arquivo_path.name,
                    "tipo": "documentacao",
                    "linhas": len(linhas),
                    "tamanho_kb": arquivo_path.stat().st_size / 1024,
                    "ultima_modificacao": datetime.fromtimestamp(arquivo_path.stat().st_mtime).isoformat()
                }
        except:
            return {"nome": arquivo_path.name, "tipo": "documentacao"}
    
    def _analisar_javascript(self, arquivo_path: Path) -> Dict:
        """Análise básica de arquivos JavaScript/TypeScript"""
        try:
            with open(arquivo_path, 'r', encoding='utf-8') as f:
                conteudo = f.read()
                linhas = conteudo.split('\n')
                
                # Detecção simples de funções
                funcoes = []
                for i, linha in enumerate(linhas):
                    if any(keyword in linha for keyword in ['function ', 'const ', 'let ', 'var ']):
                        if '=>' in linha or 'function' in linha or '= function' in linha:
                            funcoes.append({"linha": i+1, "conteudo": linha.strip()[:50]})
                
                return {
                    "nome": arquivo_path.name,
                    "tipo": "javascript",
                    "linhas": len(linhas),
                    "funcoes_detectadas": len(funcoes),
                    "tamanho_kb": arquivo_path.stat().st_size / 1024,
                    "ultima_modificacao": datetime.fromtimestamp(arquivo_path.stat().st_mtime).isoformat()
                }
        except:
            return {"nome": arquivo_path.name, "tipo": "javascript"}
    
    def _gerar_recomendacoes_basicas(self, problemas: List) -> List:
        """Gera recomendações básicas sem IA"""
        recomendacoes = []
        
        # Agrupa problemas por tipo
        tipos = {}
        for p in problemas:
            tipo = p.get("tipo")
            tipos[tipo] = tipos.get(tipo, 0) + 1
        
        # Recomendações baseadas em frequência
        if tipos.get("arquivo_muito_grande", 0) > 0:
            recomendacoes.append({
                "prioridade": "alta",
                "titulo": "Dividir arquivos grandes",
                "descricao": f"{tipos.get('arquivo_muito_grande', 0)} arquivo(s) com mais de 500 linhas",
                "acao": "Refatorar arquivos grandes em módulos menores",
                "estimativa": "2-4 horas por arquivo",
                "beneficio": "Melhora manutenibilidade e legibilidade"
            })
        
        if tipos.get("funcao_muito_longa", 0) > 0:
            recomendacoes.append({
                "prioridade": tipos.get("funcao_muito_longa", 0) > 5 and "alta" or "media",
                "titulo": "Refatorar funções longas",
                "descricao": f"{tipos.get('funcao_muito_longa', 0)} função(ões) com mais de 50 linhas",
                "acao": "Dividir funções longas em funções menores e especializadas",
                "estimativa": "30 minutos por função",
                "beneficio": "Aumenta legibilidade e facilita testes"
            })
        
        if tipos.get("muitos_imports", 0) > 0:
            recomendacoes.append({
                "prioridade": "baixa",
                "titulo": "Simplificar imports",
                "descricao": f"{tipos.get('muitos_imports', 0)} arquivo(s) com muitos imports",
                "acao": "Reorganizar imports e usar imports relativos quando possível",
                "estimativa": "15 minutos por arquivo",
                "beneficio": "Reduz acoplamento e melhora organização"
            })
        
        # Recomendação padrão se houver problemas mas nenhuma recomendação específica
        if not recomendacoes and problemas:
            recomendacoes.append({
                "prioridade": "media",
                "titulo": "Revisão geral de código",
                "descricao": f"{len(problemas)} problemas detectados no projeto",
                "acao": "Revisar código completo para identificar oportunidades de melhoria",
                "estimativa": "1-2 horas",
                "beneficio": "Melhoria geral da qualidade do código"
            })
        
        # Recomendação de melhor prática se o projeto estiver saudável
        if not problemas:
            recomendacoes.append({
                "prioridade": "baixa",
                "titulo": "Manter qualidade",
                "descricao": "Projeto em bom estado. Continue com as boas práticas.",
                "acao": "Manter padrões atuais e revisar periodicamente",
                "estimativa": "N/A",
                "beneficio": "Manutenção da qualidade existente"
            })
        
        return recomendacoes
    
    def _gerar_recomendacoes_ia(self, problemas: List, estatisticas: Dict) -> List:
        """Gera recomendações usando IA do G.U.I.G.O"""
        try:
            # Prepara contexto para IA
            contexto = f"""
            PROJETO: {estatisticas['total_arquivos']} arquivos ({estatisticas['arquivos_python']} Python)
            LINHAS: {estatisticas['linhas_codigo']} linhas de código
            FUNÇÕES: {estatisticas['funcoes']} funções, {estatisticas['classes']} classes
            
            PROBLEMAS DETECTADOS ({len(problemas)}):
            {json.dumps(problemas[:10], indent=2, ensure_ascii=False)}
            
            BASEADO NESTA ANÁLISE, gere 3-5 recomendações práticas de melhoria.
            Formato de resposta JSON:
            {{
                "recomendacoes": [
                    {{
                        "prioridade": "alta|media|baixa",
                        "titulo": "Título curto e objetivo",
                        "descricao": "Descrição do problema e impacto",
                        "acao": "Ação concreta a ser tomada",
                        "estimativa": "Tempo estimado (ex: '2 horas', '30 minutos')",
                        "beneficio": "Benefício esperado"
                    }}
                ]
            }}
            
            Seja prático e objetivo. Foque em melhorias que podem ser implementadas rapidamente.
            """
            
            resposta = self.ai_enhancer.enhance_text(contexto, max_tokens=800)
            
            # Tenta extrair JSON da resposta
            try:
                # Procura por JSON na resposta
                match = re.search(r'\{.*\}', resposta, re.DOTALL)
                if match:
                    json_str = match.group()
                    # Limpa possíveis formatações
                    json_str = re.sub(r'```json\s*|\s*```', '', json_str)
                    dados = json.loads(json_str)
                    return dados.get("recomendacoes", [])
            except json.JSONDecodeError:
                console.print("⚠️  Não foi possível parsear JSON da IA", style="yellow")
            
            # Fallback para resposta básica
            return self._gerar_recomendacoes_basicas(problemas)
            
        except Exception as e:
            console.print(f"⚠️  IA não respondeu: {e}", style="yellow")
            return self._gerar_recomendacoes_basicas(problemas)
    
    def _gerar_resumo(self, resultados: Dict) -> str:
        """Gera resumo em texto"""
        stats = resultados["estatisticas"]
        problemas = resultados["problemas"]
        saude = resultados["saude"]
        
        emoji_saude = "💚" if saude >= 80 else "💛" if saude >= 60 else "❤️"
        
        # Conta problemas por gravidade
        alta = sum(1 for p in problemas if p.get("gravidade") == "alta")
        media = sum(1 for p in problemas if p.get("gravidade") == "media")
        baixa = sum(1 for p in problemas if p.get("gravidade") == "baixa")
        
        resumo = f"""
{emoji_saude} SAÚDE DO PROJETO: {saude:.0f}/100

📊 ESTATÍSTICAS:
• Total de arquivos: {stats['total_arquivos']}
• Arquivos Python: {stats['arquivos_python']}
• Linhas de código: {stats['linhas_codigo']:,}
• Funções: {stats['funcoes']} | Classes: {stats['classes']}
• Tamanho total: {stats.get('tamanho_total_kb', 0):.1f} KB

⚠️  PROBLEMAS DETECTADOS: {len(problemas)}
  🔴 Alta: {alta} | 🟡 Média: {media} | 🔵 Baixa: {baixa}

🎯 RECOMENDAÇÕES PRIORIZADAS: {len(resultados['recomendacoes'])}
"""
        
        # Adiciona as 3 principais recomendações
        for i, rec in enumerate(resultados['recomendacoes'][:3], 1):
            descricao = rec.get('descricao', rec.get('titulo', 'Recomendação'))
            resumo += f"  {i}. {descricao}\n"
        
        return resumo
    
    def gerar_relatorio_console(self, resultados: Dict):
        """Exibe relatório formatado no console"""
        console.print("\n" + "="*60, style="bold blue")
        console.print("📋 RELATÓRIO DE AUDITORIA UNIVERSAL", style="bold white on blue")
        console.print("="*60, style="bold blue")
        
        # Informações do projeto
        meta = resultados["meta"]
        console.print(f"\n📁 Projeto: [bold]{meta['projeto']}[/bold]")
        console.print(f"📂 Caminho: {meta['caminho']}")
        console.print(f"🕐 Data: {meta['timestamp'][:19]}")
        if meta.get('tempo_analise'):
            console.print(f"⏱️  Tempo análise: {meta['tempo_analise']}")
        
        # Estatísticas
        stats = resultados["estatisticas"]
        table_stats = Table(title="📊 Estatísticas do Projeto", show_header=True, header_style="bold")
        table_stats.add_column("Métrica")
        table_stats.add_column("Valor", justify="right")
        
        table_stats.add_row("Arquivos totais", f"{stats['total_arquivos']:,}")
        table_stats.add_row("Arquivos Python", f"{stats['arquivos_python']:,}")
        table_stats.add_row("Linhas de código", f"{stats['linhas_codigo']:,}")
        table_stats.add_row("Funções", f"{stats['funcoes']:,}")
        table_stats.add_row("Classes", f"{stats['classes']:,}")
        table_stats.add_row("Tamanho total", f"{stats.get('tamanho_total_kb', 0):.1f} KB")
        
        console.print(table_stats)
        
        # Saúde do projeto
        saude = resultados["saude"]
        cor_saude = "green" if saude >= 80 else "yellow" if saude >= 60 else "red"
        barra = "█" * int(saude/10) + "░" * (10 - int(saude/10))
        console.print(f"\n🏥 Saúde do projeto: [{cor_saude}]{saude:.0f}/100[/{cor_saude}]")
        console.print(f"   [{cor_saude}]{barra}[/{cor_saude}]")
        
        # Problemas
        problemas = resultados["problemas"]
        if problemas:
            console.print(f"\n⚠️  [bold red]{len(problemas)} PROBLEMAS DETECTADOS[/bold red]")
            
            # Agrupa por gravidade
            problemas_por_gravidade = {}
            for p in problemas:
                gravidade = p.get("gravidade", "desconhecido")
                if gravidade not in problemas_por_gravidade:
                    problemas_por_gravidade[gravidade] = []
                problemas_por_gravidade[gravidade].append(p)
            
            # Mostra por ordem de gravidade
            for gravidade in ["alta", "media", "baixa"]:
                if gravidade in problemas_por_gravidade:
                    cor = {"alta": "red", "media": "yellow", "baixa": "blue"}.get(gravidade, "white")
                    console.print(f"\n  [{cor}]● {gravidade.upper()} ({len(problemas_por_gravidade[gravidade])}):[/{cor}]")
                    
                    for i, p in enumerate(problemas_por_gravidade[gravidade][:3], 1):
                        console.print(f"    {i}. {p['arquivo']}: {p['descricao']}")
                    
                    if len(problemas_por_gravidade[gravidade]) > 3:
                        console.print(f"    ... e mais {len(problemas_por_gravidade[gravidade]) - 3} problemas")
        
        # Recomendações
        recoms = resultados["recomendacoes"]
        if recoms:
            console.print(f"\n🎯 [bold green]{len(recoms)} RECOMENDAÇÕES[/bold green]")
            
            for i, r in enumerate(recoms, 1):
                prioridade = r.get("prioridade", "baixa")
                cor = {"alta": "red", "media": "yellow", "baixa": "green"}.get(prioridade, "white")
                
                console.print(f"\n  {i}. [{cor}]● {r.get('titulo', r.get('acao', 'N/A'))}[/{cor}]")
                console.print(f"     📝 {r.get('descricao', '')}")
                console.print(f"     🛠️  Ação: {r.get('acao', 'N/A')}")
                
                if r.get('estimativa'):
                    console.print(f"     ⏱️  Estimativa: {r['estimativa']}")
                
                if r.get('beneficio'):
                    console.print(f"     ✅ Benefício: {r['beneficio']}")
        
        console.print("\n" + "="*60, style="bold blue")
        
        # Resumo final
        if "resumo" in resultados:
            console.print(Panel(resultados["resumo"], title="📋 Resumo Executivo", border_style="green"))
        
        console.print("\n✅ Auditoria concluída! Relatórios disponíveis em:", style="bold green")
        console.print("   • console (acima)")
        console.print("   • JSON (use --json para exportar)")
        console.print("   • HTML (use --html para exportar)")
        
        return resultados
    
    def exportar_json(self, resultados: Dict, caminho: str = "auditoria.json"):
        """Exporta resultados para JSON"""
        try:
            with open(caminho, 'w', encoding='utf-8') as f:
                json.dump(resultados, f, indent=2, ensure_ascii=False)
            console.print(f"💾 JSON salvo em: {caminho}", style="green")
            return caminho
        except Exception as e:
            console.print(f"❌ Erro ao salvar JSON: {e}", style="red")
            return None
    
    def exportar_html(self, resultados: Dict, caminho: str = "auditoria.html"):
        """Exporta resultados para HTML simples"""
        try:
            # Gera HTML básico
            stats = resultados["estatisticas"]
            problemas = resultados["problemas"]
            saude = resultados["saude"]
            
            # Cores baseadas na saúde
            cor_saude = "green" if saude >= 80 else "orange" if saude >= 60 else "red"
            
            # Constrói os cards de problemas
            problemas_html = ""
            for p in problemas[:15]:
                gravidade = p.get('gravidade', 'low')
                problemas_html += f'''
            <div class="problem-card">
                <span class="badge badge-{gravidade}">{p.get('gravidade', 'baixa').upper()}</span>
                <strong>{p['arquivo']}</strong>: {p['descricao']}<br>
                <small>Sugestão: {p.get('sugestao', 'N/A')}</small>
            </div>'''
            
            # Adiciona mensagem se houver mais problemas
            if len(problemas) > 15:
                problemas_html += f'<p><em>... e mais {len(problemas) - 15} problemas</em></p>'
            
            # Constrói os cards de recomendações
            recomendacoes_html = ""
            for r in resultados['recomendacoes']:
                prioridade = r.get('prioridade', 'baixa')
                titulo = r.get('titulo', r.get('acao', 'N/A'))
                descricao = r.get('descricao', '')
                acao = r.get('acao', 'N/A')
                estimativa = r.get('estimativa', 'N/A')
                
                recomendacoes_html += f'''
            <div class="recommendation-card">
                <span class="badge badge-priority">{prioridade.upper()}</span>
                <strong>{titulo}</strong><br>
                <p>{descricao}</p>
                <small>Ação: {acao} | Estimativa: {estimativa}</small>
            </div>'''
            
            html = f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Auditoria - {resultados['meta']['projeto']}</title>
    <style>
        body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 20px; background: #f5f7fa; color: #333; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); overflow: hidden; }}
        .header {{ background: linear-gradient(135deg, #2c3e50, #3498db); color: white; padding: 30px; text-align: center; }}
        .content {{ padding: 30px; }}
        .metric-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin: 30px 0; }}
        .metric-card {{ background: #f8f9fa; border-radius: 8px; padding: 20px; text-align: center; border-left: 4px solid #3498db; }}
        .metric-value {{ font-size: 2em; font-weight: bold; color: #2c3e50; margin: 10px 0; }}
        .health-score {{ font-size: 4em; font-weight: bold; text-align: center; margin: 30px 0; color: {cor_saude}; }}
        .problem-card {{ background: #ffeaea; border-left: 4px solid #e74c3c; margin: 10px 0; padding: 15px; border-radius: 4px; }}
        .recommendation-card {{ background: #e8f7ec; border-left: 4px solid #27ae60; margin: 10px 0; padding: 15px; border-radius: 4px; }}
        .badge {{ display: inline-block; padding: 3px 8px; border-radius: 12px; font-size: 0.8em; font-weight: bold; margin-right: 10px; }}
        .badge-high {{ background: #e74c3c; color: white; }}
        .badge-medium {{ background: #f39c12; color: white; }}
        .badge-low {{ background: #3498db; color: white; }}
        .badge-priority {{ background: #9b59b6; color: white; }}
        .timestamp {{ color: #7f8c8d; font-size: 0.9em; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📋 Auditoria Universal</h1>
            <h2>{resultados['meta']['projeto']}</h2>
            <p class="timestamp">Gerado em: {resultados['meta']['timestamp']}</p>
        </div>
        
        <div class="content">
            <div class="health-score">
                {saude:.0f}/100
                <div style="font-size: 0.3em; margin-top: 10px;">SAÚDE DO PROJETO</div>
            </div>
            
            <h2>📊 Estatísticas</h2>
            <div class="metric-grid">
                <div class="metric-card">
                    <div>Arquivos Totais</div>
                    <div class="metric-value">{stats['total_arquivos']}</div>
                </div>
                <div class="metric-card">
                    <div>Arquivos Python</div>
                    <div class="metric-value">{stats['arquivos_python']}</div>
                </div>
                <div class="metric-card">
                    <div>Linhas de Código</div>
                    <div class="metric-value">{stats['linhas_codigo']:,}</div>
                </div>
                <div class="metric-card">
                    <div>Funções</div>
                    <div class="metric-value">{stats['funcoes']}</div>
                </div>
            </div>
            
            <h2>⚠️ Problemas Detectados ({len(problemas)})</h2>
            {problemas_html}
            
            <h2>🎯 Recomendações ({len(resultados['recomendacoes'])})</h2>
            {recomendacoes_html}
            
            <div style="margin-top: 40px; padding-top: 20px; border-top: 1px solid #eee; text-align: center; color: #7f8c8d;">
                <p>Gerado por G.U.I.G.O Auditor Universal v1.0</p>
                <p>📧 Relatório automático - Para auditorias manuais, consulte o desenvolvedor</p>
            </div>
        </div>
    </div>
</body>
</html>'''
            
            with open(caminho, 'w', encoding='utf-8') as f:
                f.write(html)
            
            console.print(f"🌐 HTML salvo em: {caminho}", style="green")
            return caminho
            
        except Exception as e:
            console.print(f"❌ Erro ao gerar HTML: {e}", style="red")
            return None


# ============================================================================
# CLIENTE CLI INDEPENDENTE
# ============================================================================

def main():
    """Função principal para uso via CLI"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='🎯 Auditor Universal - Analisador de Código Inteligente',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos:
  %(prog)s .                    # Analisa diretório atual
  %(prog)s /caminho/projeto --json  # Analisa e exporta JSON
  %(prog)s arquivo.py           # Analisa um único arquivo
        """
    )
    
    parser.add_argument('caminho', help='Caminho do projeto ou arquivo para auditar')
    parser.add_argument('--json', help='Exportar para JSON', action='store_true')
    parser.add_argument('--html', help='Exportar para HTML', action='store_true')
    parser.add_argument('--brief', help='Modo resumido (apenas problemas)', action='store_true')
    parser.add_argument('--output', help='Diretório de saída (padrão: auto_doc/audit_reports)')
    
    args = parser.parse_args()
    
    auditor = AuditorUniversal()
    
    # Verifica se é arquivo ou diretório
    caminho = Path(args.caminho)
    if not caminho.exists():
        console.print(f"❌ Caminho não encontrado: {caminho}", style="red")
        return
    
    if caminho.is_file() and caminho.suffix == '.py':
        # Análise de arquivo único
        console.print(f"🔍 Analisando arquivo: {caminho.name}", style="bold blue")
        resultado = auditor.analisar_arquivo(str(caminho))
        
        if "erro" in resultado:
            console.print(f"❌ {resultado['erro']}", style="red")
        else:
            console.print(f"📊 Arquivo analisado: {resultado['arquivo']}")
            if resultado.get('problemas'):
                console.print(f"⚠️  {len(resultado['problemas'])} problema(s) detectado(s)")
                for p in resultado['problemas']:
                    console.print(f"   • {p['descricao']}")
            else:
                console.print("✅ Nenhum problema detectado")
    else:
        # Análise de projeto completo
        resultado = auditor.analisar_projeto(str(caminho))
        
        if args.brief:
            # Modo resumido
            problemas = resultado.get("problemas", [])
            if problemas:
                console.print(f"\n⚠️  [bold red]{len(problemas)} PROBLEMAS DETECTADOS[/bold red]")
                for p in problemas[:10]:
                    gravidade = p.get("gravidade", "desconhecido")
                    cor = {"alta": "red", "media": "yellow", "baixa": "blue"}.get(gravidade, "white")
                    console.print(f"  [{cor}]• {p['arquivo']}: {p['descricao']}[/{cor}]")
                
                if len(problemas) > 10:
                    console.print(f"  ... e mais {len(problemas) - 10} problemas")
            else:
                console.print("✅ [bold green]Nenhum problema detectado![/bold green]")
        else:
            # Modo completo
            auditor.gerar_relatorio_console(resultado)
        
        # Exporta se solicitado
        output_dir = Path(args.output or "auto_doc/audit_reports")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        base_name = f"auditoria_{caminho.name}_{timestamp}"
        
        if args.json:
            json_path = output_dir / f"{base_name}.json"
            auditor.exportar_json(resultado, str(json_path))
        
        if args.html:
            html_path = output_dir / f"{base_name}.html"
            auditor.exportar_html(resultado, str(html_path))
        
        if not args.json and not args.html:
            # Sugere exportação
            console.print(f"\n💡 Dica: Use --json e/ou --html para exportar relatórios", style="yellow")
            console.print(f"   Exemplo: python {__file__} {args.caminho} --json --html", style="yellow")


if __name__ == "__main__":
    main()