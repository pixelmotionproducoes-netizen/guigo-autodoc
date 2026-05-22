#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🌐 G.U.I.G.O WEB SERVER - Interface Web Integrada
Servidor web para interface do G.U.I.G.O com Flask
Versão Corrigida
"""

import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory
import webbrowser

# Configuração básica
sys.path.append(str(Path(__file__).parent))

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger('GUIGO_WebServer')

app = Flask(__name__)
app.secret_key = 'guigo_mestre_universo_2024'

# Estado global
class SystemState:
    def __init__(self):
        self.active = True  # ✅ Sistema ativo por padrão
        self.monitor_active = False
        self.stats = {
            'documents': 0,
            'files': 0,
            'changes': 0,
            'auto_docs': 0,
            'chat_questions': 0
        }
        self.components = {
            'auto_doc': None,
            'monitor': None,
            'chat': None
        }
        self.ollama_available = False
    
    def check_ollama(self):
        """Verificar Ollama"""
        try:
            import ollama
            ollama.list()
            self.ollama_available = True
            logger.info("✅ Ollama disponível")
        except:
            self.ollama_available = False
            logger.warning("⚠️ Ollama não disponível")

state = SystemState()

# ========== FUNÇÕES DE INICIALIZAÇÃO ==========

def load_component(module_name, class_name, *fallbacks):
    """Carregar componente com fallbacks"""
    for mod, cls in [(module_name, class_name)] + list(fallbacks):
        try:
            module = __import__(mod, fromlist=[cls])
            component = getattr(module, cls)()
            logger.info(f"✅ {cls} carregado de {mod}")
            return component
        except Exception as e:
            logger.debug(f"❌ {mod}.{cls}: {e}")
            continue
    return None

def init_components():
    """Inicializar todos os componentes"""
    logger.info("🔄 Inicializando componentes...")
    
    # Verificar Ollama
    state.check_ollama()
    
    # AutoDocSystem
    state.components['auto_doc'] = load_component(
        'core.auto_doc_system_enhanced', 'AutoDocSystemEnhanced',
        ('core.auto_doc_system', 'AutoDocSystem')
    )
    
    # Monitor
    state.components['monitor'] = load_component(
        'monitor_gui.go', 'MonitorGUISGO',
        ('monitor_gui_go', 'MonitorGUISGO')
    )
    
    # Chat
    state.components['chat'] = load_component(
        'chat_contextual_turbo', 'ChatContextualTurbo'
    )
    
    # Conectar componentes
    if state.components['monitor'] and state.components['auto_doc']:
        if hasattr(state.components['monitor'], 'set_auto_doc_system'):
            state.components['monitor'].set_auto_doc_system(state.components['auto_doc'])
    
    if state.components['monitor'] and state.components['chat']:
        if hasattr(state.components['monitor'], 'set_chat_system'):
            state.components['monitor'].set_chat_system(state.components['chat'])
    
    # Criar diretórios necessários
    for dir_path in ['./auto_doc', './auto_doc/outputs', './auto_doc/knowledge_base']:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
    
    # Sistema ativo por padrão
    state.active = True
    logger.info("✅ Sistema ativado automaticamente")

# ========== MIDDLEWARE ==========

@app.before_request
def log_request():
    """Log de requisições"""
    if request.path != '/favicon.ico':
        logger.info(f"📥 {request.method} {request.path}")

@app.after_request
def log_response(response):
    """Log de respostas"""
    if request.path != '/favicon.ico':
        logger.info(f"📤 {request.method} {request.path} - Status: {response.status_code}")
    return response

# ========== UTILITÁRIOS ==========

def json_response(success=True, **data):
    """Resposta JSON padronizada"""
    response = {"success": success, "timestamp": datetime.now().isoformat()}
    response.update(data)
    return jsonify(response)

def error_response(message, status=500, **extra):
    """Resposta de erro padronizada"""
    logger.error(f"❌ {message}")
    return json_response(success=False, error=message, **extra), status

def require_system():
    """Verificar se sistema está ativo"""
    if not state.active or not state.components['auto_doc']:
        return False, error_response("Sistema não está ativo", 503)
    return True, None

# ========== ROTAS ESTÁTICAS ==========

@app.route('/')
def index():
    return send_from_directory('.', 'gui.go.html')

@app.route('/favicon.ico')
def favicon():
    return send_from_directory('.', 'favicon.ico', mimetype='image/vnd.microsoft.icon')

# ========== ROTAS DE SISTEMA ==========

@app.route('/api/status')
def api_status():
    """Status do sistema"""
    return json_response(
        system_active=state.active,
        monitor_active=state.monitor_active,
        documents_generated=state.stats['documents'],
        files_processed=state.stats['files'],
        changes_detected=state.stats['changes'],
        auto_docs_generated=state.stats['auto_docs'],
        chat_questions=state.stats['chat_questions'],
        ollama_available=state.ollama_available
    )

@app.route('/api/metrics')
def api_metrics():
    """Métricas do sistema - ENDPOINT QUE ESTAVA FALTANDO"""
    return json_response(
        system_active=state.active,
        monitor_active=state.monitor_active,
        documents_generated=state.stats['documents'],
        files_processed=state.stats['files'],
        changes_detected=state.stats['changes'],
        auto_docs_generated=state.stats['auto_docs'],
        chat_questions=state.stats['chat_questions'],
        ollama_available=state.ollama_available
    )

@app.route('/api/check_connections', methods=['POST'])
def check_connections():
    """Verificar conexões"""
    state.check_ollama()
    return json_response(
        message="Conexões verificadas",
        connections={
            "ollama": state.ollama_available,
            "filesystem": os.path.exists('.'),
            "auto_doc": state.components['auto_doc'] is not None,
            "monitor": state.components['monitor'] is not None,
            "chat": state.components['chat'] is not None
        }
    )

@app.route('/api/start_system', methods=['POST'])
def start_system():
    """Iniciar sistema"""
    if state.active:
        return error_response("Sistema já está ativo", 400)
    
    if not state.components['auto_doc']:
        init_components()
        if not state.components['auto_doc']:
            return error_response("Sistema de documentação não disponível", 503)
    
    state.active = True
    logger.info("✅ Sistema iniciado")
    return json_response(message="Sistema G.U.I.G.O iniciado com sucesso!")

@app.route('/api/stop_system', methods=['POST'])
def stop_system():
    """Parar sistema"""
    if not state.active:
        return error_response("Sistema já está inativo", 400)
    
    if state.monitor_active and state.components['monitor']:
        try:
            if hasattr(state.components['monitor'], 'stop_monitoring'):
                state.components['monitor'].stop_monitoring()
                state.monitor_active = False
        except Exception as e:
            logger.warning(f"Erro ao parar monitor: {e}")
    
    state.active = False
    logger.info("✅ Sistema parado")
    return json_response(message="Sistema G.U.I.G.O parado com sucesso!")

# ========== ROTAS DE PROCESSAMENTO ==========

@app.route('/api/process_file', methods=['POST'])
def process_file():
    """Processar arquivo"""
    ok, error = require_system()
    if not ok:
        return error
    
    data = request.get_json() or {}
    file_path = data.get('file_path')
    output_path = data.get('output_path', './auto_doc/outputs')
    
    if not file_path:
        return error_response("Caminho do arquivo não fornecido", 400)
    
    if not Path(file_path).exists():
        return error_response(f"Arquivo não encontrado: {file_path}", 404)
    
    try:
        # Criar diretório de saída
        Path(output_path).mkdir(parents=True, exist_ok=True)
        
        # Gerar documentação
        doc_result = state.components['auto_doc'].generate_documentation(file_path, output_path)
        
        if not doc_result or 'document_path' not in doc_result:
            return error_response("Falha ao gerar documentação", 500)
        
        # Atualizar estatísticas
        state.stats['files'] += 1
        state.stats['documents'] += 1
        
        # Salvar na knowledge base
        kb_path = Path('./auto_doc/knowledge_base')
        kb_file = kb_path / f"{Path(file_path).stem}_kb.json"
        try:
            with open(kb_file, 'w', encoding='utf-8') as f:
                json.dump(doc_result, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.warning(f"Erro ao salvar knowledge base: {e}")
        
        logger.info(f"✅ Arquivo processado: {file_path}")
        return json_response(
            message="Documento gerado com sucesso!",
            document_path=doc_result.get('document_path'),
            files_processed=state.stats['files'],
            documents_generated=state.stats['documents']
        )
        
    except Exception as e:
        logger.error(f"Erro ao processar arquivo: {e}")
        return error_response(f"Erro ao processar arquivo: {str(e)}", 500)

@app.route('/api/process_project', methods=['POST'])
def process_project():
    """Processar projeto"""
    ok, error = require_system()
    if not ok:
        return error
    
    data = request.get_json() or {}
    project_path = data.get('project_path')
    output_path = data.get('output_path', './auto_doc/outputs')
    
    if not project_path:
        return error_response("Caminho do projeto não fornecido", 400)
    
    project_path_obj = Path(project_path)
    if not project_path_obj.exists() or not project_path_obj.is_dir():
        return error_response(f"Diretório não encontrado: {project_path}", 404)
    
    # Encontrar arquivos Python
    python_files = list(project_path_obj.rglob("*.py"))
    if not python_files:
        return error_response("Nenhum arquivo Python encontrado", 404)
    
    # Processar arquivos
    success_count = 0
    errors = []
    
    for file_path in python_files:
        try:
            doc_result = state.components['auto_doc'].generate_documentation(
                str(file_path), output_path
            )
            if doc_result and 'document_path' in doc_result:
                success_count += 1
        except Exception as e:
            errors.append(f"{file_path}: {str(e)}")
    
    # Atualizar estatísticas
    state.stats['files'] += success_count
    state.stats['documents'] += success_count
    
    return json_response(
        message=f"Processamento concluído: {success_count}/{len(python_files)} documentos gerados",
        successful=success_count,
        total=len(python_files),
        errors=errors[:5] if errors else []
    )

# ========== ROTAS DE MONITORAMENTO ==========

@app.route('/api/start_monitoring', methods=['POST'])
def start_monitoring():
    """Iniciar monitoramento"""
    ok, error = require_system()
    if not ok:
        return error
    
    if not state.components['monitor']:
        return error_response("Sistema de monitoramento não disponível", 503)
    
    data = request.get_json() or {}
    directory = data.get('directory', '.')
    
    dir_path = Path(directory)
    if not dir_path.exists() or not dir_path.is_dir():
        return error_response(f"Diretório não encontrado: {directory}", 404)
    
    try:
        if hasattr(state.components['monitor'], 'start_monitoring'):
            state.components['monitor'].start_monitoring(str(dir_path))
            state.monitor_active = True
            state.stats['changes'] = 0
            state.stats['auto_docs'] = 0
            
            logger.info(f"✅ Monitoramento iniciado: {directory}")
            return json_response(
                message=f"Monitoramento iniciado para: {directory}",
                directory=str(dir_path)
            )
        else:
            return error_response("Monitor não suporta start_monitoring", 500)
    except Exception as e:
        return error_response(f"Erro ao iniciar monitoramento: {str(e)}", 500)

@app.route('/api/stop_monitoring', methods=['POST'])
def stop_monitoring():
    """Parar monitoramento"""
    if not state.monitor_active:
        return error_response("Monitoramento não está ativo", 400)
    
    if not state.components['monitor']:
        return error_response("Sistema de monitoramento não disponível", 503)
    
    try:
        if hasattr(state.components['monitor'], 'stop_monitoring'):
            state.components['monitor'].stop_monitoring()
            state.monitor_active = False
            logger.info("✅ Monitoramento parado")
            return json_response(message="Monitoramento parado com sucesso!")
        else:
            return error_response("Monitor não suporta stop_monitoring", 500)
    except Exception as e:
        return error_response(f"Erro ao parar monitoramento: {str(e)}", 500)

# Compatibilidade com interface web antiga
@app.route('/api/start_monitor', methods=['POST'])
def start_monitor_compatibility():
    return start_monitoring()

@app.route('/api/stop_monitor', methods=['POST'])
def stop_monitor_compatibility():
    return stop_monitoring()

# ========== ROTAS DE CHAT ==========

@app.route('/api/chat_query', methods=['POST'])
def chat_query():
    """Consulta ao chat - ENDPOINT QUE ESTAVA FALTANDO"""
    ok, error = require_system()
    if not ok:
        return error
    
    if not state.components['chat']:
        return error_response("Sistema de chat não disponível", 503)
    
    data = request.get_json() or {}
    question = data.get('question')
    
    if not question:
        return error_response("Pergunta não fornecida", 400)
    
    try:
        # Verificar se o chat tem o método chat_with_context
        if hasattr(state.components['chat'], 'chat_with_context'):
            response = state.components['chat'].chat_with_context(question)
        elif hasattr(state.components['chat'], 'generate_response'):
            response = state.components['chat'].generate_response(question)
        else:
            return error_response("Sistema de chat não suporta consultas", 500)
        
        # Atualizar estatísticas
        state.stats['chat_questions'] += 1
        
        return json_response(
            message="Resposta gerada com sucesso",
            response=response,
            questions_answered=state.stats['chat_questions']
        )
        
    except Exception as e:
        logger.error(f"Erro no chat: {e}")
        return error_response(f"Erro ao processar pergunta: {str(e)}", 500)

@app.route('/api/chat_clear', methods=['POST'])
def chat_clear():
    """Limpar histórico do chat"""
    if not state.components['chat']:
        return error_response("Sistema de chat não disponível", 503)
    
    try:
        if hasattr(state.components['chat'], 'clear_context'):
            state.components['chat'].clear_context()
            logger.info("✅ Histórico do chat limpo")
            return json_response(message="Histórico do chat limpo com sucesso!")
        else:
            return json_response(message="Chat não possui histórico para limpar")
    except Exception as e:
        return error_response(f"Erro ao limpar chat: {str(e)}", 500)

# ========== ROTAS DE DIAGNÓSTICO ==========

@app.route('/api/diagnostic')
def diagnostic():
    """Diagnóstico do sistema"""
    return json_response(
        system_state={
            "active": state.active,
            "monitor_active": state.monitor_active,
            "components": {
                "auto_doc": state.components['auto_doc'] is not None,
                "monitor": state.components['monitor'] is not None,
                "chat": state.components['chat'] is not None
            }
        },
        stats=state.stats,
        ollama=state.ollama_available
    )

@app.route('/api/list_documents')
def list_documents():
    """Listar documentos gerados"""
    output_path = Path('./auto_doc/outputs')
    documents = []
    
    if output_path.exists() and output_path.is_dir():
        for file_path in output_path.glob("*.md"):
            stat = file_path.stat()
            documents.append({
                "name": file_path.name,
                "path": str(file_path),
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat()
            })
    
    documents.sort(key=lambda x: x['modified'], reverse=True)
    return json_response(documents=documents, count=len(documents))

@app.route('/api/system_diagnostics', methods=['GET'])
def system_diagnostics():
    """Diagnóstico detalhado"""
    return json_response(
        system_info={
            "active": state.active,
            "components_loaded": {
                "auto_doc": bool(state.components['auto_doc']),
                "monitor": bool(state.components['monitor']),
                "chat": bool(state.components['chat'])
            },
            "ollama": state.ollama_available,
            "stats": state.stats
        }
    )

# ========== ROTA DE INICIALIZAÇÃO FORÇADA ==========

@app.route('/api/initialize', methods=['POST'])
def initialize_system():
    """Inicialização completa do sistema"""
    try:
        logger.info("🚀 Inicialização completa do G.U.I.G.O")
        
        # Inicializar componentes
        init_components()
        
        if not state.components['auto_doc']:
            return error_response("Falha crítica: Sistema de documentação não disponível", 500)
        
        # Ativar sistema
        state.active = True
        state.monitor_active = False
        
        logger.info("🎉 Sistema inicializado com sucesso")
        return json_response(
            message="Sistema G.U.I.G.O inicializado com sucesso!",
            status="active",
            components={
                "auto_doc": bool(state.components['auto_doc']),
                "monitor": bool(state.components['monitor']),
                "chat": bool(state.components['chat'])
            }
        )
    except Exception as e:
        logger.error(f"❌ Erro na inicialização: {e}")
        return error_response(f"Erro na inicialização: {str(e)}", 500)

@app.route('/api/force_start', methods=['POST'])
def force_start_system():
    """Forçar início do sistema"""
    return initialize_system()

# ========== ROTA DE HEALTH CHECK ==========

@app.route('/api/health')
def health_check():
    """Health check simples"""
    return json_response(status="healthy", version="1.0.0", system_active=state.active)

# ========== ROTAS DE COMPATIBILIDADE ==========

@app.route('/api/test_generation', methods=['POST'])
def test_generation():
    """Teste de geração (para compatibilidade)"""
    try:
        # Criar arquivo de teste
        test_file = Path('./auto_doc/test_generation.py')
        test_content = '''
def test_function():
    """Função de teste"""
    return "Teste bem-sucedido"
'''
        test_file.write_text(test_content, encoding='utf-8')
        
        # Processar
        if state.components['auto_doc']:
            result = state.components['auto_doc'].generate_documentation(
                str(test_file), './auto_doc/outputs'
            )
            
            # Limpar
            test_file.unlink(missing_ok=True)
            
            return json_response(
                message="Teste de geração concluído",
                result=result
            )
        else:
            return error_response("Sistema de documentação não disponível", 503)
    except Exception as e:
        return error_response(f"Erro no teste: {str(e)}", 500)

# ========== PONTO DE ENTRADA ==========

if __name__ == '__main__':
    """Ponto de entrada principal"""
    try:
        logger.info("🚀 Iniciando Servidor G.U.I.G.O WEB...")
        
        # Inicializar componentes automaticamente
        init_components()
        
        # Configurar host e porta
        host = os.environ.get('GUIGO_HOST', '127.0.0.1')
        port = int(os.environ.get('GUIGO_PORT', 5000))
        
        logger.info(f"🌐 Servidor disponível em: http://{host}:{port}")
        logger.info("📄 Interface web: http://127.0.0.1:5000")
        logger.info("✅ Sistema ativo automaticamente")
        
        # Abrir navegador automaticamente (opcional)
        try:
            webbrowser.open(f'http://{host}:{port}')
        except:
            pass
        
        # Iniciar servidor
        app.run(host=host, port=port, debug=False, threaded=True)
        
    except KeyboardInterrupt:
        logger.info("🛑 Servidor interrompido")
        sys.exit(0)
    except Exception as e:
        logger.error(f"❌ Erro fatal: {e}")
        sys.exit(1)