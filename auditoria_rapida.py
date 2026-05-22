#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔍 AUDITORIA RÁPIDA - SISTEMA G.U.I.G.O
=======================================
Diagnóstico rápido sem dependências externas
"""
from pathlib import Path
from datetime import datetime
import sys
import os
import json
import platform
import subprocess
import re

class AuditoriaRapida:
    """Auditoria rápida sem dependências externas"""
    
    def __init__(self):
        self.resultados = {
            'timestamp': datetime.now().isoformat(),
            'sistema': {},
            'dependencias': {},
            'servidor': {},
            'problemas': [],
            'solucoes': [],
            'ui': {}  # Novo: diagnóstico de UI
        }
    
    def executar(self):
        """Executa auditoria interativa"""
        print("\n" + "="*80)
        print("🔍 AUDITORIA RÁPIDA - SISTEMA G.U.I.G.O")
        print("="*80)
        
        # Perguntar onde aplicar a auditoria
        diretorio = input("📍 Qual diretório deseja auditar? (Enter para atual): ").strip()
        if not diretorio:
            diretorio = "."
        
        diretorio = Path(diretorio).resolve()
        if not diretorio.exists():
            print(f"❌ Diretório não encontrado: {diretorio}")
            return
        
        print(f"\n📋 AUDITANDO DIRETÓRIO: {diretorio}")
        print("-" * 50)
        
        # Executar auditorias
        self.verificar_sistema(diretorio)
        self.verificar_dependencias(diretorio)
        self.verificar_servidor()
        self.verificar_problemas(diretorio)
        self.verificar_ui(diretorio)  # NOVO: diagnóstico de UI
        self.gerar_solucoes()
        self.mostrar_resultados()
        self.salvar_relatorio()
    
    def verificar_sistema(self, diretorio):
        """Verifica informações do sistema"""
        print("\n📋 1. SISTEMA BÁSICO")
        print("-" * 40)
        
        sistema_info = {
            'sistema': platform.system(),
            'versao': platform.version(),
            'python': sys.version,
            'diretorio': str(diretorio),
            'arquivos_py': len(list(diretorio.rglob("*.py")))
        }
        
        # Verificar espaço em disco
        try:
            import shutil
            total, used, free = shutil.disk_usage(diretorio)
            sistema_info['disco_livre_gb'] = round(free / (1024**3), 1)
            print(f"  ✅ sistema: {sistema_info['sistema']}")
            print(f"  ✅ versao: {sistema_info['versao']}")
            print(f"  ✅ python: {sistema_info['python'].split('(')[0].strip()}")
            print(f"  ✅ diretorio: {sistema_info['diretorio']}")
            print(f"  ✅ arquivos_py: {sistema_info['arquivos_py']}")
            print(f"  💾 Disco livre: {sistema_info['disco_livre_gb']} GB")
        except:
            print("  ⚠️ Erro ao verificar disco")
        
        self.resultados['sistema'] = sistema_info
    
    def verificar_dependencias(self, diretorio):
        """Verifica dependências do projeto"""
        print("\n📋 2. PYTHON E DEPENDÊNCIAS")
        print("-" * 40)
        
        dependencias = {
            'Flask': None,
            'Watchdog': None,
            'Requests': None,
            'Colorama': None,
            'psutil': None,
            'Flask-SocketIO': None,
            'Flask-CORS': None
        }
        
        # Verificar dependências instaladas
        for dep in dependencias.keys():
            try:
                if dep == 'Flask':
                    import flask
                    dependencias[dep] = flask.__version__
                    print(f"  ✅ {dep} (servidor web): {flask.__version__}")
                elif dep == 'Watchdog':
                    import watchdog
                    dependencias[dep] = "Instalado"
                    print(f"  ✅ {dep} (monitoramento): Instalado")
                elif dep == 'Requests':
                    import requests
                    dependencias[dep] = requests.__version__
                    print(f"  ✅ {dep} (HTTP client): {requests.__version__}")
                elif dep == 'Colorama':
                    import colorama
                    dependencias[dep] = colorama.__version__
                    print(f"  ✅ {dep} (cores no terminal): {colorama.__version__}")
                elif dep == 'psutil':
                    import psutil
                    dependencias[dep] = "Instalado"
                    print(f"  ✅ {dep} (monitoramento sistema): Instalado")
                elif dep == 'Flask-SocketIO':
                    import flask_socketio
                    dependencias[dep] = "Instalado"
                    print(f"  ✅ {dep} (comunicação real-time): Instalado")
                elif dep == 'Flask-CORS':
                    import flask_cors
                    dependencias[dep] = "Instalado"
                    print(f"  ✅ {dep} (compartilhamento recursos): Instalado")
            except ImportError:
                dependencias[dep] = "FALTANDO"
                print(f"  ❌ {dep}: FALTANDO")
                self.resultados['problemas'].append({
                    'tipo': 'dependencia',
                    'descricao': f'{dep} não instalado',
                    'solucao': f'pip install {dep.lower().replace("-", "_")}'
                })
        
        self.resultados['dependencias'] = dependencias
    
    def verificar_servidor(self):
        """Verifica status do servidor"""
        print("\n📋 3. SERVIDOR G.U.I.G.O")
        print("-" * 40)
        
        portas_comuns = [5000, 8080, 8000, 3000]
        servidor_ativo = False
        
        print("\n  🔍 Testando servidor...")
        for porta in portas_comuns:
            try:
                import requests
                response = requests.get(f"http://localhost:{porta}/api/health", timeout=2)
                if response.status_code == 200:
                    print(f"    ✅ Porta {porta}: ATIVA")
                    servidor_ativo = True
                    self.resultados['servidor']['porta_ativa'] = porta
                    break
                else:
                    print(f"    ⚠️ Porta {porta}: OCUPADA (status {response.status_code})")
            except:
                print(f"    ❌ Porta {porta}: FECHADA")
        
        if not servidor_ativo:
            print("    ⚠️ Nenhum servidor Flask encontrado nas portas comuns")
            self.resultados['problemas'].append({
                'tipo': 'servidor',
                'descricao': 'Servidor não encontrado nas portas comuns',
                'solucao': 'Inicie o servidor: python web_gui.go.py'
            })
    
    def verificar_problemas(self, diretorio):
        """Verifica problemas conhecidos no código"""
        print("\n📋 4. PROBLEMAS CONHECIDOS")
        print("-" * 40)
        
        print("\n  🔍 Analisando problemas reportados...")
        
        # Verificar arquivos .py em busca de erros comuns
        arquivos_py = list(diretorio.rglob("*.py"))
        problemas_encontrados = 0
        
        for arquivo in arquivos_py[:10]:  # Limitar para não demorar muito
            try:
                with open(arquivo, 'r', encoding='utf-8', errors='ignore') as f:
                    linhas = f.readlines()
                    
                for num_linha, linha in enumerate(linhas, 1):
                    # Erro de sintaxe comum: parênteses/colchetes não fechados
                    if linha.count('(') != linha.count(')') and 'print(' in linha and linha.strip().endswith('):'):
                        print(f"    1. 🔍 Erro de sintaxe em {arquivo.name}:")
                        print(f"       ❌ Linha {num_linha}: {linha.strip()}")
                        print(f"       💡 Tem caracteres especiais no final")
                        print(f"       ✅ Corrija removendo caracteres extras")
                        self.resultados['problemas'].append({
                            'tipo': 'sintaxe',
                            'arquivo': str(arquivo),
                            'linha': num_linha,
                            'descricao': 'Erro de sintaxe - caracteres extras',
                            'solucao': f'Corrigir linha {num_linha} em {arquivo.name}'
                        })
                        problemas_encontrados += 1
                        break
                    
                    # Erro de importação comum
                    if 'import' in linha and 'from' in linha and linha.count('.') > 2:
                        if 'web_gui.go' in linha:  # Erro específico mencionado
                            print(f"    2. 🔍 Erro de importação em {arquivo.name}:")
                            print(f"       ❌ Linha {num_linha}: {linha.strip()}")
                            print(f"       💡 Caminho de importação incorreto")
                            print(f"       ✅ Verifique o caminho do módulo")
                            self.resultados['problemas'].append({
                                'tipo': 'importacao',
                                'arquivo': str(arquivo),
                                'linha': num_linha,
                                'descricao': 'Erro de importação - caminho incorreto',
                                'solucao': f'Corrigir importação linha {num_linha}'
                            })
                            problemas_encontrados += 1
                            break
                
                if problemas_encontrados >= 3:  # Limitar problemas mostrados
                    break
                    
            except Exception as e:
                continue
        
        if problemas_encontrados == 0:
            print("    ✅ Nenhum problema grave encontrado")
    
    def verificar_ui(self, diretorio):  # NOVO MÉTODO
        """Verifica integração UI - O QUE VOCÊ QUERIA!"""
        print("\n📋 5. DIAGNÓSTICO DE INTEGRAÇÃO UI")
        print("-" * 40)
        
        ui_info = {
            'tem_frontend': False,
            'tipo_frontend': None,
            'arquivos_ui': [],
            'rotas_ui': [],
            'problemas_ui': [],
            'recomendacoes': []
        }
        
        # Verificar se tem arquivos de frontend
        frontend_indicadores = {
            'html': list(diretorio.rglob("*.html")),
            'css': list(diretorio.rglob("*.css")),
            'js': list(diretorio.rglob("*.js")),
            'vue': list(diretorio.rglob("*.vue")),
            'react': list(diretorio.rglob("*.jsx")) + list(diretorio.rglob("*.tsx"))
        }
        
        total_frontend = sum(len(arquivos) for arquivos in frontend_indicadores.values())
        
        if total_frontend > 0:
            ui_info['tem_frontend'] = True
            print(f"  ✅ UI DETECTADA: {total_frontend} arquivos frontend encontrados")
            
            # Identificar tipo de frontend
            if frontend_indicadores['vue']:
                ui_info['tipo_frontend'] = 'Vue.js'
                print(f"  🟢 Tipo: Vue.js ({len(frontend_indicadores['vue'])} componentes)")
            elif frontend_indicadores['react'] or any('react' in str(f).lower() for f in frontend_indicadores['js']):
                ui_info['tipo_frontend'] = 'React'
                print(f"  🟦 Tipo: React")
            elif frontend_indicadores['html']:
                ui_info['tipo_frontend'] = 'HTML/CSS/JS Puro'
                print(f"  🟨 Tipo: HTML/CSS/JS Puro")
            
            # Verificar integração com Flask
            arquivos_py = list(diretorio.rglob("*.py"))
            rotas_ui_encontradas = []
            
            for arquivo in arquivos_py:
                try:
                    with open(arquivo, 'r', encoding='utf-8', errors='ignore') as f:
                        conteudo = f.read()
                        
                    # Procurar rotas que servem UI
                    rotas_ui = re.findall(r"@app\.route\(['\"]/(.*?)/(index|home|ui|frontend|static)?", conteudo)
                    if rotas_ui:
                        rotas_ui_encontradas.extend([f"/{rota[0]}" for rota in rotas_ui])
                        
                    # Procurar servir arquivos estáticos
                    if 'static_folder' in conteudo or 'send_from_directory' in conteudo:
                        ui_info['rotas_ui'].append('static_files')
                        
                except:
                    continue
            
            if rotas_ui_encontradas:
                ui_info['rotas_ui'].extend(rotas_ui_encontradas)
                print(f"  🔄 Rotas UI encontradas: {', '.join(set(rotas_ui_encontradas))}")
            else:
                print(f"  ⚠️ NENHUMA ROTA UI ENCONTRADA - PROBLEMA DE INTEGRAÇÃO!")
                ui_info['problemas_ui'].append('Sem rotas para servir UI')
                ui_info['recomendacoes'].append('Adicionar rotas para servir arquivos frontend')
        
        else:
            print("  ❌ NENHUMA UI DETECTADA")
            ui_info['problemas_ui'].append('Projeto sem interface frontend')
            ui_info['recomendacoes'].append('Adicionar frontend (HTML/CSS/JS, Vue, React, etc)')
        
        # Verificar configuração de CORS (problema comum de integração)
        try:
            import flask_cors
            print("  ✅ CORS configurado - comunicação frontend/backend permitida")
        except ImportError:
            print("  ⚠️ CORS NÃO CONFIGURADO - pode impedir integração UI")
            ui_info['problemas_ui'].append('CORS não configurado')
            ui_info['recomendacoes'].append('Instalar e configurar Flask-CORS')
        
        self.resultados['ui'] = ui_info
        
        # RESPOSTA À SUA PERGUNTA ESPECÍFICA:
        if ui_info['tem_frontend'] and not ui_info['rotas_ui']:
            print("\n🎯 DIAGNÓSTICO PRECISO:")
            print("   ❓ PERGUNTA: Como integrar UI no projeto?")
            print("   ✅ RESPOSTA: Seu projeto TEM UI mas NÃO SERVE os arquivos!")
            print("   💡 SOLUÇÃO: Adicione rotas para servir os arquivos frontend")
            
            # Exemplo prático
            print("\n   📋 EXEMPLO DE CORREÇÃO:")
            print("   Adicione ao seu web_gui.go_py:")
            print("""
   @app.route('/')
   def index():
       return send_from_directory('frontend', 'index.html')
   
   @app.route('/<path:filename>')
   def serve_static(filename):
       return send_from_directory('frontend', filename)
            """)
        
        elif not ui_info['tem_frontend']:
            print("\n🎯 DIAGNÓSTICO PRECISO:")
            print("   ❓ PERGUNTA: Como integrar UI no projeto?")
            print("   ✅ RESPOSTA: Seu projeto NÃO TEM UI - precisa adicionar!")
            print("   💡 SOLUÇÃO: Crie uma pasta 'frontend' com HTML/CSS/JS")
    
    def gerar_solucoes(self):
        """Gera soluções recomendadas"""
        print("\n📋 6. SOLUÇÕES RECOMENDADAS")
        print("-" * 40)
        
        solucoes = []
        indice_solucao = 1
        
        # Soluções para dependências faltando
        deps_faltando = [dep for dep, status in self.resultados['dependencias'].items() if status == "FALTANDO"]
        if deps_faltando:
            solucao_deps = {
                'tipo': 'instalacao',
                'descricao': 'Instalar dependências faltando',
                'comando': f'pip install {" ".join([dep.lower().replace("-", "_") for dep in deps_faltando])}'
            }
            solucoes.append(solucao_deps)
            print(f"\n  {indice_solucao}. 🔧 INSTALAR DEPENDÊNCIAS:")
            print(f"     {solucao_deps['comando']}")
            indice_solucao += 1
        
        # Solução para iniciar servidor
        if not self.resultados['servidor'].get('porta_ativa'):
            solucao_servidor = {
                'tipo': 'servidor',
                'descricao': 'Iniciar servidor GUIGO',
                'comando': 'python web_gui.go.py'
            }
            solucoes.append(solucao_servidor)
            print(f"\n  {indice_solucao}. 🌐 INICIAR SERVIDOR:")
            print(f"     {solucao_servidor['comando']}")
            indice_solucao += 1
        
        # Soluções específicas de UI
        if self.resultados['ui'].get('problemas_ui'):
            print(f"\n  {indice_solucao}. 🎨 CORRIGIR INTEGRAÇÃO UI:")
            for i, problema in enumerate(self.resultados['ui']['problemas_ui'], 1):
                print(f"     {i}. {problema}")
            
            print(f"\n     💡 RECOMENDAÇÕES:")
            for i, rec in enumerate(self.resultados['ui']['recomendacoes'], 1):
                print(f"     {i}. {rec}")
            indice_solucao += 1
        
        # Comandos de teste
        print(f"\n  {indice_solucao}. 🔍 TESTAR SERVIDOR:")
        print(f"     curl http://localhost:5000/api/health")
        print(f"     curl -X POST http://localhost:5000/api/start_system")
        print(f"     curl http://localhost:5000/  # Testar UI")
        
        self.resultados['solucoes'] = solucoes
    
    def mostrar_resultados(self):
        """Mostra resultados finais"""
        print("\n" + "="*80)
        print("🎯 PRÓXIMOS PASSOS:")
        print("="*80)
        
        print("1. Execute os comandos de instalação acima")
        print("2. Inicie o servidor em uma nova janela do terminal")
        print("3. Teste com os comandos curl fornecidos")
        print("4. Consulte o relatório para detalhes")
    
    def salvar_relatorio(self):
        """Salva relatório em JSON"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        nome_arquivo = f"auditoria_rapida_{timestamp}.json"
        
        try:
            with open(nome_arquivo, 'w', encoding='utf-8') as f:
                json.dump(self.resultados, f, indent=2, ensure_ascii=False)
            print(f"\n📊 Relatório salvo em: {nome_arquivo}")
        except Exception as e:
            print(f"❌ Erro ao salvar relatório: {e}")

def main():
    """Função principal para execução direta"""
    auditoria = AuditoriaRapida()
    auditoria.executar()

if __name__ == "__main__":
    main()