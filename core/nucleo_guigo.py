# core/nucleo_guigo.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🎯 NÚCLEO G.U.I.G.O - Sistema Principal REAL
===========================================
Núcleo simplificado que GERA documentações RICAS de verdade
"""

import os
import ast
import json
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
from rich.console import Console

console = Console()


class AnalisadorReal:
    """Analisador REAL que gera documentações ricas"""
    
    def __init__(self):
        self.enhancer = None
        try:
            from .ai_enhancer import AIEnhancer
            self.enhancer = AIEnhancer()
        except:
            pass
    
    def analisar_arquivo_python(self, caminho_arquivo: str) -> Dict[str, Any]:
        """Analisa arquivo Python e retorna estrutura COMPLETA"""
        try:
            with open(caminho_arquivo, 'r', encoding='utf-8') as f:
                conteudo = f.read()
            
            arquivo_nome = Path(caminho_arquivo).name
            info_arquivo = self._obter_info_arquivo(caminho_arquivo, conteudo)
            
            try:
                arvore = ast.parse(conteudo)
                
                # Extrair TUDO do arquivo
                analise = {
                    **info_arquivo,
                    "linguagem": "Python",
                    "imports": self._extrair_imports(arvore),
                    "funcoes": self._extrair_funcoes(arvore),
                    "classes": self._extrair_classes(arvore),
                    "decoradores": self._extrair_decoradores(conteudo),
                    "docstrings": self._extrair_docstrings(arvore),
                    "comentarios": self._analisar_comentarios(conteudo),
                    "complexidade": self._calcular_complexidade(conteudo),
                    "proposito": self._inferir_proposito(conteudo, arquivo_nome),
                    "caracteristicas": self._extrair_caracteristicas(conteudo)
                }
                
                return analise
                
            except SyntaxError:
                # Fallback para análise regex se AST falhar
                return self._analise_fallback_python(conteudo, caminho_arquivo, info_arquivo)
                
        except Exception as e:
            return {
                "erro": str(e),
                "arquivo": caminho_arquivo
            }
    
    def _obter_info_arquivo(self, caminho: str, conteudo: str) -> Dict[str, Any]:
        """Obtém informações básicas do arquivo"""
        stat = Path(caminho).stat()
        linhas = conteudo.split('\n')
        
        return {
            "nome": Path(caminho).name,
            "caminho_absoluto": str(Path(caminho).absolute()),
            "diretorio": str(Path(caminho).parent),
            "tamanho_bytes": stat.st_size,
            "tamanho_humano": self._formatar_tamanho(stat.st_size),
            "linhas_total": len(linhas),
            "linhas_nao_vazias": len([l for l in linhas if l.strip()]),
            "criado_em": datetime.fromtimestamp(stat.st_ctime).isoformat(),
            "modificado_em": datetime.fromtimestamp(stat.st_mtime).isoformat()
        }
    
    def _extrair_imports(self, arvore: ast.AST) -> List[Dict]:
        """Extrai todos os imports do arquivo"""
        imports = []
        
        for node in ast.walk(arvore):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append({
                        "tipo": "import",
                        "modulo": alias.name,
                        "alias": alias.asname,
                        "categoria": self._categorizar_modulo(alias.name)
                    })
            elif isinstance(node, ast.ImportFrom):
                modulo = node.module or ""
                for alias in node.names:
                    imports.append({
                        "tipo": "from_import",
                        "modulo": modulo,
                        "nome": alias.name,
                        "alias": alias.asname,
                        "nivel": node.level,
                        "categoria": self._categorizar_modulo(modulo)
                    })
        
        return imports
    
    def _extrair_funcoes(self, arvore: ast.AST) -> List[Dict]:
        """Extrai todas as funções"""
        funcoes = []
        
        for node in ast.walk(arvore):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                docstring = ast.get_docstring(node)
                
                funcao_info = {
                    "nome": node.name,
                    "linha_inicio": node.lineno,
                    "e_async": isinstance(node, ast.AsyncFunctionDef),
                    "argumentos": len(node.args.args),
                    "argumentos_com_default": len(node.args.defaults),
                    "tem_varargs": node.args.vararg is not None,
                    "tem_kwargs": node.args.kwarg is not None,
                    "tem_decoradores": len(node.decorator_list) > 0,
                    "docstring": docstring,
                    "resumo_docstring": docstring.split('\n')[0] if docstring else None
                }
                
                # Tentar extrair tipo de retorno
                if hasattr(node, 'returns') and node.returns:
                    funcao_info["retorno"] = ast.unparse(node.returns) if hasattr(ast, 'unparse') else str(node.returns)
                
                funcoes.append(funcao_info)
        
        return funcoes
    
    def _extrair_classes(self, arvore: ast.AST) -> List[Dict]:
        """Extrai todas as classes"""
        classes = []
        
        for node in ast.walk(arvore):
            if isinstance(node, ast.ClassDef):
                docstring = ast.get_docstring(node)
                
                # Métodos da classe
                metodos = []
                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        metodos.append({
                            "nome": item.name,
                            "e_async": isinstance(item, ast.AsyncFunctionDef),
                            "e_estatico": any(
                                isinstance(d, ast.Name) and d.id == 'staticmethod' 
                                for d in item.decorator_list
                            ),
                            "e_classe": any(
                                isinstance(d, ast.Name) and d.id == 'classmethod' 
                                for d in item.decorator_list
                            )
                        })
                
                classe_info = {
                    "nome": node.name,
                    "linha_inicio": node.lineno,
                    "bases": [ast.unparse(base) for base in node.bases] if hasattr(ast, 'unparse') else [],
                    "metodos_total": len(metodos),
                    "metodos": metodos[:10],  # Limitar a 10 métodos
                    "tem_decoradores": len(node.decorator_list) > 0,
                    "docstring": docstring,
                    "resumo_docstring": docstring.split('\n')[0] if docstring else None,
                    "padrao": self._identificar_padrao_classe(node)
                }
                
                classes.append(classe_info)
        
        return classes
    
    def _extrair_docstrings(self, arvore: ast.AST) -> Dict[str, str]:
        """Extrai docstrings do módulo, classes e funções"""
        docstrings = {}
        
        # Docstring do módulo
        if arvore.body and isinstance(arvore.body[0], ast.Expr):
            if isinstance(arvore.body[0].value, ast.Constant):
                docstring_modulo = arvore.body[0].value.value
                if isinstance(docstring_modulo, str) and docstring_modulo.strip():
                    docstrings["modulo"] = docstring_modulo
        
        # Docstrings de classes
        for node in ast.walk(arvore):
            if isinstance(node, ast.ClassDef):
                docstring = ast.get_docstring(node)
                if docstring:
                    docstrings[f"classe_{node.name}"] = docstring
        
        # Docstrings de funções
        for node in ast.walk(arvore):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                docstring = ast.get_docstring(node)
                if docstring:
                    docstrings[f"funcao_{node.name}"] = docstring
        
        return docstrings
    
    def _categorizar_modulo(self, modulo: str) -> str:
        """Categoriza módulos por tipo"""
        if not modulo:
            return "outro"
        
        categorias = {
            "web": ["flask", "django", "fastapi", "tornado", "aiohttp"],
            "banco_dados": ["sqlalchemy", "psycopg2", "mysql", "sqlite3", "pymongo"],
            "ia_ml": ["tensorflow", "torch", "sklearn", "numpy", "pandas"],
            "async": ["asyncio", "asyncpg", "aiofiles"],
            "sistema": ["os", "sys", "pathlib", "shutil", "subprocess"],
            "utilidades": ["json", "datetime", "typing", "collections", "itertools"],
            "interface": ["click", "argparse", "typer", "rich"],
            "testes": ["pytest", "unittest", "mock"]
        }
        
        modulo_lower = modulo.lower()
        for categoria, modulos in categorias.items():
            if any(m in modulo_lower for m in modulos):
                return categoria
        
        return "outro"
    
    def _identificar_padrao_classe(self, node: ast.ClassDef) -> str:
        """Identifica padrões de design em classes"""
        nome_classe = node.name.lower()
        
        if any(padrao in nome_classe for padrao in ["factory", "builder", "creator"]):
            return "Factory"
        elif any(padrao in nome_classe for padrao in ["adapter", "wrapper"]):
            return "Adapter"
        elif any(padrao in nome_classe for padrao in ["singleton", "registry"]):
            return "Singleton"
        elif any(padrao in nome_classe for padrao in ["observer", "listener", "publisher"]):
            return "Observer"
        elif any(padrao in nome_classe for padrao in ["strategy", "policy"]):
            return "Strategy"
        elif any(padrao in nome_classe for padrao in ["command", "action", "handler"]):
            return "Command"
        
        # Verificar métodos mágicos
        metodos = [item.name for item in node.body if isinstance(item, ast.FunctionDef)]
        if "__enter__" in metodos and "__exit__" in metodos:
            return "Context Manager"
        elif "__iter__" in metodos and "__next__" in metodos:
            return "Iterator"
        elif "__call__" in metodos:
            return "Callable"
        
        return "Classe Regular"
    
    def _inferir_proposito(self, conteudo: str, nome_arquivo: str) -> Dict[str, Any]:
        """Infere o propósito do arquivo"""
        conteudo_lower = conteudo.lower()
        nome_lower = nome_arquivo.lower()
        
        # Padrões para identificar propósito
        if "if __name__ == '__main__'" in conteudo_lower:
            proposito_primario = "aplicacao_principal"
        elif "app.route" in conteudo_lower or "@api.route" in conteudo_lower:
            proposito_primario = "controlador_api"
        elif "class " in conteudo_lower and "def test_" in conteudo_lower:
            proposito_primario = "testes"
        elif "config" in nome_lower or "settings" in nome_lower:
            proposito_primario = "configuracao"
        elif "model" in nome_lower or "schema" in nome_lower:
            proposito_primario = "modelo_dados"
        elif "util" in nome_lower or "helper" in nome_lower:
            proposito_primario = "utilitario"
        else:
            proposito_primario = "modulo"
        
        # Características adicionais
        caracteristicas = []
        if "@app.route" in conteudo_lower:
            caracteristicas.append("rotas_web")
        if "import sqlalchemy" in conteudo_lower:
            caracteristicas.append("orm")
        if "async def" in conteudo_lower:
            caracteristicas.append("async")
        if "def test_" in conteudo_lower:
            caracteristicas.append("testes")
        
        return {
            "primario": proposito_primario,
            "caracteristicas": caracteristicas,
            "confianca": 0.8
        }
    
    def _calcular_complexidade(self, conteudo: str) -> Dict[str, Any]:
        """Calcula métricas de complexidade"""
        linhas = conteudo.split('\n')
        total_linhas = len(linhas)
        linhas_vazias = len([l for l in linhas if not l.strip()])
        
        # Contar funções e classes (simplificado)
        funcoes = len(re.findall(r'^def\s+\w+', conteudo, re.MULTILINE))
        classes = len(re.findall(r'^class\s+\w+', conteudo, re.MULTILINE))
        
        # Calcular complexidade (escala 1-10)
        complexidade = min(10, (total_linhas / 100) + (funcoes / 10) + (classes / 5))
        
        return {
            "score": round(complexidade, 1),
            "total_linhas": total_linhas,
            "linhas_vazias": linhas_vazias,
            "densidade_codigo": (total_linhas - linhas_vazias) / max(1, total_linhas),
            "funcoes": funcoes,
            "classes": classes,
            "funcoes_por_classe": funcoes / max(1, classes)
        }
    
    def _extrair_caracteristicas(self, conteudo: str) -> List[str]:
        """Extrai características técnicas do código"""
        caracteristicas = []
        conteudo_lower = conteudo.lower()
        
        # Frameworks web
        if any(fw in conteudo_lower for fw in ["flask", "django", "fastapi"]):
            caracteristicas.append("framework_web")
        
        # Banco de dados
        if any(db in conteudo_lower for db in ["sqlalchemy", "sqlite", "postgres", "mysql"]):
            caracteristicas.append("banco_dados")
        
        # Async/await
        if "async def" in conteudo_lower:
            caracteristicas.append("programacao_async")
        
        # APIs REST
        if any(api in conteudo_lower for api in ["@app.route", "rest", "api.route"]):
            caracteristicas.append("api_rest")
        
        # Testes
        if any(test in conteudo_lower for test in ["pytest", "unittest", "def test_"]):
            caracteristicas.append("testes_automatizados")
        
        # CLI
        if any(cli in conteudo_lower for cli in ["click", "argparse", "typer"]):
            caracteristicas.append("interface_cli")
        
        # IA/ML
        if any(ai in conteudo_lower for ai in ["tensorflow", "pytorch", "sklearn"]):
            caracteristicas.append("ia_ml")
        
        return caracteristicas
    
    def _formatar_tamanho(self, bytes: int) -> str:
        """Formata tamanho em bytes para humano"""
        for unidade in ['B', 'KB', 'MB', 'GB']:
            if bytes < 1024.0:
                return f"{bytes:.1f} {unidade}"
            bytes /= 1024.0
        return f"{bytes:.1f} TB"
    
    def _extrair_decoradores(self, conteudo: str) -> List[str]:
        """Extrai decoradores únicos"""
        return list(set(re.findall(r'@(\w+)', conteudo)))
    
    def _analisar_comentarios(self, conteudo: str) -> Dict[str, Any]:
        """Analisa comentários no código"""
        linhas = conteudo.split('\n')
        comentarios = [l for l in linhas if l.strip().startswith('#')]
        
        return {
            "total": len(comentarios),
            "percentual": len(comentarios) / max(1, len(linhas)) * 100,
            "densidade": len(comentarios) / max(1, len([l for l in linhas if l.strip()]))
        }
    
    def _analise_fallback_python(self, conteudo: str, caminho: str, info: Dict) -> Dict[str, Any]:
        """Análise fallback usando regex"""
        return {
            **info,
            "linguagem": "Python",
            "imports_simples": re.findall(r'^(?:import|from)\s+.+', conteudo, re.MULTILINE)[:20],
            "funcoes_simples": re.findall(r'^def\s+(\w+)', conteudo, re.MULTILINE),
            "classes_simples": re.findall(r'^class\s+(\w+)', conteudo, re.MULTILINE),
            "proposito": self._inferir_proposito(conteudo, Path(caminho).name),
            "complexidade": self._calcular_complexidade(conteudo)
        }


class GeradorDocumentacaoReal:
    """Gera documentação RICA de verdade"""
    
    def __init__(self):
        self.analisador = AnalisadorReal()
    
    def gerar_documentacao_rica(self, caminho_arquivo: str, saida_diretorio: str = None) -> Dict[str, Any]:
        """Gera documentação rica e completa"""
        try:
            if saida_diretorio is None:
                saida_diretorio = "./auto_doc/outputs"
            
            # Criar diretório de saída
            Path(saida_diretorio).mkdir(parents=True, exist_ok=True)
            
            # Analisar arquivo
            analise = self.analisador.analisar_arquivo_python(caminho_arquivo)
            
            if "erro" in analise:
                return {"sucesso": False, "erro": analise["erro"]}
            
            # Gerar conteúdo da documentação
            conteudo_doc = self._criar_conteudo_documentacao(analise, caminho_arquivo)
            
            # Aprimorar com IA se disponível
            if self.analisador.enhancer and self.analisador.enhancer.is_available():
                try:
                    contexto = f"Documentação do arquivo {Path(caminho_arquivo).name} com análise detalhada."
                    conteudo_doc = self.analisador.enhancer.enhance_text(conteudo_doc, contexto)
                except:
                    pass  # Continua sem aprimoramento se falhar
            
            # Nome do arquivo de saída
            nome_base = Path(caminho_arquivo).stem
            arquivo_doc = Path(saida_diretorio) / f"doc_rico_{nome_base}.md"
            
            # Salvar documentação
            with open(arquivo_doc, 'w', encoding='utf-8') as f:
                f.write(conteudo_doc)
            
            # Salvar análise JSON na knowledge base
            kb_dir = Path("./auto_doc/knowledge_base")
            kb_dir.mkdir(parents=True, exist_ok=True)
            
            arquivo_kb = kb_dir / f"{nome_base}_analise.json"
            with open(arquivo_kb, 'w', encoding='utf-8') as f:
                json.dump({
                    "arquivo_original": caminho_arquivo,
                    "arquivo_documentacao": str(arquivo_doc),
                    "analise_completa": analise,
                    "data_geracao": datetime.now().isoformat(),
                    "gerador": "NucleoGuigo"
                }, f, indent=2, ensure_ascii=False)
            
            return {
                "sucesso": True,
                "arquivo_documentacao": str(arquivo_doc),
                "arquivo_analise": str(arquivo_kb),
                "analise_rica": True,
                "estatisticas": {
                    "tamanho_doc_bytes": arquivo_doc.stat().st_size,
                    "funcoes_identificadas": len(analise.get("funcoes", [])),
                    "classes_identificadas": len(analise.get("classes", []))
                }
            }
            
        except Exception as e:
            return {
                "sucesso": False,
                "erro": str(e),
                "arquivo": caminho_arquivo
            }
    
    def _criar_conteudo_documentacao(self, analise: Dict[str, Any], caminho_arquivo: str) -> str:
        """Cria conteúdo de documentação rica"""
        nome_arquivo = Path(caminho_arquivo).name
        
        # Construir documentação
        conteudo = f"""# 📚 Documentação Detalhada - `{nome_arquivo}`

## 🎯 Propósito Semântico

**Tipo Principal**: {analise.get("proposito", {}).get("primario", "desconhecido")}  
**Confiança na Classificação**: {analise.get("proposito", {}).get("confianca", 0) * 100}%  
**Finalidade Geral**: {self._gerar_descricao_proposito(analise)}

## 📊 Informações do Arquivo

- **Caminho Completo**: `{analise.get("caminho_absoluto", caminho_arquivo)}`
- **Tamanho**: {analise.get("tamanho_humano", "N/A")} ({analise.get("tamanho_bytes", 0)} bytes)
- **Linhas de Código**:
  - Total: {analise.get("linhas_total", 0)}
  - Não vazias: {analise.get("linhas_nao_vazias", 0)}
- **Data de Criação**: {analise.get("criado_em", "N/A")}
- **Última Modificação**: {analise.get("modificado_em", "N/A")}

## 🏗️ Arquitetura e Características

### Características Principais:
"""
        
        # Adicionar características
        for caracteristica in analise.get("caracteristicas", []):
            conteudo += f"- **{caracteristica.replace('_', ' ').title()}**: {self._descrever_caracteristica(caracteristica)}\n"
        
        conteudo += f"""
## 🔍 Análise {analise.get("linguagem", "Desconhecida")} Detalhada
"""
        
        # Seções específicas por linguagem
        if analise.get("linguagem") == "Python":
            conteudo += self._adicionar_secoes_python(analise)
        
        # Seção de complexidade
        complexidade = analise.get("complexidade", {})
        if complexidade:
            conteudo += self._adicionar_secao_complexidade(complexidade)
        
        # Footer
        conteudo += f"""
---

*Documentação gerada automaticamente por **G.U.I.G.O** em {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*  
*Análise realizada usando técnicas de AST parsing e inferência semântica*
"""
        
        return conteudo
    
    def _gerar_descricao_proposito(self, analise: Dict) -> str:
        """Gera descrição do propósito baseada na análise"""
        proposito = analise.get("proposito", {}).get("primario", "")
        
        descricoes = {
            "aplicacao_principal": "Este módulo serve como ponto de entrada principal da aplicação, contendo a lógica de inicialização e execução.",
            "controlador_api": "Este arquivo define endpoints e controladores para APIs REST, gerenciando requisições e respostas HTTP.",
            "modulo": "Módulo de funcionalidades gerais que pode ser importado e utilizado em outras partes do sistema.",
            "configuracao": "Arquivo de configuração responsável por definir parâmetros e variáveis do sistema.",
            "modelo_dados": "Define estruturas de dados, modelos e schemas utilizados pela aplicação.",
            "utilitario": "Contém funções utilitárias e helpers para operações comuns e repetitivas.",
            "testes": "Arquivo de testes automatizados para validar a funcionalidade do código."
        }
        
        return descricoes.get(proposito, "Módulo com funcionalidades diversas que contribuem para o sistema como um todo.")
    
    def _descrever_caracteristica(self, caracteristica: str) -> str:
        """Descreve cada característica técnica"""
        descricoes = {
            "framework_web": "Utiliza framework web para construção de aplicações e APIs.",
            "banco_dados": "Contém integração com sistemas de banco de dados.",
            "programacao_async": "Implementa programação assíncrona para melhor performance.",
            "api_rest": "Define endpoints e funcionalidades de API REST.",
            "testes_automatizados": "Inclui testes automatizados para garantia de qualidade.",
            "interface_cli": "Implementa interface de linha de comando.",
            "ia_ml": "Contém implementações de inteligência artificial ou aprendizado de máquina.",
            "orm": "Utiliza Object-Relational Mapping para abstração de banco de dados."
        }
        
        return descricoes.get(caracteristica, "Característica técnica específica do código.")
    
    def _adicionar_secoes_python(self, analise: Dict) -> str:
        """Adiciona seções específicas de Python"""
        conteudo = "\n"
        
        # Imports por categoria
        imports = analise.get("imports", [])
        if imports:
            conteudo += "### 📦 Imports\n\n"
            
            # Agrupar por categoria
            imports_por_categoria = {}
            for imp in imports:
                categoria = imp.get("categoria", "outro")
                if categoria not in imports_por_categoria:
                    imports_por_categoria[categoria] = []
                imports_por_categoria[categoria].append(imp)
            
            for categoria, lista_imports in imports_por_categoria.items():
                conteudo += f"**{categoria.replace('_', ' ').title()}**:\n"
                for imp in lista_imports[:5]:  # Limitar a 5 por categoria
                    if imp["tipo"] == "import":
                        linha = f"`import {imp['modulo']}`"
                        if imp["alias"]:
                            linha += f" as `{imp['alias']}`"
                    else:
                        linha = f"`from {imp['modulo']} import {imp['nome']}`"
                        if imp["alias"]:
                            linha += f" as `{imp['alias']}`"
                    conteudo += f"- {linha}\n"
                conteudo += "\n"
        
        # Classes
        classes = analise.get("classes", [])
        if classes:
            conteudo += "### 🏛️ Classes\n\n"
            for classe in classes[:10]:  # Limitar a 10 classes
                conteudo += f"**{classe['nome']}** "
                
                # Informações adicionais
                extras = []
                if classe.get("bases"):
                    extras.append(f"herda de {', '.join(classe['bases'][:2])}")
                if classe["metodos_total"] > 0:
                    extras.append(f"{classe['metodos_total']} métodos")
                if classe.get("padrao") != "Classe Regular":
                    extras.append(f"padrão: {classe['padrao']}")
                
                if extras:
                    conteudo += f"({', '.join(extras)})"
                
                conteudo += "\n"
                
                # Docstring resumida
                if classe.get("resumo_docstring"):
                    conteudo += f"  *{classe['resumo_docstring'][:100]}...*\n"
                
                conteudo += "\n"
        
        # Funções
        funcoes = analise.get("funcoes", [])
        if funcoes:
            conteudo += "### ⚙️ Funções Principais\n\n"
            for funcao in funcoes[:15]:  # Limitar a 15 funções
                conteudo += f"**{funcao['nome']}**"
                
                # Indicadores
                if funcao["e_async"]:
                    conteudo += " ⚡"
                if funcao["tem_decoradores"]:
                    conteudo += " 🏷️"
                if funcao.get("docstring"):
                    conteudo += " 📝"
                
                # Informações
                info_parts = []
                if funcao["argumentos"] > 0:
                    info_parts.append(f"{funcao['argumentos']} args")
                if funcao.get("retorno"):
                    info_parts.append(f"→ {funcao['retorno']}")
                
                if info_parts:
                    conteudo += f" ({', '.join(info_parts)})"
                
                conteudo += "\n"
                
                # Docstring resumida
                if funcao.get("resumo_docstring"):
                    conteudo += f"  *{funcao['resumo_docstring'][:80]}...*\n"
                
                conteudo += "\n"
        
        # Docstrings
        docstrings = analise.get("docstrings", {})
        if docstrings and len(docstrings) > 1:  # Mais que apenas módulo
            conteudo += "### 📝 Documentação Interna\n\n"
            for chave, valor in list(docstrings.items())[:5]:  # Limitar a 5
                tipo = "Módulo" if chave == "modulo" else chave.split('_')[0].title()
                nome = chave.split('_')[-1] if '_' in chave else ""
                
                conteudo += f"**{tipo} {nome}**:\n"
                linhas = valor.strip().split('\n')
                primeira_linha = linhas[0] if linhas else ""
                conteudo += f"> {primeira_linha[:150]}...\n\n"
        
        return conteudo
    
    def _adicionar_secao_complexidade(self, complexidade: Dict) -> str:
        """Adiciona seção de análise de complexidade"""
        score = complexidade.get("score", 0)
        
        # Determinar nível
        if score <= 3:
            nivel = "Baixa"
            descricao = "Código simples e fácil de manter"
            cor = "🟢"
        elif score <= 6:
            nivel = "Média"
            descricao = "Bem estruturado com complexidade moderada"
            cor = "🟡"
        else:
            nivel = "Alta"
            descricao = "Código complexo que pode beneficiar de refatoração"
            cor = "🔴"
        
        conteudo = f"""
## 📈 Análise de Complexidade

**Score**: {score}/10.0 {cor}
**Nível**: {nivel} - {descricao}

### Métricas Detalhadas:
- **Linhas totais**: {complexidade.get('total_linhas', 0)}
- **Densidade de código**: {complexidade.get('densidade_codigo', 0)*100:.1f}%
- **Funções identificadas**: {complexidade.get('funcoes', 0)}
- **Classes identificadas**: {complexidade.get('classes', 0)}
- **Razão funções/classe**: {complexidade.get('funcoes_por_classe', 0):.1f}
"""
        
        return conteudo


# Interface simplificada para uso externo
class GUIGONucleo:
    """Interface simplificada do núcleo G.U.I.G.O"""
    
    def __init__(self):
        self.gerador = GeradorDocumentacaoReal()
        console.print("✅ Núcleo G.U.I.G.O inicializado com sucesso!", style="green")
    
    def documentar_arquivo(self, caminho_arquivo: str, diretorio_saida: str = None) -> Dict[str, Any]:
        """Documenta um arquivo individual"""
        return self.gerador.gerar_documentacao_rica(caminho_arquivo, diretorio_saida)
    
    def documentar_projeto(self, diretorio_projeto: str, diretorio_saida: str = None) -> Dict[str, Any]:
        """Documenta todos os arquivos Python em um diretório"""
        try:
            diretorio = Path(diretorio_projeto)
            if not diretorio.exists():
                return {"sucesso": False, "erro": f"Diretório não existe: {diretorio_projeto}"}
            
            if diretorio_saida is None:
                diretorio_saida = "./auto_doc/outputs"
            
            resultados = []
            arquivos_python = list(diretorio.rglob("*.py"))
            
            console.print(f"📁 Encontrados {len(arquivos_python)} arquivos Python", style="blue")
            
            for i, arquivo in enumerate(arquivos_python[:50]):  # Limitar a 50 arquivos
                console.print(f"  [{i+1}/{len(arquivos_python[:50])}] Processando: {arquivo.name}")
                
                resultado = self.documentar_arquivo(str(arquivo), diretorio_saida)
                resultados.append(resultado)
            
            # Gerar relatório consolidado
            sucessos = [r for r in resultados if r.get("sucesso")]
            
            return {
                "sucesso": len(sucessos) > 0,
                "total_arquivos": len(arquivos_python),
                "arquivos_processados": len(resultados),
                "documentos_gerados": len(sucessos),
                "resultados": resultados[:10]  # Retornar apenas os 10 primeiros
            }
            
        except Exception as e:
            return {"sucesso": False, "erro": str(e)}


# Teste rápido
if __name__ == "__main__":
    # Teste com um arquivo de exemplo
    nucleo = GUIGONucleo()
    
    # Testar com o próprio arquivo
    resultado = nucleo.documentar_arquivo(__file__)
    
    if resultado.get("sucesso"):
        console.print(f"✅ Documentação gerada: {resultado['arquivo_documentacao']}", style="green")
        console.print(f"📊 Análise salva: {resultado['arquivo_analise']}", style="blue")
    else:
        console.print(f"❌ Erro: {resultado.get('erro')}", style="red")