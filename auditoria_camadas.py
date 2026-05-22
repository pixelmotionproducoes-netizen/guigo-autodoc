#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔍 AUDITORIA EM CAMADAS - SISTEMA G.U.I.G.O
==========================================
Diagnóstico avançado em múltiplas camadas:
1. Sistema operacional
2. Dependências Python
3. Serviços externos (Ollama)
4. Estrutura de arquivos
5. Estado da aplicação
6. Conectividade de rede
"""

import os
import sys
import json
import time
import socket
import platform
import subprocess
from pathlib import Path
from datetime import datetime
import psutil
import requests
import importlib.util

class AuditoriaCamadas:
    """Auditoria sofisticada em camadas do sistema"""
    
    def __init__(self):
        self.resultados = {}
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.relatorio_path = Path(f"auditoria_camadas_{self.timestamp}.json")
        
    def executar_auditoria_completa(self):
        """Executar todas as camadas de auditoria"""
        print("\n" + "="*80)
        print("🔍 AUDITORIA EM CAMADAS - SISTEMA G.U.I.G.O")
        print("="*80)
        
        # Camada 1: Sistema Operacional
        print("\n📋 CAMADA 1: SISTEMA OPERACIONAL")
        print("-"*40)
        self.resultados['sistema_operacional'] = self.auditar_sistema_operacional()
        
        # Camada 2: Dependências Python
        print("\n📋 CAMADA 2: DEPENDÊNCIAS PYTHON")
        print("-"*40)
        self.resultados['dependencias'] = self.auditar_dependencias()
        
        # Camada 3: Serviços Externos
        print("\n📋 CAMADA 3: SERVIÇOS EXTERNOS")
        print("-"*40)
        self.resultados['servicos_externos'] = self.auditar_servicos_externos()
        
        # Camada 4: Estrutura de Arquivos
        print("\n📋 CAMADA 4: ESTRUTURA DE ARQUIVOS")
        print("-"*40)
        self.resultados['estrutura_arquivos'] = self.auditar_estrutura_arquivos()
        
        # Camada 5: Estado da Aplicação
        print("\n📋 CAMADA 5: ESTADO DA APLICAÇÃO")
        print("-"*40)
        self.resultados['estado_aplicacao'] = self.auditar_estado_aplicacao()
        
        # Camada 6: Conectividade de Rede
        print("\n📋 CAMADA 6: CONECTIVIDADE DE REDE")
        print("-"*40)
        self.resultados['conectividade'] = self.auditar_conectividade()
        
        # Camada 7: Performance do Sistema
        print("\n📋 CAMADA 7: PERFORMANCE DO SISTEMA")
        print("-"*40)
        self.resultados['performance'] = self.auditar_performance()
        
        # Salvar resultados
        self.salvar_resultados()
        
        # Gerar diagnóstico
        self.gerar_diagnostico()
        
    def auditar_sistema_operacional(self):
        """Auditar sistema operacional e recursos"""
        resultado = {
            'sistema': platform.system(),
            'versao': platform.version(),
            'arquitetura': platform.architecture()[0],
            'processador': platform.processor(),
            'memoria_total_gb': round(psutil.virtual_memory().total / (1024**3), 2),
            'memoria_disponivel_gb': round(psutil.virtual_memory().available / (1024**3), 2),
            'uso_cpu_percent': psutil.cpu_percent(interval=1),
            'disco_livre_gb': round(psutil.disk_usage('/').free / (1024**3), 2),
            'python_version': sys.version,
            'diretorio_atual': str(Path.cwd())
        }
        
        # Exibir resultados
        for chave, valor in resultado.items():
            print(f"  ✅ {chave}: {valor}")
            
        return resultado
    
    def auditar_dependencias(self):
        """Auditar dependências Python essenciais"""
        dependencias = {
            'flask': ('Flask', '>=2.0.0'),
            'watchdog': ('watchdog', '>=3.0.0'),
            'ollama': ('ollama', '>=0.1.0'),
            'psutil': ('psutil', '>=5.9.0'),
            'requests': ('requests', '>=2.28.0'),
            'colorama': ('colorama', '>=0.4.6'),
            'jinja2': ('Jinja2', '>=3.1.0'),
            'markdown': ('markdown', '>=3.4.0')
        }
        
        resultado = {}
        for nome, (modulo, versao) in dependencias.items():
            try:
                spec = importlib.util.find_spec(nome)
                if spec:
                    versao_instalada = self.get_version(nome)
                    resultado[nome] = {
                        'status': '✅ INSTALADO',
                        'versao': versao_instalada,
                        'satisfaz': True
                    }
                    print(f"  ✅ {modulo}: {versao_instalada}")
                else:
                    resultado[nome] = {
                        'status': '❌ NÃO INSTALADO',
                        'versao': None,
                        'satisfaz': False
                    }
                    print(f"  ❌ {modulo}: AUSENTE")
            except Exception as e:
                resultado[nome] = {
                    'status': f'⚠️ ERRO: {str(e)}',
                    'versao': None,
                    'satisfaz': False
                }
                print(f"  ⚠️ {modulo}: ERRO - {e}")
                
        return resultado
    
    def get_version(self, package_name):
        """Obter versão do pacote"""
        try:
            import importlib.metadata
            return importlib.metadata.version(package_name)
        except:
            try:
                import pkg_resources
                return pkg_resources.get_distribution(package_name).version
            except:
                return "Desconhecida"
    
    def auditar_servicos_externos(self):
        """Auditar serviços externos (Ollama, API endpoints)"""
        resultado = {}
        
        # Ollama
        print("\n  🔍 Verificando Ollama...")
        ollama_status = self.testar_ollama()
        resultado['ollama'] = ollama_status
        print(f"    {'✅' if ollama_status['disponivel'] else '❌'} Ollama: {ollama_status['mensagem']}")
        
        # Servidor G.U.I.G.O
        print("\n  🔍 Verificando servidor G.U.I.G.O...")
        server_status = self.testar_servidor_guigo()
        resultado['servidor_guigo'] = server_status
        print(f"    {'✅' if server_status['ativo'] else '❌'} Servidor: {server_status['mensagem']}")
        
        return resultado
    
    def testar_ollama(self):
        """Testar conexão com Ollama"""
        try:
            # Tentativa via subprocess
            result = subprocess.run(['ollama', '--version'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                return {
                    'disponivel': True,
                    'versao': result.stdout.strip(),
                    'mensagem': 'Ollama disponível'
                }
        except FileNotFoundError:
            pass
            
        # Tentativa via socket
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(2)
            result = sock.connect_ex(('localhost', 11434))
            sock.close()
            
            if result == 0:
                return {
                    'disponivel': True,
                    'versao': 'Desconhecida (socket aberto)',
                    'mensagem': 'Porta 11434 aberta'
                }
        except:
            pass
            
        return {
            'disponivel': False,
            'versao': None,
            'mensagem': 'Ollama não encontrado'
        }
    
    def testar_servidor_guigo(self):
        """Testar servidor G.U.I.G.O"""
        urls = [
            'http://localhost:5000',
            'http://127.0.0.1:5000',
            'http://localhost:8080'
        ]
        
        for url in urls:
            try:
                response = requests.get(f"{url}/api/health", timeout=3)
                if response.status_code == 200:
                    return {
                        'ativo': True,
                        'url': url,
                        'mensagem': f'Servidor ativo em {url}'
                    }
            except:
                continue
                
        return {
            'ativo': False,
            'url': None,
            'mensagem': 'Servidor não encontrado'
        }
    
    def auditar_estrutura_arquivos(self):
        """Auditar estrutura de arquivos do projeto"""
        estrutura_esperada = [
            '.',
            'web_gui.go.py',
            'test_guigo.py',
            'auto_doc/',
            'auto_doc/outputs/',
            'auto_doc/knowledge_base/',
            'core/',
            'core/auto_doc_system_enhanced.py'
        ]
        
        resultado = {}
        for caminho in estrutura_esperada:
            path = Path(caminho)
            if path.exists():
                if path.is_dir():
                    # Verificar permissões de diretório
                    try:
                        test_file = path / '.test_audit'
                        test_file.write_text('test')
                        test_file.unlink()
                        permissao = '✅ Leitura/Escrita'
                    except:
                        permissao = '⚠️ Somente Leitura'
                    
                    resultado[str(path)] = {
                        'existe': True,
                        'tipo': 'diretorio',
                        'permissao': permissao
                    }
                    print(f"  ✅ {path}/ - {permissao}")
                else:
                    resultado[str(path)] = {
                        'existe': True,
                        'tipo': 'arquivo',
                        'tamanho_kb': round(path.stat().st_size / 1024, 2),
                        'permissao': '✅ OK'
                    }
                    print(f"  ✅ {path} - {round(path.stat().st_size / 1024, 2)} KB")
            else:
                resultado[str(path)] = {
                    'existe': False,
                    'tipo': 'ausente',
                    'permissao': '❌ Não encontrado'
                }
                print(f"  ❌ {path} - AUSENTE")
                
        return resultado
    
    def auditar_estado_aplicacao(self):
        """Auditar estado da aplicação Flask"""
        resultado = {}
        
        # Verificar se web_gui.go.py é executável
        print("\n  🔍 Analisando web_gui.go.py...")
        try:
            with open('web_gui.go.py', 'r', encoding='utf-8') as f:
                content = f.read()
                
            # Verificar importações críticas
            imports_criticos = [
                'from flask import',
                'class GUISGOState',
                'app = Flask(__name__)'
            ]
            
            imports_status = {}
            for imp in imports_criticos:
                if imp in content:
                    imports_status[imp] = '✅ Presente'
                else:
                    imports_status[imp] = '❌ Ausente'
                    
            resultado['imports_criticos'] = imports_status
            
            for imp, status in imports_status.items():
                print(f"    {status.split()[0]} {imp}")
                
        except Exception as e:
            resultado['erro_leitura'] = str(e)
            print(f"    ❌ Erro ao ler arquivo: {e}")
            
        # Verificar logs recentes
        print("\n  🔍 Analisando logs do sistema...")
        logs = self.analisar_logs_recentes()
        resultado['logs'] = logs
        print(f"    📊 {logs.get('quantidade_erros', 0)} erros encontrados nos últimos logs")
        
        return resultado
    
    def analisar_logs_recentes(self):
        """Analisar logs recentes do sistema"""
        log_files = [
            'scanner_universal.log',
            'guigo_autodoc.log',
            'server.log'
        ]
        
        logs_analisados = []
        erros_encontrados = []
        
        for log_file in log_files:
            if Path(log_file).exists():
                try:
                    with open(log_file, 'r', encoding='utf-8') as f:
                        lines = f.readlines()[-50:]  # Últimas 50 linhas
                        
                    for line in lines:
                        if 'ERROR' in line or 'Erro' in line or '❌' in line:
                            erros_encontrados.append(line.strip())
                            
                    logs_analisados.append({
                        'arquivo': log_file,
                        'linhas_analisadas': len(lines),
                        'erros_encontrados': len([l for l in lines if 'ERROR' in l or 'Erro' in l])
                    })
                except Exception as e:
                    print(f"    ⚠️ Erro ao ler {log_file}: {e}")
                    
        return {
            'arquivos_analisados': len(logs_analisados),
            'quantidade_erros': len(erros_encontrados),
            'ultimos_erros': erros_encontrados[-5:] if erros_encontrados else [],
            'detalhes': logs_analisados
        }
    
    def auditar_conectividade(self):
        """Auditar conectividade de rede"""
        print("\n  🔍 Testando conectividade...")
        
        testes = [
            ('localhost:5000', 'localhost', 5000),
            ('127.0.0.1:5000', '127.0.0.1', 5000),
            ('Google DNS', '8.8.8.8', 53),
            ('Internet', 'google.com', 80)
        ]
        
        resultado = {}
        for nome, host, port in testes:
            status = self.testar_porta(host, port, nome)
            resultado[nome] = status
            
            if status['acessivel']:
                print(f"    ✅ {nome}: Acessível ({status['tempo_ms']}ms)")
            else:
                print(f"    ❌ {nome}: Inacessível - {status['erro']}")
                
        return resultado
    
    def testar_porta(self, host, port, nome):
        """Testar conectividade a uma porta"""
        try:
            start_time = time.time()
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3)
            result = sock.connect_ex((host, port))
            tempo_ms = round((time.time() - start_time) * 1000, 2)
            sock.close()
            
            if result == 0:
                return {
                    'acessivel': True,
                    'tempo_ms': tempo_ms,
                    'erro': None
                }
            else:
                return {
                    'acessivel': False,
                    'tempo_ms': None,
                    'erro': f'Porta {port} fechada'
                }
        except socket.gaierror:
            return {
                'acessivel': False,
                'tempo_ms': None,
                'erro': 'Resolução de nome falhou'
            }
        except socket.timeout:
            return {
                'acessivel': False,
                'tempo_ms': None,
                'erro': 'Timeout'
            }
        except Exception as e:
            return {
                'acessivel': False,
                'tempo_ms': None,
                'erro': str(e)
            }
    
    def auditar_performance(self):
        """Auditar performance do sistema"""
        print("\n  🔍 Medindo performance...")
        
        # Teste de velocidade de disco
        start_time = time.time()
        try:
            test_file = Path('.performance_test')
            with open(test_file, 'w') as f:
                f.write('x' * 1000000)  # 1MB
            write_time = time.time() - start_time
            
            start_time = time.time()
            with open(test_file, 'r') as f:
                f.read()
            read_time = time.time() - start_time
            
            test_file.unlink()
            
            disk_speed = {
                'escrita_mb_s': round(1 / write_time, 2),
                'leitura_mb_s': round(1 / read_time, 2)
            }
            print(f"    💾 Disco: Escrita {disk_speed['escrita_mb_s']} MB/s, Leitura {disk_speed['leitura_mb_s']} MB/s")
        except Exception as e:
            disk_speed = {'erro': str(e)}
            print(f"    ⚠️ Teste de disco falhou: {e}")
        
        # Uso de memória
        memory = psutil.virtual_memory()
        memory_info = {
            'total_gb': round(memory.total / (1024**3), 2),
            'disponivel_gb': round(memory.available / (1024**3), 2),
            'uso_percent': memory.percent
        }
        print(f"    🧠 Memória: {memory_info['disponivel_gb']} GB disponíveis ({memory_info['uso_percent']}% usado)")
        
        return {
            'disco': disk_speed,
            'memoria': memory_info,
            'cpu_cores': psutil.cpu_count(),
            'cpu_uso': psutil.cpu_percent(interval=1)
        }
    
    def salvar_resultados(self):
        """Salvar resultados da auditoria"""
        dados = {
            'timestamp': self.timestamp,
            'resultados': self.resultados,
            'resumo': self.gerar_resumo()
        }
        
        with open(self.relatorio_path, 'w', encoding='utf-8') as f:
            json.dump(dados, f, indent=2, ensure_ascii=False)
            
        print(f"\n📊 Relatório salvo em: {self.relatorio_path}")
    
    def gerar_resumo(self):
        """Gerar resumo executivo"""
        resumo = {
            'status_geral': '⚠️ VERIFICAR',
            'problemas_criticos': [],
            'recomendacoes': [],
            'pontos_fortes': []
        }
        
        # Analisar cada camada
        # 1. Sistema Operacional
        so = self.resultados['sistema_operacional']
        if so['memoria_disponivel_gb'] < 1:
            resumo['problemas_criticos'].append('Memória RAM insuficiente (< 1GB disponível)')
        if so['disco_livre_gb'] < 5:
            resumo['problemas_criticos'].append('Espaço em disco insuficiente (< 5GB)')
            
        # 2. Dependências
        deps = self.resultados['dependencias']
        faltando = [k for k, v in deps.items() if not v['satisfaz']]
        if faltando:
            resumo['problemas_criticos'].append(f'Dependências faltando: {", ".join(faltando)}')
            
        # 3. Serviços
        serv = self.resultados['servicos_externos']
        if not serv['servidor_guigo']['ativo']:
            resumo['problemas_criticos'].append('Servidor G.U.I.G.O não está ativo')
            
        # 4. Pontos fortes
        if so['python_version']:
            resumo['pontos_fortes'].append(f'Python {so["python_version"].split()[0]} instalado')
        if deps.get('flask', {}).get('satisfaz'):
            resumo['pontos_fortes'].append('Flask disponível')
            
        # Determinar status geral
        if not resumo['problemas_criticos']:
            resumo['status_geral'] = '✅ ESTÁVEL'
        elif len(resumo['problemas_criticos']) <= 2:
            resumo['status_geral'] = '⚠️ ATENÇÃO NECESSÁRIA'
        else:
            resumo['status_geral'] = '❌ CRÍTICO'
            
        # Recomendações
        if not serv['ollama']['disponivel']:
            resumo['recomendacoes'].append('Instalar e configurar Ollama para funcionalidades completas')
        if so['memoria_disponivel_gb'] < 2:
            resumo['recomendacoes'].append('Considerar adicionar mais memória RAM')
            
        return resumo
    
    def gerar_diagnostico(self):
        """Gerar diagnóstico final"""
        resumo = self.gerar_resumo()
        
        print("\n" + "="*80)
        print("🏁 DIAGNÓSTICO FINAL")
        print("="*80)
        
        print(f"\n📊 STATUS GERAL: {resumo['status_geral']}")
        
        if resumo['problemas_criticos']:
            print("\n🚨 PROBLEMAS CRÍTICOS:")
            for problema in resumo['problemas_criticos']:
                print(f"  ❌ {problema}")
        
        if resumo['recomendacoes']:
            print("\n💡 RECOMENDAÇÕES:")
            for rec in resumo['recomendacoes']:
                print(f"  🔧 {rec}")
        
        if resumo['pontos_fortes']:
            print("\n✅ PONTOS FORTES:")
            for ponto in resumo['pontos_fortes']:
                print(f"  ✓ {ponto}")
        
        # Análise específica baseada nos logs fornecidos
        print("\n🔍 ANÁLISE DOS LOGS FORNECECIDOS:")
        print("-"*40)
        
        logs_analisados = [
            "2025-12-29 15:24:10,612 - __main__ - WARNING - Acesso nao autorizado tentado para get_metrics",
            "2025-12-29 15:24:16,661 - __main__ - WARNING - Acesso nao autorizado tentado para get_metrics"
        ]
        
        for log in logs_analisados:
            print(f"  📝 {log}")
        
        print("\n🎯 PROBLEMAS IDENTIFICADOS NOS LOGS:")
        print("  1. 🔐 Falha de autenticação no endpoint /api/metrics")
        print("  2. ⚠️ Múltiplas tentativas de acesso não autorizado")
        print("  3. 🔄 Servidor intermitente (conexões falhando)")
        
        print("\n🎯 AÇÕES CORRETIVAS IMEDIATAS:")
        print("  1. Verificar configuração de autenticação no web_gui.go.py")
        print("  2. Testar se o servidor Flask está rodando corretamente")
        print("  3. Verificar dependências críticas (watchdog, ollama)")
        
        print("\n" + "="*80)
        print("📈 PRÓXIMOS PASSOS:")
        print("="*80)
        print("1. Execute: pip install watchdog ollama")
        print("2. Verifique: python -c \"import ollama; print(ollama.__version__)\"")
        print("3. Inicie o servidor: python web_gui.go.py")
        print("4. Teste: curl http://localhost:5000/api/health")
        print("5. Consulte o relatório completo: ", self.relatorio_path)
        print("\n" + "="*80)


def main():
    """Função principal"""
    try:
        auditoria = AuditoriaCamadas()
        auditoria.executar_auditoria_completa()
        
        # Sugestão adicional baseada no contexto
        print("\n🎯 DIAGNÓSTICO ESPECÍFICO PARA OS ERROS VISTOS:")
        print("-"*50)
        print("Problema: Acesso não autorizado em /api/metrics")
        print("Causa provável: Sistema de autenticação ativo no servidor")
        print("Solução: Verificar middleware de autenticação no web_gui.go.py")
        print()
        print("Problema: Sintaxe inválida em nuclear_selection.py")
        print("Causa: Erro de digitação (dois pontos extras)")
        print("Solução: Corrigir linha 284 do arquivo")
        print()
        print("Problema: Servidor intermitente")
        print("Causa: Possível conflito de portas ou recursos insuficientes")
        print("Solução: Verificar processos na porta 5000 e liberar recursos")
        
    except Exception as e:
        print(f"❌ Erro durante auditoria: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()