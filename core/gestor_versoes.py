#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🗂️ GESTOR DE VERSÕES E SAÍDAS UNIFICADO
=====================================
Gerenciamento de versões de análises, documentações e histórico
"""

from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
import json
import shutil
import hashlib
from rich.console import Console

console = Console()

class GestorVersoes:
    """Gestor unificado de versões de análises e documentações"""
    
    def __init__(self, base_dir: str = "./auto_doc/versoes"):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.analises_dir = self.base_dir / "analises"
        self.documentos_dir = self.base_dir / "documentos"
        self.historico_dir = self.base_dir / "historico"
        
        # Criar diretórios
        for dir_path in [self.analises_dir, self.documentos_dir, self.historico_dir]:
            dir_path.mkdir(exist_ok=True)
        
        self.max_versoes = 3
        console.print(f"✅ Gestor de versões iniciado em: {self.base_dir}", style="green")
    
    def salvar_analise(self, analise_data: Dict, modulo_nome: str, tipo_analise: str) -> str:
        """Salva análise versionada"""
        try:
            # Criar identificador único para a análise
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            hash_content = self._gerar_hash(analise_data)
            versao_id = f"{modulo_nome}_{tipo_analise}_{timestamp}_{hash_content[:8]}"
            
            # Diretório específico para o módulo
            modulo_dir = self.analises_dir / modulo_nome
            modulo_dir.mkdir(exist_ok=True)
            
            # Salvar análise atual
            analise_file = modulo_dir / f"{versao_id}.json"
            with open(analise_file, 'w', encoding='utf-8') as f:
                json.dump(analise_data, f, indent=2, ensure_ascii=False)
            
            # Manter apenas as últimas 3 versões
            self._manter_versoes(modulo_dir, "json")
            
            console.print(f"💾 Análise salva: {versao_id}", style="blue")
            return str(analise_file)
            
        except Exception as e:
            console.print(f"❌ Erro ao salvar análise: {e}", style="red")
            return ""
    
    def salvar_documentacao(self, doc_content: str, projeto_path: str, 
                          doc_nome: str = None) -> str:
        """Salva documentação versionada"""
        try:
            projeto_nome = Path(projeto_path).name
            if not doc_nome:
                doc_nome = f"doc_{projeto_nome}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            # Diretório específico para o projeto
            projeto_dir = self.documentos_dir / projeto_nome
            projeto_dir.mkdir(exist_ok=True)
            
            # Salvar documentação atual (substituir última versão)
            doc_file = projeto_dir / f"{doc_nome}.md"
            with open(doc_file, 'w', encoding='utf-8') as f:
                f.write(doc_content)
            
            console.print(f"📄 Documentação salva: {doc_file}", style="blue")
            return str(doc_file)
            
        except Exception as e:
            console.print(f"❌ Erro ao salvar documentação: {e}", style="red")
            return ""
    
    def salvar_relatorio(self, relatorio_content: str, tipo_relatorio: str) -> str:
        """Salva relatório técnico"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            relatorio_nome = f"relatorio_{tipo_relatorio}_{timestamp}"
            relatorio_file = self.historico_dir / f"{relatorio_nome}.md"
            
            with open(relatorio_file, 'w', encoding='utf-8') as f:
                f.write(relatorio_content)
            
            console.print(f"📋 Relatório salvo: {relatorio_file}", style="blue")
            return str(relatorio_file)
            
        except Exception as e:
            console.print(f"❌ Erro ao salvar relatório: {e}", style="red")
            return ""
    
    def obter_historico_analises(self, modulo_nome: str) -> List[Dict]:
        """Obtém histórico de análises de um módulo"""
        modulo_dir = self.analises_dir / modulo_nome
        if not modulo_dir.exists():
            return []
        
        analises = []
        for arquivo in sorted(modulo_dir.glob("*.json"), reverse=True):
            try:
                with open(arquivo, 'r', encoding='utf-8') as f:
                    dados = json.load(f)
                dados['arquivo'] = str(arquivo)
                dados['timestamp_arquivo'] = arquivo.stat().st_mtime
                analises.append(dados)
            except Exception as e:
                console.print(f"⚠️ Erro ao ler análise {arquivo}: {e}", style="yellow")
        
        return analises[:self.max_versoes]
    
    def obter_ultima_analise(self, modulo_nome: str) -> Optional[Dict]:
        """Obtém a última análise de um módulo"""
        historico = self.obter_historico_analises(modulo_nome)
        return historico[0] if historico else None
    
    def obter_documentacao_projeto(self, projeto_nome: str) -> Optional[str]:
        """Obtém documentação mais recente de um projeto"""
        projeto_dir = self.documentos_dir / projeto_nome
        if not projeto_dir.exists():
            return None
        
        # Procurar documentos mais recentes
        docs = list(projeto_dir.glob("*.md"))
        if not docs:
            return None
        
        # Ordenar por data de modificação
        docs.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        ultimo_doc = docs[0]
        
        try:
            with open(ultimo_doc, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            console.print(f"❌ Erro ao ler documentação: {e}", style="red")
            return None
    
    def comparar_versoes(self, modulo_nome: str) -> Dict:
        """Compara versões de análises"""
        historico = self.obter_historico_analises(modulo_nome)
        if len(historico) < 2:
            return {"erro": "Necessário pelo menos 2 versões para comparação"}
        
        versao_atual = historico[0]
        versao_anterior = historico[1]
        
        comparacao = {
            "modulo": modulo_nome,
            "timestamp_comparacao": datetime.now().isoformat(),
            "versao_atual": {
                "timestamp": versao_atual.get('timestamp', 'N/A'),
                "problemas": len(versao_atual.get('problemas', [])),
                "saude": versao_atual.get('saude', 'N/A')
            },
            "versao_anterior": {
                "timestamp": versao_anterior.get('timestamp', 'N/A'),
                "problemas": len(versao_anterior.get('problemas', [])),
                "saude": versao_anterior.get('saude', 'N/A')
            },
            "diferencas": {
                "problemas_delta": len(versao_atual.get('problemas', [])) - len(versao_anterior.get('problemas', [])),
                "saude_delta": self._calcular_delta_saude(versao_atual, versao_anterior)
            }
        }
        
        return comparacao
    
    def _manter_versoes(self, diretorio: Path, extensao: str):
        """Mantém apenas as últimas N versões"""
        arquivos = list(diretorio.glob(f"*.{extensao}"))
        if len(arquivos) <= self.max_versoes:
            return
        
        # Ordenar por data de modificação (mais antigos primeiro)
        arquivos.sort(key=lambda x: x.stat().st_mtime)
        
        # Remover arquivos mais antigos
        arquivos_para_remover = arquivos[:-(self.max_versoes)]
        for arquivo in arquivos_para_remover:
            try:
                arquivo.unlink()
                console.print(f"🗑️ Versão antiga removida: {arquivo}", style="yellow")
            except Exception as e:
                console.print(f"⚠️ Erro ao remover {arquivo}: {e}", style="yellow")
    
    def _gerar_hash(self, dados: Any) -> str:
        """Gera hash de conteúdo para identificação única"""
        conteudo_str = json.dumps(dados, sort_keys=True, ensure_ascii=False)
        return hashlib.md5(conteudo_str.encode('utf-8')).hexdigest()
    
    def _calcular_delta_saude(self, atual: Dict, anterior: Dict) -> str:
        """Calcula diferença de saúde entre versões"""
        try:
            saude_atual = atual.get('saude', 0)
            saude_anterior = anterior.get('saude', 0)
            
            if isinstance(saude_atual, str):
                saude_atual = int(saude_atual.split('/')[0]) if '/' in saude_atual else 0
            if isinstance(saude_anterior, str):
                saude_anterior = int(saude_anterior.split('/')[0]) if '/' in saude_anterior else 0
            
            delta = saude_atual - saude_anterior
            return f"+{delta}" if delta > 0 else str(delta)
        except:
            return "N/A"
    
    def obter_status_gestor(self) -> Dict:
        """Obtém status do gestor de versões"""
        return {
            "base_dir": str(self.base_dir),
            "total_modulos_analisados": len(list(self.analises_dir.iterdir())) if self.analises_dir.exists() else 0,
            "total_projetos_documentados": len(list(self.documentos_dir.iterdir())) if self.documentos_dir.exists() else 0,
            "total_relatorios": len(list(self.historico_dir.glob("*.md"))) if self.historico_dir.exists() else 0,
            "max_versoes": self.max_versoes
        }
    
    def limpar_historico_antigo(self, dias: int = 30):
        """Limpa histórico antigo (opcional)"""
        from datetime import timedelta
        
        limite_tempo = datetime.now() - timedelta(days=dias)
        arquivos_removidos = 0
        
        for categoria_dir in [self.analises_dir, self.documentos_dir, self.historico_dir]:
            if categoria_dir.exists():
                for arquivo in categoria_dir.rglob("*"):
                    if arquivo.is_file():
                        mtime = datetime.fromtimestamp(arquivo.stat().st_mtime)
                        if mtime < limite_tempo:
                            try:
                                arquivo.unlink()
                                arquivos_removidos += 1
                            except Exception as e:
                                console.print(f"⚠️ Erro ao remover {arquivo}: {e}", style="yellow")
        
        console.print(f"🧹 Histórico antigo limpo: {arquivos_removidos} arquivos removidos", style="yellow")
        return arquivos_removidos

# Integrador do gestor com o sistema unificado
class IntegradorGestor:
    """Integra gestor de versões com sistema unificado"""
    
    def __init__(self, sistema_unificado):
        self.sistema = sistema_unificado
        self.gestor = GestorVersoes()
        
        # Registrar callbacks para salvar automaticamente
        self._configurar_callbacks()
    
    def _configurar_callbacks(self):
        """Configura callbacks para salvar análises automaticamente"""
        # Este método pode ser expandido para integração mais profunda
        pass
    
    def analisar_e_versionar(self, caminho: str, modo: str = "auditoria", 
                           tipo_entidade: str = "arquivo") -> Dict:
        """Analisa e versiona automaticamente"""
        try:
            # Realizar análise
            if tipo_entidade == "arquivo":
                resultado = self.sistema.analisar_arquivo(caminho, modo)
                nome_entidade = Path(caminho).stem
            else:
                resultado = self.sistema.analisar_projeto(caminho, modo)
                nome_entidade = Path(caminho).name
            
            # Salvar análise versionada
            if "erro" not in resultado:
                tipo_analise = "auditoria" if modo == "auditoria" else "documentacao"
                arquivo_salvo = self.gestor.salvar_analise(resultado, nome_entidade, tipo_analise)
                
                resultado['versao_salva'] = arquivo_salvo
                console.print(f"✅ Análise versionada salva: {arquivo_salvo}", style="green")
            else:
                console.print(f"❌ Erro na análise: {resultado.get('erro')}", style="red")
            
            return resultado
            
        except Exception as e:
            console.print(f"❌ Erro na análise versionada: {e}", style="red")
            return {"erro": str(e)}
    
    def documentar_e_versionar(self, caminho: str, output_dir: str = None) -> str:
        """Documenta e versiona automaticamente"""
        try:
            # Gerar documentação
            from core.sistema_unificado import DocumentProcessorEnhanced
            processor = DocumentProcessorEnhanced()
            
            sucesso = processor.process_file_enhanced(caminho, output_dir)
            
            if sucesso:
                # Ler conteúdo gerado para salvar no gestor
                projeto_nome = Path(caminho).name
                doc_content = self._ler_documento_gerado(caminho, output_dir)
                
                if doc_content:
                    arquivo_salvo = self.gestor.salvar_documentacao(doc_content, caminho)
                    console.print(f"✅ Documentação versionada salva: {arquivo_salvo}", style="green")
                    return arquivo_salvo
                else:
                    console.print("⚠️ Documento gerado não encontrado para versionar", style="yellow")
                    return ""
            else:
                console.print("❌ Falha na geração de documentação", style="red")
                return ""
                
        except Exception as e:
            console.print(f"❌ Erro na documentação versionada: {e}", style="red")
            return ""
    
    def _ler_documento_gerado(self, caminho: str, output_dir: str = None) -> Optional[str]:
        """Lê conteúdo do documento gerado"""
        try:
            # Tentar ler do diretório de saída padrão
            if not output_dir:
                output_dir = "./auto_doc/outputs"
            
            doc_nome = f"doc_{Path(caminho).stem}.md"
            doc_path = Path(output_dir) / doc_nome
            
            if doc_path.exists():
                with open(doc_path, 'r', encoding='utf-8') as f:
                    return f.read()
            return None
        except:
            return None
    
    def gerar_relatorio_versionado(self, analise_resultado: Dict, tipo_analise: str) -> str:
        """Gera e versiona relatório técnico"""
        try:
            # Gerar relatório via chat
            relatorio = self.sistema.gerar_relatorio_consultor(analise_resultado, tipo_analise)
            
            # Salvar relatório versionado
            arquivo_salvo = self.gestor.salvar_relatorio(relatorio, tipo_analise)
            
            return arquivo_salvo
        except Exception as e:
            console.print(f"❌ Erro ao gerar relatório versionado: {e}", style="red")
            return ""
    
    def obter_historico_modulo(self, modulo_nome: str) -> List[Dict]:
        """Obtém histórico completo de um módulo"""
        return self.gestor.obter_historico_analises(modulo_nome)
    
    def comparar_evolucao_modulo(self, modulo_nome: str) -> Dict:
        """Compara evolução de um módulo ao longo do tempo"""
        return self.gestor.comparar_versoes(modulo_nome)
    
    def obter_status_gestor(self) -> Dict:
        """Obtém status do gestor"""
        return self.gestor.obter_status_gestor()

# Interface CLI para o gestor de versões
class InterfaceGestorCLI:
    """Interface CLI para o gestor de versões"""
    
    def __init__(self):
        from core.sistema_unificado import SistemaUnificado
        self.sistema = SistemaUnificado()
        self.integrador = IntegradorGestor(self.sistema)
        self.gestor = self.integrador.gestor
        
        self.comandos = {
            '1': ('🔍 Analisar e Versionar', self.analisar_versionar),
            '2': ('📄 Documentar e Versionar', self.documentar_versionar),
            '3': ('📊 Histórico de Módulo', self.historico_modulo),
            '4': ('📈 Comparar Versões', self.comparar_versoes),
            '5': ('📋 Status do Gestor', self.status_gestor),
            '6': ('🗑️ Limpar Histórico Antigo', self.limpar_historico),
            '0': ('🚪 Sair', self.sair)
        }
    
    def mostrar_menu(self):
        """Mostra menu principal"""
        console.print("\n" + "="*70, style="bold white")
        console.print("🗂️ GESTOR DE VERSÕES E SAÍDAS UNIFICADO", style="bold yellow")
        console.print("💾 Versionamento automático de análises e documentações", style="bold blue")
        console.print("="*70, style="bold white")
        console.print("Comandos disponíveis:", style="bold green")
        for key, (descricao, _) in self.comandos.items():
            console.print(f"  {key}. {descricao}", style="cyan")
        console.print("="*70, style="bold white")
    
    def obter_input(self, prompt):
        """Obtém input do usuário"""
        try:
            return input(prompt).strip()
        except KeyboardInterrupt:
            console.print("\n⚠️ Operação cancelada", style="yellow")
            return None
        except EOFError:
            console.print("\n⚠️ Entrada inválida", style="red")
            return None
    
    def analisar_versionar(self):
        """Analisa e versiona automaticamente"""
        caminho = self.obter_input("📄 Caminho para analisar: ")
        if not caminho:
            return
        
        tipo = self.obter_input("📁 Tipo (arquivo/projeto) [arquivo]: ") or "arquivo"
        modo = self.obter_input("🔧 Modo (auditoria/documentacao/completo) [auditoria]: ") or "auditoria"
        
        resultado = self.integrador.analisar_e_versionar(caminho, modo, tipo)
        
        if "erro" not in resultado:
            console.print("✅ Análise e versionamento concluídos!", style="green")
            console.print(f"💾 Arquivo salvo: {resultado.get('versao_salva', 'N/A')}", style="blue")
        else:
            console.print(f"❌ {resultado.get('erro')}", style="red")
    
    def documentar_versionar(self):
        """Documenta e versiona automaticamente"""
        caminho = self.obter_input("📁 Caminho para documentar: ")
        if not caminho:
            return
        
        arquivo_salvo = self.integrador.documentar_e_versionar(caminho)
        
        if arquivo_salvo:
            console.print(f"✅ Documentação versionada salva: {arquivo_salvo}", style="green")
        else:
            console.print("❌ Falha no versionamento da documentação", style="red")
    
    def historico_modulo(self):
        """Mostra histórico de um módulo"""
        modulo = self.obter_input("📝 Nome do módulo: ")
        if not modulo:
            return
        
        historico = self.integrador.obter_historico_modulo(modulo)
        
        if historico:
            console.print(f"\n📊 HISTÓRICO DO MÓDULO: {modulo}", style="bold blue")
            for i, analise in enumerate(historico[:3]):  # Mostrar últimas 3
                console.print(f"\n🔍 Versão {i+1}:", style="cyan")
                console.print(f"  Arquivo: {analise.get('arquivo', 'N/A')}")
                console.print(f"  Timestamp: {analise.get('timestamp', 'N/A')}")
                console.print(f"  Problemas: {len(analise.get('problemas', []))}")
                if 'saude' in analise:
                    console.print(f"  Saúde: {analise['saude']}")
        else:
            console.print(f"❌ Nenhum histórico encontrado para: {modulo}", style="red")
    
    def comparar_versoes(self):
        """Compara versões de um módulo"""
        modulo = self.obter_input("📝 Nome do módulo: ")
        if not modulo:
            return
        
        comparacao = self.integrador.comparar_evolucao_modulo(modulo)
        
        if "erro" in comparacao:
            console.print(f"❌ {comparacao['erro']}", style="red")
        else:
            console.print(f"\n📈 COMPARAÇÃO DE VERSÕES: {modulo}", style="bold blue")
            console.print(json.dumps(comparacao, indent=2, ensure_ascii=False), style="white")
    
    def status_gestor(self):
        """Mostra status do gestor"""
        status = self.integrador.obter_status_gestor()
        console.print("\n📊 STATUS DO GESTOR:", style="bold blue")
        console.print(json.dumps(status, indent=2, ensure_ascii=False), style="white")
    
    def limpar_historico(self):
        """Limpa histórico antigo"""
        dias_str = self.obter_input("📅 Dias para manter (padrão: 30): ")
        dias = int(dias_str) if dias_str.isdigit() else 30
        
        removidos = self.gestor.limpar_historico_antigo(dias)
        console.print(f"✅ {removidos} arquivos antigos removidos", style="green")
    
    def sair(self):
        """Sai do programa"""
        console.print("👋 Gestor de versões encerrado!", style="bold yellow")
        return False
    
    def executar_comando(self, opcao):
        """Executa comando selecionado"""
        if opcao in self.comandos:
            _, funcao = self.comandos[opcao]
            try:
                resultado = funcao()
                if resultado is False:
                    return False
            except Exception as e:
                console.print(f"❌ Erro ao executar comando: {e}", style="red")
        else:
            console.print("❌ Opção inválida!", style="red")
        return True
    
    def main_loop(self):
        """Loop principal da interface"""
        console.print("🎯 Bem-vindo ao GESTOR DE VERSÕES E SAÍDAS UNIFICADO!", style="bold yellow")
        console.print("💡 Versionamento automático de análises e documentações", style="cyan")
        
        while True:
            self.mostrar_menu()
            opcao = self.obter_input("Escolha uma opção: ")
            
            if opcao is None:
                if self.sair() is False:
                    break
                continue
            
            if not self.executar_comando(opcao):
                break
            
            import time
            time.sleep(1)

def main():
    """Ponto de entrada principal"""
    try:
        interface = InterfaceGestorCLI()
        interface.main_loop()
    except KeyboardInterrupt:
        console.print("\n\n👋 Saindo do GESTOR DE VERSÕES...", style="bold yellow")
    except Exception as e:
        console.print(f"\n❌ Erro inesperado: {e}", style="red")

if __name__ == "__main__":
    main()