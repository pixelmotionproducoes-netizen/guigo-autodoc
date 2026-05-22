#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🧪 TESTE DE FUNCIONALIDADES G.U.I.G.O
====================================
Teste automatizado para verificar o funcionamento do sistema
"""

import os
import sys
import json
import requests
import time
from pathlib import Path

def test_guigo_system():
    """Teste completo do sistema G.U.I.G.O"""
    base_url = "http://localhost:5000"
    
    print("🧪 INICIANDO TESTE DO SISTEMA G.U.I.G.O")
    print("=" * 50)
    
    # 1. Testar conexão com o servidor
    try:
        response = requests.get(f"{base_url}/api/health", timeout=5)
        if response.status_code == 200:
            print("✅ Servidor está respondendo")
        else:
            print(f"❌ Servidor retornou status: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Não foi possível conectar ao servidor")
        print("💡 Verifique se o servidor está rodando em http://localhost:5000")
        return False
    except Exception as e:
        print(f"❌ Erro ao conectar ao servidor: {e}")
        return False
    
    # 2. Testar status do sistema
    try:
        response = requests.get(f"{base_url}/api/status")
        if response.status_code == 200:
            status_data = response.json()
            print("✅ Endpoint de status funcionando")
            print(f"   Sistema ativo: {status_data.get('system_active', False)}")
            print(f"   Ollama disponível: {status_data.get('ollama_available', False)}")
        else:
            print(f"❌ Erro no endpoint de status: {response.status_code}")
    except Exception as e:
        print(f"❌ Erro ao testar status: {e}")
    
    # 3. Testar diagnóstico do sistema
    try:
        response = requests.get(f"{base_url}/api/diagnostic")
        if response.status_code == 200:
            diag_data = response.json()
            if diag_data.get('success'):
                print("✅ Diagnóstico do sistema realizado")
                folders = diag_data.get('folders', {})
                for folder, status in folders.items():
                    if status.get('exists') and status.get('writable'):
                        print(f"   ✅ Pasta {folder}: OK")
                    else:
                        print(f"   ⚠️  Pasta {folder}: Problemas")
            else:
                print(f"❌ Diagnóstico falhou: {diag_data.get('error')}")
        else:
            print(f"❌ Erro no diagnóstico: {response.status_code}")
    except Exception as e:
        print(f"❌ Erro ao testar diagnóstico: {e}")
    
    # 4. Iniciar sistema
    try:
        response = requests.post(f"{base_url}/api/start_system")
        if response.status_code == 200:
            start_data = response.json()
            if start_data.get('success'):
                print("✅ Sistema iniciado com sucesso")
            else:
                print(f"⚠️  Sistema não iniciado: {start_data.get('error')}")
        else:
            print(f"❌ Erro ao iniciar sistema: {response.status_code}")
    except Exception as e:
        print(f"❌ Erro ao iniciar sistema: {e}")
    
    # 5. Testar geração com arquivo de exemplo
    try:
        response = requests.post(f"{base_url}/api/test_generation")
        if response.status_code == 200:
            test_data = response.json()
            if test_data.get('success'):
                print("✅ Teste de geração realizado com sucesso")
                print(f"   Arquivo de teste: {test_data.get('test_file')}")
                print(f"   Arquivo KB: {test_data.get('knowledge_base_file')}")
            else:
                print(f"❌ Teste de geração falhou: {test_data.get('error')}")
        elif response.status_code == 503:
            print("⚠️  Sistema não está ativo para teste de geração")
        else:
            print(f"❌ Erro no teste de geração: {response.status_code}")
    except Exception as e:
        print(f"❌ Erro ao testar geração: {e}")
    
    # 6. Verificar arquivos gerados
    try:
        # Verificar pasta knowledge_base
        kb_path = Path('./auto_doc/knowledge_base')
        if kb_path.exists():
            kb_files = list(kb_path.glob('*.json'))
            if kb_files:
                print(f"✅ Arquivos na knowledge_base: {len(kb_files)} encontrado(s)")
                for kb_file in kb_files[:3]:  # Mostrar até 3 arquivos
                    print(f"   - {kb_file.name}")
            else:
                print("⚠️  Nenhum arquivo encontrado na knowledge_base")
        else:
            print("❌ Pasta knowledge_base não existe")
            
        # Verificar pasta outputs
        output_path = Path('./auto_doc/outputs')
        if output_path.exists():
            output_files = list(output_path.glob('*.md'))
            if output_files:
                print(f"✅ Arquivos de saída: {len(output_files)} encontrado(s)")
                for output_file in output_files[:3]:  # Mostrar até 3 arquivos
                    print(f"   - {output_file.name}")
            else:
                print("⚠️  Nenhum arquivo de saída encontrado")
        else:
            print("❌ Pasta outputs não existe")
            
    except Exception as e:
        print(f"❌ Erro ao verificar arquivos gerados: {e}")
    
    # 7. Testar processamento de arquivo específico (se houver arquivos .py)
    try:
        # Procurar arquivos Python no projeto
        project_files = list(Path('.').rglob("*.py"))
        if project_files:
            # Escolher um arquivo para teste (excluindo o próprio teste)
            test_files = [f for f in project_files if 'test' not in f.name.lower() and f.name != 'test_guigo.py']
            if test_files:
                test_file = test_files[0]
                print(f"📝 Testando processamento de: {test_file}")
                
                payload = {
                    "file_path": str(test_file),
                    "output_path": "./auto_doc/outputs"
                }
                
                response = requests.post(f"{base_url}/api/process_file", json=payload)
                if response.status_code == 200:
                    process_data = response.json()
                    if process_data.get('success'):
                        print("✅ Processamento de arquivo realizado")
                        print(f"   Documento: {process_data.get('document_path')}")
                    else:
                        print(f"❌ Processamento falhou: {process_data.get('error')}")
                else:
                    print(f"❌ Erro no processamento: {response.status_code}")
            else:
                print("⚠️  Nenhum arquivo Python adequado encontrado para teste")
        else:
            print("⚠️  Nenhum arquivo Python encontrado no projeto")
            
    except Exception as e:
        print(f"❌ Erro ao testar processamento de arquivo: {e}")
    
    print("\n" + "=" * 50)
    print("🏁 TESTE CONCLUÍDO")
    return True

def create_sample_project():
    """Criar um projeto de exemplo para testes"""
    try:
        # Criar estrutura de pastas
        sample_path = Path('./auto_doc/sample_project')
        sample_path.mkdir(parents=True, exist_ok=True)
        
        # Criar arquivos de exemplo
        files_content = {
            'main.py': '''
#!/usr/bin/env python3
"""
Aplicação principal de exemplo
"""

from utils import calculator
from models import user

def main():
    """Função principal"""
    print("Iniciando aplicação...")
    calc = calculator.Calculator()
    result = calc.add(2, 3)
    print(f"Resultado: {result}")

if __name__ == "__main__":
    main()
''',
            'utils/calculator.py': '''
#!/usr/bin/env python3
"""
Módulo de cálculos utilitários
"""

class Calculator:
    """Calculadora simples"""
    
    def add(self, a, b):
        """Soma dois números"""
        return a + b
    
    def subtract(self, a, b):
        """Subtrai dois números"""
        return a - b
    
    def multiply(self, a, b):
        """Multiplica dois números"""
        return a * b
    
    def divide(self, a, b):
        """Divide dois números"""
        if b != 0:
            return a / b
        else:
            raise ValueError("Divisão por zero")
''',
            'models/user.py': '''
#!/usr/bin/env python3
"""
Modelo de usuário
"""

class User:
    """Representa um usuário do sistema"""
    
    def __init__(self, name, email):
        """Inicializa um usuário"""
        self.name = name
        self.email = email
        self.active = True
    
    def activate(self):
        """Ativa o usuário"""
        self.active = True
    
    def deactivate(self):
        """Desativa o usuário"""
        self.active = False
    
    def get_info(self):
        """Retorna informações do usuário"""
        return {
            'name': self.name,
            'email': self.email,
            'active': self.active
        }
'''
        }
        
        # Criar arquivos
        for file_path, content in files_content.items():
            full_path = sample_path / file_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content.strip())
        
        print(f"✅ Projeto de exemplo criado em: {sample_path}")
        return str(sample_path)
        
    except Exception as e:
        print(f"❌ Erro ao criar projeto de exemplo: {e}")
        return None

if __name__ == "__main__":
    print("🚀 EXECUTANDO TESTE DO SISTEMA G.U.I.G.O")
    print("=" * 60)
    
    # Criar projeto de exemplo
    sample_project = create_sample_project()
    
    # Executar testes
    test_guigo_system()
    
    print("\n💡 Dicas para depuração:")
    print("   1. Verifique os logs do servidor para erros detalhados")
    print("   2. Confirme que o Ollama está instalado e rodando")
    print("   3. Verifique as permissões das pastas")
    print("   4. Teste endpoints individuais via navegador ou curl")