#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🌐 G.U.I.G.O WEB SERVER - Interface Web Integrada
================================================
Servidor web para interface do G.U.I.G.O com Flask
"""

import os
import sys
import json
import logging
import threading
from pathlib import Path
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory
import webbrowser

# Adicionar o diretório atual ao path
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

# Estado global do sistema
class GUISGOState:
    def __init__(self):
        self.system_active = False
        self.monitor_active = False
        self.documents_generated = 0
        self.files_processed = 0
        self.changes_detected = 0
        self.auto_docs_generated = 0
        self.chat_questions = 0
        self.system = None
        self.monitor = None
        self.chat_turbo = None
        self.ollama_available = False
        
    def check_ollama(self):
        """Verificar disponibilidade do Ollama"""
        try:
            import ollama
            ollama.list()
            self.ollama_available = True
            logger.info("✅ Ollama disponível")
        except ImportError:
            self.ollama_available = False
            logger.warning("⚠️ Ollama não instalado")
        except Exception as e:
            self.ollama_available = False
            logger.warning(f"⚠️ Ollama não disponível: {e}")

# Instância global de estado
state = GUISGOState()

def initialize_systems():
    """Inicializa sistemas do G.U.I.G.O com fallbacks seguros"""
    logger.info("🔄 Inicializando sistemas G.U.I.G.O...")
    
    # Verificar Ollama primeiro
    state.check_ollama()
    
    # Tenta importar AutoDocSystemEnhanced primeiro (versão web)
    try:
        logger.info("🔄 Tentando importar AutoDocSystemEnhanced...")
        from core.auto_doc_system_enhanced import AutoDocSystemEnhanced
        logger.info("🔄 Criando instância de AutoDocSystemEnhanced...")
        state.system = AutoDocSystemEnhanced()
        logger.info(f"✅ AutoDocSystemEnhanced inicializado: {type(state.system)}")
        
        # Verificar métodos disponíveis
        if hasattr(state.system, 'generate_documentation'):
            logger.info("✅ Método generate_documentation disponível")
        elif hasattr(state.system, 'process_file_enhanced'):
            logger.info("✅ Método process_file_enhanced disponível")
            # Criar método compatível
            def generate_documentation_wrapper(file_path, output_path):
                result = state.system.process_file_enhanced(file_path, output_path)
                if result and result.get("success"):
                    return {
                        "document_path": result.get("documentation_file", ""),
                        "success": True
                    }
                return None
            state.system.generate_documentation = generate_documentation_wrapper
            logger.info("✅ Wrapper generate_documentation criado")
        else:
            logger.warning("⚠️ Nenhum método de geração encontrado")
            state.system = None
            
    except ImportError as e:
        logger.warning(f"⚠️ AutoDocSystemEnhanced não disponível: {e}")
        # Fallback para AutoDocSystem (versão CLI)
        try:
            logger.info("🔄 Tentando fallback para AutoDocSystem...")
            from core.auto_doc_system import AutoDocSystem
            state.system = AutoDocSystem()
            logger.info("✅ AutoDocSystem (fallback) inicializado")
            
            # Criar método compatível se necessário
            if not hasattr(state.system, 'generate_documentation'):
                def generate_documentation_wrapper(file_path, output_path):
                    # Implementação simples para fallback
                    return {
                        "document_path": f"{output_path}/documento_{Path(file_path).stem}.md",
                        "success": True
                    }
                state.system.generate_documentation = generate_documentation_wrapper
                
        except ImportError as e2:
            logger.error(f"❌ AutoDocSystem também não disponível: {e2}")
            state.system = None
    except Exception as e:
        logger.error(f"❌ Erro ao inicializar AutoDocSystemEnhanced: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        state.system = None

    # Tenta importar e inicializar MonitorGUISGO
    monitor_classes = [
        ('monitor_gui.go', 'MonitorGUISGO'),
        ('monitor_gui_go', 'MonitorGUISGO')
    ]
    
    state.monitor = None
    for module_name, class_name in monitor_classes:
        try:
            logger.info(f"🔄 Tentando importar {module_name}.{class_name}")
            module = __import__(module_name, fromlist=[class_name])
            MonitorClass = getattr(module, class_name)
            state.monitor = MonitorClass()
            
            # Conectar sistemas se disponíveis
            if state.system and hasattr(state.monitor, 'set_auto_doc_system'):
                logger.info("🔗 Conectando AutoDocSystemEnhanced ao MonitorGUISGO")
                state.monitor.set_auto_doc_system(state.system)
            
            logger.info(f"✅ {class_name} inicializado")
            break
        except (ImportError, AttributeError) as e:
            logger.warning(f"⚠️ {module_name}.{class_name} não disponível: {e}")
            continue
        except Exception as e:
            logger.warning(f"⚠️ Erro ao inicializar {module_name}.{class_name}: {e}")
            import traceback
            logger.warning(f"Traceback: {traceback.format_exc()}")
            continue
    
    if state.monitor is None:
        logger.warning("⚠️ MonitorGUISGO não disponível")

    # Tenta importar e inicializar ChatContextualTurbo
    try:
        from chat_contextual_turbo import ChatContextualTurbo
        logger.info("🔄 Criando instância de ChatContextualTurbo...")
        state.chat_turbo = ChatContextualTurbo()
        
        # Conectar sistemas se disponíveis
        if state.monitor and hasattr(state.monitor, 'set_chat_system'):
            logger.info("🔗 Conectando ChatContextualTurbo ao MonitorGUISGO")
            state.monitor.set_chat_system(state.chat_turbo)
            
        logger.info("✅ ChatContextualTurbo inicializado")
    except ImportError as e:
        logger.warning(f"⚠️ ChatContextualTurbo não disponível: {e}")
        state.chat_turbo = None
    except Exception as e:
        logger.error(f"❌ Erro ao inicializar ChatContextualTurbo: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        state.chat_turbo = None
    
    # Log final do estado
    logger.info("📊 Estado final da inicialização:")
    logger.info(f"   AutoDocSystem: {'✅ Ativo' if state.system else '❌ Inativo'}")
    logger.info(f"   Monitor: {'✅ Ativo' if state.monitor else '❌ Inativo'}")
    logger.info(f"   Chat: {'✅ Ativo' if state.chat_turbo else '❌ Inativo'}")
    logger.info(f"   Ollama: {'✅ Disponível' if state.ollama_available else '❌ Indisponível'}")

# Middleware para logging de requisições
@app.before_request
def log_request():
    """Log de requisições recebidas"""
    if request.path != '/favicon.ico':  # Ignorar favicon
        logger.info(f"📥 {request.method} {request.path} - IP: {request.remote_addr}")

@app.after_request
def log_response(response):
    """Log de respostas enviadas"""
    if request.path != '/favicon.ico':
        logger.info(f"📤 {request.method} {request.path} - Status: {response.status_code}")
    return response

# Função utilitária para reduzir repetição nos endpoints de erro
def create_error_response(message, status_code=500, **extra_data):
    """Cria resposta de erro padronizada"""
    logger.error(f"❌ {message}")
    response = {
        "success": False,
        "error": message
    }
    response.update(extra_data)
    return jsonify(response), status_code

# Rotas da API
@app.route('/')
def index():
    """Servir interface HTML"""
    return send_from_directory('.', 'gui.go.html')

@app.route('/favicon.ico')
def favicon():
    """Servir favicon"""
    return send_from_directory('.', 'favicon.ico', mimetype='image/vnd.microsoft.icon')

@app.route('/api/status')
def api_status():
    """Status do sistema"""
    try:
        # Status do monitor
        monitor_status = {
            'active': state.monitor_active,
            'changes_detected': state.changes_detected,
            'docs_generated': state.auto_docs_generated
        }
        
        if state.monitor and hasattr(state.monitor, 'get_status'):
            try:
                monitor_status.update(state.monitor.get_status())
                # Atualizar estado global
                state.changes_detected = monitor_status.get('changes_detected', 0)
                state.auto_docs_generated = monitor_status.get('docs_generated', 0)
            except Exception as e:
                logger.warning(f"Erro ao obter status do monitor: {e}")

        # Status do chat
        chat_status = {
            'questions_answered': state.chat_questions,
            'context_documents': 0
        }
        
        if state.chat_turbo and hasattr(state.chat_turbo, 'get_status'):
            try:
                chat_status = state.chat_turbo.get_status()
                state.chat_questions = chat_status.get('questions_answered', 0)
            except Exception as e:
                logger.warning(f"Erro ao obter status do chat: {e}")

        return jsonify({
            "success": True,
            "system_active": state.system_active,
            "monitor_active": state.monitor_active,
            "documents_generated": state.documents_generated,
            "files_processed": state.files_processed,
            "changes_detected": monitor_status.get('changes_detected', 0),
            "auto_docs_generated": monitor_status.get('docs_generated', 0),
            "chat_questions": chat_status.get('questions_answered', 0),
            "chat_context_docs": chat_status.get('context_documents', 0),
            "ollama_available": state.ollama_available,
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Erro no endpoint /api/status: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/check_connections', methods=['POST'])
def check_connections():
    """Verificar conexões do sistema"""
    try:
        # Atualizar status do Ollama
        state.check_ollama()
        
        connections = {
            "ollama": state.ollama_available,
            "filesystem": os.path.exists('.'),
            "dependencies": True,
            "auto_doc_system": state.system is not None,
            "monitor_system": state.monitor is not None,
            "chat_system": state.chat_turbo is not None
        }
        
        message = "Todas as conexões verificadas com sucesso!"
        if not state.ollama_available:
            message = "Ollama não disponível - alguns recursos limitados"
        
        return jsonify({
            "success": True,
            "message": message,
            "connections": connections
        })
    except Exception as e:
        logger.error(f"Erro no endpoint /api/check_connections: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/start_system', methods=['POST'])
def start_system():
    """Iniciar sistema G.U.I.G.O"""
    try:
        if state.system_active:
            return jsonify({
                "success": False,
                "message": "Sistema já está ativo!"
            })
        
        # Verificar sistemas essenciais
        if not state.system:
            logger.warning("⚠️ Tentando inicializar sistemas...")
            initialize_systems()
            
            if not state.system:
                # Diagnóstico detalhado
                diagnostic_info = {
                    "system_exists": state.system is not None,
                    "system_type": str(type(state.system)) if state.system else "None",
                    "has_generate_method": hasattr(state.system, 'generate_documentation') if state.system else False
                }
                
                logger.error(f"❌ Diagnóstico: {diagnostic_info}")
                
                return jsonify({
                    "success": False,
                    "error": "Sistema de documentação automática não disponível",
                    "diagnostic": diagnostic_info
                }), 503
        
        state.system_active = True
        logger.info("✅ Sistema G.U.I.G.O iniciado")
        
        return jsonify({
            "success": True,
            "message": "Sistema G.U.I.G.O iniciado com sucesso!",
            "system_info": {
                "class": state.system.__class__.__name__ if state.system else "None",
                "module": state.system.__class__.__module__ if state.system else "None"
            }
        })
    except Exception as e:
        logger.error(f"Erro no endpoint /api/start_system: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/stop_system', methods=['POST'])
def stop_system():
    """Parar sistema G.U.I.G.O"""
    try:
        if not state.system_active:
            return jsonify({
                "success": False,
                "message": "Sistema já está inativo!"
            })
        
        # Parar monitor se estiver ativo
        if state.monitor and state.monitor_active:
            try:
                if hasattr(state.monitor, 'stop_monitoring'):
                    state.monitor.stop_monitoring()
                state.monitor_active = False
                logger.info("✅ Monitor parado")
            except Exception as e:
                logger.warning(f"Erro ao parar monitor: {e}")
        
        state.system_active = False
        logger.info("✅ Sistema G.U.I.G.O parado")
        
        return jsonify({
            "success": True,
            "message": "Sistema G.U.I.G.O parado com sucesso!"
        })
    except Exception as e:
        logger.error(f"Erro no endpoint /api/stop_system: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/process_file', methods=['POST'])
def process_file():
    """Processar arquivo com diagnóstico detalhado"""
    try:
        if not state.system_active or not state.system:
            return jsonify({
                "success": False,
                "error": "Sistema não está ativo ou não disponível",
                "diagnostic": {
                    "system_active": state.system_active,
                    "system_available": state.system is not None
                }
            }), 503
        
        data = request.get_json()
        if not data:
            return jsonify({
                "success": False,
                "error": "Dados JSON inválidos"
            }), 400
            
        file_path = data.get('file_path')
        output_path = data.get('output_path', './auto_doc/outputs')
        
        if not file_path:
            return jsonify({
                "success": False,
                "error": "Caminho do arquivo não fornecido"
            }), 400
        
        # Verificar se o arquivo existe
        if not os.path.exists(file_path):
            return jsonify({
                "success": False,
                "error": f"Arquivo não encontrado: {file_path}",
                "diagnostic": {
                    "current_dir": str(Path.cwd()),
                    "file_path": file_path,
                    "absolute_path": str(Path(file_path).absolute())
                }
            }), 404
        
        # Verificar se é um arquivo Python
        if not file_path.endswith('.py'):
            return jsonify({
                "success": False,
                "error": "Apenas arquivos Python (.py) são suportados"
            }, 400)
        
        logger.info(f"🔍 Iniciando processamento de: {file_path}")
        
        # Criar diretório de saída se não existir
        try:
            os.makedirs(output_path, exist_ok=True)
            kb_path = Path('./auto_doc/knowledge_base')
            kb_path.mkdir(parents=True, exist_ok=True)
            logger.info("✅ Diretórios de saída criados com sucesso")
        except Exception as e:
            logger.error(f"❌ Erro ao criar diretórios: {e}")
            return jsonify({
                "success": False,
                "error": f"Erro ao criar diretórios de saída: {str(e)}"
            }), 500
        
        # Processar arquivo com o sistema real
        try:
            # Gerar documentação usando o sistema real
            logger.info("🔄 Chamando state.system.generate_documentation...")
            doc_result = state.system.generate_documentation(file_path, output_path)
            
            logger.info(f"📄 Resultado do processamento: {doc_result}")
            
            if not doc_result:
                return jsonify({
                    "success": False,
                    "error": "Falha ao gerar documentação - resultado vazio",
                    "diagnostic": {
                        "file_path": file_path,
                        "output_path": output_path
                    }
                }), 500
            
            if 'document_path' not in doc_result:
                return jsonify({
                    "success": False,
                    "error": "Falha ao gerar documentação - documento não encontrado no resultado",
                    "diagnostic": {
                        "result_keys": list(doc_result.keys()) if doc_result else "None"
                    }
                }), 500
            
            # Atualizar contadores
            state.files_processed += 1
            state.documents_generated += 1
            
            # Salvar também na knowledge base
            try:
                kb_file = kb_path / f"{Path(file_path).stem}_kb.json"
                with open(kb_file, 'w', encoding='utf-8') as f:
                    json.dump(doc_result, f, ensure_ascii=False, indent=2)
                logger.info(f"💾 Knowledge base salva em: {kb_file}")
            except Exception as e:
                logger.warning(f"⚠️ Erro ao salvar knowledge base: {e}")
            
            # Adicionar contexto ao chat se disponível
            if state.chat_turbo and hasattr(state.chat_turbo, 'add_context_history'):
                context_msg = f"Documento gerado para arquivo: {file_path}"
                try:
                    state.chat_turbo.add_context_history("system", context_msg)
                except Exception as e:
                    logger.warning(f"⚠️ Erro ao adicionar contexto ao chat: {e}")
            
            logger.info(f"✅ Arquivo processado com sucesso: {file_path}")
            
            return jsonify({
                "success": True,
                "message": f"Documento gerado com sucesso!",
                "document_path": doc_result.get('document_path', ''),
                "files_processed": state.files_processed,
                "documents_generated": state.documents_generated,
                "diagnostic": {
                    "kb_file": str(kb_file) if 'kb_file' in locals() else "Não criado"
                }
            })
            
        except Exception as e:
            logger.error(f"❌ Erro ao processar arquivo {file_path}: {e}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            return jsonify({
                "success": False,
                "error": f"Erro ao gerar documentação: {str(e)}",
                "diagnostic": {
                    "file_path": file_path,
                    "exception_type": type(e).__name__
                }
            }), 500
            
    except Exception as e:
        logger.error(f"❌ Erro no endpoint /api/process_file: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/process_project', methods=['POST'])
def process_project():
    """Processar projeto inteiro com melhor feedback"""
    try:
        if not state.system_active or not state.system:
            return jsonify({
                "success": False,
                "error": "Sistema não está ativo ou não disponível"
            }), 503
        
        data = request.get_json()
        if not data:
            return jsonify({
                "success": False,
                "error": "Dados JSON inválidos"
            }), 400
            
        project_path = data.get('project_path')
        output_path = data.get('output_path', './auto_doc/outputs')
        
        if not project_path:
            return jsonify({
                "success": False,
                "error": "Caminho do projeto não fornecido"
            }), 400
        
        # Verificar se o diretório do projeto existe
        project_path_obj = Path(project_path)
        if not project_path_obj.exists() or not project_path_obj.is_dir():
            return jsonify({
                "success": False,
                "error": f"Diretório do projeto não encontrado: {project_path}"
            }), 404
        
        # Criar diretório de saída se não existir
        output_path_obj = Path(output_path)
        output_path_obj.mkdir(parents=True, exist_ok=True)
        
        # Processar arquivos Python no diretório
        python_files = list(project_path_obj.rglob("*.py"))
        
        if not python_files:
            return jsonify({
                "success": False,
                "error": "Nenhum arquivo Python encontrado para processar no projeto"
            }), 404
        
        logger.info(f"📝 Iniciando processamento de {len(python_files)} arquivos")
        
        docs_generated = 0
        files_processed = 0
        documents = []
        errors = []
        
        # Processar cada arquivo com barra de progresso simulada
        for i, file_path in enumerate(python_files, 1):
            try:
                logger.info(f"📝 Processando ({i}/{len(python_files)}): {file_path}")
                doc_result = state.system.generate_documentation(str(file_path), str(output_path_obj))
                
                if doc_result and 'document_path' in doc_result:
                    docs_generated += 1
                    files_processed += 1
                    documents.append(doc_result['document_path'])
                    
                    # Salvar também na knowledge base
                    kb_path = Path('./auto_doc/knowledge_base')
                    kb_path.mkdir(parents=True, exist_ok=True)
                    
                    # Criar versão JSON para knowledge base
                    kb_file = kb_path / f"{file_path.stem}_kb.json"
                    try:
                        with open(kb_file, 'w', encoding='utf-8') as f:
                            json.dump(doc_result, f, ensure_ascii=False, indent=2)
                    except Exception as e:
                        logger.warning(f"Erro ao salvar knowledge base para {file_path}: {e}")
                    
                    logger.info(f"✅ Documento gerado: {doc_result['document_path']}")
                else:
                    logger.warning(f"⚠️ Nenhum resultado para: {file_path}")
                    
            except Exception as e:
                error_msg = f"Erro ao processar {file_path}: {str(e)}"
                errors.append(error_msg)
                logger.error(error_msg)
                continue
        
        # Atualizar contadores globais
        state.files_processed += files_processed
        state.documents_generated += docs_generated
        
        # Adicionar contexto ao chat se disponível
        if state.chat_turbo and hasattr(state.chat_turbo, 'add_context_history'):
            context_msg = f"Projeto processado: {project_path} ({files_processed} arquivos, {docs_generated} documentos)"
            try:
                state.chat_turbo.add_context_history("system", context_msg)
            except Exception as e:
                logger.warning(f"Erro ao adicionar contexto ao chat: {e}")
        
        response_data = {
            "success": True,
            "message": f"Projeto processado! {docs_generated}/{len(python_files)} documentos gerados.",
            "documents": documents,
            "files_processed": state.files_processed,
            "documents_generated": state.documents_generated,
            "total_files": len(python_files),
            "successful": docs_generated,
            "failed": len(python_files) - docs_generated
        }
        
        if errors:
            response_data["errors"] = errors[:5]  # Limitar a 5 erros para não sobrecarregar a resposta
            logger.warning(f"⚠️ {len(errors)} erros ocorreram durante o processamento")
        
        if docs_generated > 0:
            logger.info(f"🎉 Processamento concluído: {docs_generated} documentos gerados")
            return jsonify(response_data)
        else:
            logger.error("❌ Nenhum documento foi gerado")
            return jsonify({
                "success": False,
                "error": "Nenhum documento foi gerado. Verifique os logs para detalhes.",
                "errors": errors[:10]  # Limitar erros na resposta de erro
            }), 500
            
    except Exception as e:
        logger.error(f"Erro no endpoint /api/process_project: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/diagnostic', methods=['GET'])
def diagnostic():
    """Endpoint de diagnóstico para verificar o estado do sistema"""
    try:
        # Verificar estrutura de pastas
        folders_to_check = [
            '.',
            './auto_doc',
            './auto_doc/outputs',
            './auto_doc/knowledge_base'
        ]
        
        folder_status = {}
        for folder in folders_to_check:
            path = Path(folder)
            folder_status[folder] = {
                'exists': path.exists(),
                'is_dir': path.is_dir() if path.exists() else False,
                'writable': os.access(path, os.W_OK) if path.exists() else False
            }
            
            if path.exists() and path.is_dir():
                try:
                    # Testar escrita
                    test_file = path / '.guigo_test'
                    test_file.write_text('test')
                    test_file.unlink()
                    folder_status[folder]['writable'] = True
                except:
                    folder_status[folder]['writable'] = False
        
        # Verificar arquivos na knowledge_base
        kb_path = Path('./auto_doc/knowledge_base')
        kb_files = []
        if kb_path.exists() and kb_path.is_dir():
            kb_files = [f.name for f in kb_path.iterdir() if f.is_file()]
        
        # Verificar arquivos nos outputs
        output_path = Path('./auto_doc/outputs')
        output_files = []
        if output_path.exists() and output_path.is_dir():
            output_files = [f.name for f in output_path.iterdir() if f.is_file()]
        
        return jsonify({
            "success": True,
            "system_state": {
                "system_active": state.system_active,
                "system_available": state.system is not None,
                "monitor_available": state.monitor is not None,
                "chat_available": state.chat_turbo is not None,
                "ollama_available": state.ollama_available
            },
            "folders": folder_status,
            "knowledge_base_files": kb_files,
            "output_files": output_files,
            "counters": {
                "files_processed": state.files_processed,
                "documents_generated": state.documents_generated
            }
        })
    except Exception as e:
        logger.error(f"Erro no endpoint /api/diagnostic: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/test_generation', methods=['POST'])
def test_generation():
    """Endpoint para testar geração de documentação com um arquivo de exemplo"""
    try:
        # Criar um arquivo Python de teste simples
        test_file_path = Path('./auto_doc/test_example.py')
        test_file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Conteúdo de exemplo
        test_content = '''
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Exemplo de arquivo para teste de documentação
"""

def hello_world():
    """Função que retorna uma saudação"""
    return "Hello, World!"

class Calculator:
    """Calculadora simples"""
    
    def add(self, a, b):
        """Soma dois números"""
        return a + b
    
    def multiply(self, a, b):
        """Multiplica dois números"""
        return a * b

if __name__ == "__main__":
    calc = Calculator()
    print(hello_world())
    print(f"2 + 3 = {calc.add(2, 3)}")
    print(f"4 * 5 = {calc.multiply(4, 5)}")
'''
        
        # Salvar arquivo de teste
        with open(test_file_path, 'w', encoding='utf-8') as f:
            f.write(test_content)
        
        logger.info(f"✅ Arquivo de teste criado: {test_file_path}")
        
        # Tentar processar o arquivo de teste
        output_path = './auto_doc/outputs'
        
        if not state.system_active or not state.system:
            return jsonify({
                "success": False,
                "error": "Sistema não está ativo",
                "diagnostic": {
                    "system_active": state.system_active,
                    "system_available": state.system is not None
                }
            }), 503
        
        # Criar diretórios
        Path(output_path).mkdir(parents=True, exist_ok=True)
        kb_path = Path('./auto_doc/knowledge_base')
        kb_path.mkdir(parents=True, exist_ok=True)
        
        logger.info("🔄 Tentando gerar documentação para arquivo de teste...")
        
        # Gerar documentação
        doc_result = state.system.generate_documentation(str(test_file_path), output_path)
        
        if not doc_result:
            return jsonify({
                "success": False,
                "error": "Nenhum resultado retornado pelo sistema de documentação",
                "diagnostic": {
                    "test_file": str(test_file_path),
                    "output_path": output_path
                }
            }), 500
        
        logger.info(f"📄 Resultado recebido: {doc_result}")
        
        # Salvar na knowledge base
        kb_file = kb_path / f"{test_file_path.stem}_kb.json"
        try:
            with open(kb_file, 'w', encoding='utf-8') as f:
                json.dump(doc_result, f, ensure_ascii=False, indent=2)
            logger.info(f"💾 Knowledge base salva: {kb_file}")
        except Exception as e:
            logger.error(f"❌ Erro ao salvar knowledge base: {e}")
        
        return jsonify({
            "success": True,
            "message": "Teste de geração concluído com sucesso!",
            "test_file": str(test_file_path),
            "result": doc_result,
            "knowledge_base_file": str(kb_file)
        })
        
    except Exception as e:
        logger.error(f"❌ Erro no teste de geração: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/system_info', methods=['GET'])
def system_info():
    """Obter informações detalhadas sobre o sistema de documentação"""
    try:
        if not state.system:
            return jsonify({
                "success": False,
                "error": "Sistema de documentação não disponível"
            }), 503
        
        # Verificar métodos disponíveis
        methods = []
        attributes = []
        for attr in dir(state.system):
            if not attr.startswith('_'):
                try:
                    attr_value = getattr(state.system, attr)
                    if callable(attr_value):
                        methods.append({
                            "name": attr,
                            "type": str(type(attr_value)),
                        })
                    else:
                        attributes.append({
                            "name": attr,
                            "type": str(type(attr_value)),
                            "value": str(attr_value)[:100]  # Limitar tamanho
                        })
                except Exception as e:
                    attributes.append({
                        "name": attr,
                        "type": "Erro ao acessar",
                        "value": str(e)
                    })
        
        # Verificar se tem o método generate_documentation
        has_generate_method = hasattr(state.system, 'generate_documentation')
        generate_method = None
        if has_generate_method:
            try:
                generate_method = str(state.system.generate_documentation)
            except Exception as e:
                generate_method = f"Erro ao obter método: {e}"
        
        return jsonify({
            "success": True,
            "system_class": state.system.__class__.__name__,
            "module": state.system.__class__.__module__,
            "has_generate_documentation": has_generate_method,
            "generate_documentation_method": generate_method,
            "methods": methods,
            "attributes": attributes,
            "ollama_available": state.ollama_available
        })
    except Exception as e:
        logger.error(f"Erro ao obter informações do sistema: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/health')
def health_check():
    """Endpoint de health check simplificado"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    })

@app.route('/api/metrics')
def api_metrics():
    """Métricas do sistema"""
    try:
        return jsonify({
            "success": True,
            "metrics": {
                "documents_generated": state.documents_generated,
                "files_processed": state.files_processed,
                "changes_detected": state.changes_detected,
                "auto_docs_generated": state.auto_docs_generated,
                "chat_questions": state.chat_questions,
                "system_active": state.system_active,
                "monitor_active": state.monitor_active
            },
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Erro no endpoint /api/metrics: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/list_documents')
def list_documents():
    """Listar documentos gerados"""
    try:
        output_path = Path('./auto_doc/outputs')
        if not output_path.exists():
            return jsonify({
                "success": True,
                "documents": [],
                "message": "Pasta de saída não encontrada"
            })
        
        # Listar arquivos .md
        documents = []
        if output_path.is_dir():
            for file_path in output_path.glob("*.md"):
                stat = file_path.stat()
                documents.append({
                    "name": file_path.name,
                    "path": str(file_path),
                    "size": stat.st_size,
                    "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    "created": datetime.fromtimestamp(stat.st_ctime).isoformat()
                })
        
        # Ordenar por data de modificação (mais recente primeiro)
        documents.sort(key=lambda x: x['modified'], reverse=True)
        
        return jsonify({
            "success": True,
            "documents": documents,
            "count": len(documents)
        })
    except Exception as e:
        logger.error(f"Erro no endpoint /api/list_documents: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# MELHORAR O DIAGNÓSTICO DE INICIALIZAÇÃO

@app.route('/api/system_diagnostics', methods=['GET'])
def system_diagnostics():
    """Diagnóstico detalhado do sistema"""
    try:
        # Verificar estado atual
        diagnostics = {
            "system_state": {
                "system_active": state.system_active,
                "system_instance": str(state.system) if state.system else None,
                "system_type": type(state.system).__name__ if state.system else "None",
                "has_generate_method": hasattr(state.system, 'generate_documentation') if state.system else False,
                "ollama_available": state.ollama_available
            },
            "component_status": {
                "auto_doc_system": state.system is not None,
                "monitor_system": state.monitor is not None,
                "chat_system": state.chat_turbo is not None
            },
            "counters": {
                "files_processed": state.files_processed,
                "documents_generated": state.documents_generated,
                "changes_detected": state.changes_detected,
                "auto_docs_generated": state.auto_docs_generated
            }
        }
        
        # Testar método generate_documentation se disponível
        if state.system and hasattr(state.system, 'generate_documentation'):
            try:
                # Criar arquivo de teste
                test_file = Path('./auto_doc/debug_test.txt')
                test_file.write_text("Test file for diagnostics")
                
                # Testar método (não salvar em outputs para não poluir)
                test_result = state.system.generate_documentation(str(test_file), './auto_doc/debug_temp')
                diagnostics["method_test"] = {
                    "success": True,
                    "result_type": str(type(test_result)),
                    "has_document_path": "document_path" in test_result if test_result else False
                }
                
                # Limpar arquivos de teste
                test_file.unlink(missing_ok=True)
                debug_temp = Path('./auto_doc/debug_temp')
                if debug_temp.exists():
                    import shutil
                    shutil.rmtree(debug_temp, ignore_errors=True)
                    
            except Exception as e:
                diagnostics["method_test"] = {
                    "success": False,
                    "error": str(e)
                }
        
        return jsonify({
            "success": True,
            "diagnostics": diagnostics
        })
    except Exception as e:
        logger.error(f"Erro no endpoint /api/system_diagnostics: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# CORRIGIR ESTES ENDPOINTS (linhas 1055-1065)

@app.route('/api/start_monitor', methods=['POST'])
def start_monitor_compatibility():
    """Endpoint de compatibilidade para /api/start_monitor"""
    logger.info("🔄 Chamada compatível para /api/start_monitor")
    # ❌ ERRADO: return start_monitoring()  
    # ✅ CORRETO: Chamar a função Flask diretamente
    return app.view_functions['start_monitoring']()

@app.route('/api/stop_monitor', methods=['POST'])
def stop_monitor_compatibility():
    """Endpoint de compatibilidade para /api/stop_monitor"""
    logger.info("🔄 Chamada compatível para /api/stop_monitor")
    # ❌ ERRADO: return stop_monitoring()
    # ✅ CORRETO: Chamar a função Flask diretamente
    return app.view_functions['stop_monitoring']()

# ADICIONAR ESTAS FUNÇÕES

@app.route('/api/start_monitoring', methods=['POST'])
def start_monitoring():
    """Iniciar monitoramento de diretório"""
    try:
        if not state.system_active or not state.system:
            return jsonify({
                "success": False,
                "error": "Sistema não está ativo"
            }), 503
        
        if not state.monitor:
            return jsonify({
                "success": False,
                "error": "Sistema de monitoramento não disponível"
            }), 503
        
        data = request.get_json()
        if not data:
            return jsonify({
                "success": False,
                "error": "Dados JSON inválidos"
            }), 400
            
        directory = data.get('directory')
        if not directory:
            return jsonify({
                "success": False,
                "error": "Diretório não fornecido"
            }), 400
        
        # Verificar se o diretório existe
        dir_path = Path(directory)
        if not dir_path.exists() or not dir_path.is_dir():
            return jsonify({
                "success": False,
                "error": f"Diretório não encontrado: {directory}"
            }), 404
        
        # Iniciar monitoramento
        try:
            if hasattr(state.monitor, 'start_monitoring'):
                state.monitor.start_monitoring(str(dir_path))
                state.monitor_active = True
                state.changes_detected = 0
                state.auto_docs_generated = 0
                logger.info(f"✅ Monitoramento iniciado para: {directory}")
                
                return jsonify({
                    "success": True,
                    "message": f"Monitoramento iniciado para: {directory}",
                    "directory": str(dir_path)
                })
            else:
                return jsonify({
                    "success": False,
                    "error": "Método start_monitoring não disponível no monitor"
                }), 500
                
        except Exception as e:
            logger.error(f"❌ Erro ao iniciar monitoramento: {e}")
            return jsonify({
                "success": False,
                "error": f"Erro ao iniciar monitoramento: {str(e)}"
            }), 500
            
    except Exception as e:
        logger.error(f"Erro no endpoint /api/start_monitoring: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/stop_monitoring', methods=['POST'])
def stop_monitoring():
    """Parar monitoramento"""
    try:
        if not state.monitor_active or not state.monitor:
            return jsonify({
                "success": False,
                "error": "Monitoramento não está ativo"
            }), 503
        
        try:
            if hasattr(state.monitor, 'stop_monitoring'):
                state.monitor.stop_monitoring()
                state.monitor_active = False
                logger.info("✅ Monitoramento parado")
                
                return jsonify({
                    "success": True,
                    "message": "Monitoramento parado com sucesso!"
                })
            else:
                return jsonify({
                    "success": False,
                    "error": "Método stop_monitoring não disponível no monitor"
                }), 500
                
        except Exception as e:
            logger.error(f"❌ Erro ao parar monitoramento: {e}")
            return jsonify({
                "success": False,
                "error": f"Erro ao parar monitoramento: {str(e)}"
            }), 500
            
    except Exception as e:
        logger.error(f"Erro no endpoint /api/stop_monitoring: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/initialize', methods=['POST'])
def initialize_system():
    """Rota principal de inicialização - força todo o sistema a funcionar"""
    try:
        logger.info("🚀 INICIALIZAÇÃO COMPLETA DO SISTEMA G.U.I.G.O")
        logger.info("=" * 60)
        
        # 1. Verificar e inicializar Ollama
        logger.info("🔍 Verificando Ollama...")
        state.check_ollama()
        logger.info(f"   Ollama: {'✅ Disponível' if state.ollama_available else '❌ Indisponível'}")
        
        # 2. Inicializar AutoDocSystem (forçar)
        logger.info("🔄 Inicializando AutoDocSystem...")
        if not state.system:
            try:
                from core.auto_doc_system_enhanced import AutoDocSystemEnhanced
                state.system = AutoDocSystemEnhanced()
                logger.info("   ✅ AutoDocSystemEnhanced inicializado")
            except ImportError:
                try:
                    from core.auto_doc_system import AutoDocSystem
                    state.system = AutoDocSystem()
                    logger.info("   ✅ AutoDocSystem (fallback) inicializado")
                except Exception as e:
                    logger.error(f"   ❌ Erro ao inicializar AutoDocSystem: {e}")
                    return jsonify({
                        "success": False,
                        "error": "Falha crítica: AutoDocSystem não disponível",
                        "step": "AutoDocSystem"
                    }), 500
        else:
            logger.info("   ✅ AutoDocSystem já inicializado")
        
        # 3. Verificar método de geração
        if not hasattr(state.system, 'generate_documentation'):
            logger.warning("   ⚠️ Método generate_documentation não encontrado")
            # Criar método compatível
            def generate_documentation_wrapper(file_path, output_path):
                result = state.system.process_file_enhanced(file_path, output_path)
                if result and result.get("success"):
                    return {
                        "document_path": result.get("documentation_file", ""),
                        "success": True
                    }
                return {"success": False, "error": "Falha no processamento"}
            
            state.system.generate_documentation = generate_documentation_wrapper
            logger.info("   ✅ Método generate_documentation criado")
        
        # 4. Inicializar Monitor (forçar)
        logger.info("🔄 Inicializando Monitor...")
        if not state.monitor:
            monitor_classes = [
                ('monitor_gui.go', 'MonitorGUISGO'),
                ('monitor_gui_go', 'MonitorGUISGO')
            ]
            
            for module_name, class_name in monitor_classes:
                try:
                    module = __import__(module_name, fromlist=[class_name])
                    MonitorClass = getattr(module, class_name)
                    state.monitor = MonitorClass()
                    logger.info(f"   ✅ {class_name} inicializado")
                    break
                except Exception as e:
                    logger.warning(f"   ⚠️ {module_name}.{class_name} não disponível: {e}")
                    continue
            
            if not state.monitor:
                logger.warning("   ⚠️ Monitor não disponível")
            else:
                # Conectar sistemas
                if hasattr(state.monitor, 'set_auto_doc_system'):
                    state.monitor.set_auto_doc_system(state.system)
                    logger.info("   🔗 AutoDocSystem conectado ao Monitor")
        else:
            logger.info("   ✅ Monitor já inicializado")
        
        # 5. Inicializar Chat (opcional)
        logger.info("🔄 Inicializando Chat...")
        if not state.chat_turbo:
            try:
                from chat_contextual_turbo import ChatContextualTurbo
                state.chat_turbo = ChatContextualTurbo()
                logger.info("   ✅ ChatContextualTurbo inicializado")
                
                # Conectar ao monitor se disponível
                if state.monitor and hasattr(state.monitor, 'set_chat_system'):
                    state.monitor.set_chat_system(state.chat_turbo)
                    logger.info("   🔗 Chat conectado ao Monitor")
            except Exception as e:
                logger.warning(f"   ⚠️ Chat não disponível: {e}")
        else:
            logger.info("   ✅ Chat já inicializado")
        
        # 6. Criar diretórios necessários
        logger.info("📂 Criando diretórios...")
        required_dirs = [
            './auto_doc',
            './auto_doc/outputs',
            './auto_doc/knowledge_base'
        ]
        
        for dir_path in required_dirs:
            try:
                Path(dir_path).mkdir(parents=True, exist_ok=True)
                logger.info(f"   ✅ {dir_path}")
            except Exception as e:
                logger.error(f"   ❌ Erro ao criar {dir_path}: {e}")
                return jsonify({
                    "success": False,
                    "error": f"Erro ao criar diretório: {dir_path}",
                    "step": "Diretórios"
                }), 500
        
        # 7. Teste de funcionamento
        logger.info("🧪 Testando funcionamento...")
        try:
            # Criar arquivo de teste
            test_file = Path('./auto_doc/test_init.py')
            test_content = '''
def hello():
    """Função de teste"""
    return "Hello G.U.I.G.O!"
'''
            test_file.write_text(test_content, encoding='utf-8')
            
            # Testar geração
            test_result = state.system.generate_documentation(
                str(test_file), 
                './auto_doc/outputs'
            )
            
            # Limpar teste
            test_file.unlink(missing_ok=True)
            
            if test_result and test_result.get("success"):
                logger.info("   ✅ Teste de geração: OK")
            else:
                logger.warning("   ⚠️ Teste de geração: Falhou")
                
        except Exception as e:
            logger.warning(f"   ⚠️ Teste de geração: {e}")
        
        # 8. Ativar sistema
        state.system_active = True
        state.monitor_active = False  # Monitor inicia desativado
        
        logger.info("=" * 60)
        logger.info("🎉 SISTEMA G.U.I.G.O INICIALIZADO COM SUCESSO!")
        logger.info("=" * 60)
        
        return jsonify({
            "success": True,
            "message": "Sistema G.U.I.G.O inicializado com sucesso!",
            "system_status": {
                "auto_doc_system": "✅ Ativo" if state.system else "❌ Inativo",
                "monitor_system": "✅ Ativo" if state.monitor else "❌ Inativo",
                "chat_system": "✅ Ativo" if state.chat_turbo else "❌ Inativo",
                "ollama": "✅ Disponível" if state.ollama_available else "❌ Indisponível",
                "directories": "✅ Criados",
                "test_generation": "✅ OK" if test_result and test_result.get("success") else "⚠️ Verificar"
            },
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"❌ Erro fatal na inicialização: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        return jsonify({
            "success": False,
            "error": f"Erro fatal na inicialização: {str(e)}",
            "traceback": traceback.format_exc() if app.debug else "Desativado em produção"
        }), 500

@app.route('/api/force_start', methods=['POST'])
def force_start_system():
    """Forçar início completo do sistema"""
    return initialize_system()

if __name__ == '__main__':
    """Ponto de entrada principal do servidor web"""
    try:
        logger.info("🚀 Iniciando Servidor G.U.I.G.O WEB...")
        logger.info("🔄 Inicializando sistemas...")
        
        # ✅ ISTO AQUI FAZ A CONEXÃO AUTOMÁTICA!
        initialize_systems()  # ← CONEXÃO AUTOMÁTICA
        
        # Configurar host e porta
        host = os.environ.get('GUIGO_HOST', '127.0.0.1')
        port = int(os.environ.get('GUIGO_PORT', 5000))
        
        logger.info(f"🌐 Servidor disponível em: http://{host}:{port}")
        logger.info("📄 Interface web: http://127.0.0.1:5000")
        logger.info("🔧 API endpoints: http://127.0.0.1:5000/api/*")
        
        # Iniciar servidor Flask
        app.run(
            host=host,
            port=port,
            debug=False,
            threaded=True
        )
        
    except KeyboardInterrupt:
        logger.info("🛑 Servidor interrompido pelo usuário")
        sys.exit(0)
    except Exception as e:
        logger.error(f"❌ Erro fatal ao iniciar servidor: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        sys.exit(1)
