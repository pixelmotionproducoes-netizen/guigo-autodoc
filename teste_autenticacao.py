#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔍 TESTE DE AUTENTICAÇÃO - ENDPOINT /api/metrics
===============================================
Testa se o endpoint requer autenticação
"""

import requests
import json

def testar_autenticacao():
    """Testar autenticação no endpoint /api/metrics"""
    
    base_url = "http://localhost:5000"
    
    print("🔍 TESTANDO AUTENTICAÇÃO EM /api/metrics")
    print("="*60)
    
    # Teste 1: Acesso sem autenticação
    print("\n📝 Teste 1: Acesso SIMPLES (sem autenticação)")
    try:
        response = requests.get(f"{base_url}/api/metrics", timeout=5)
        print(f"   Status: {response.status_code}")
        print(f"   Resposta: {response.text[:100]}...")
        
        if response.status_code == 401:
            print("   ❌ Acesso negado - Precisa de autenticação")
        elif response.status_code == 200:
            print("   ✅ Acesso permitido - Sem autenticação necessária")
            
    except Exception as e:
        print(f"   ⚠️ Erro: {e}")
    
    # Teste 2: Com cabeçalho Authorization
    print("\n📝 Teste 2: Com cabeçalho Authorization")
    headers = {"Authorization": "Bearer guigo_mestre_universo_2024"}
    try:
        response = requests.get(f"{base_url}/api/metrics", headers=headers, timeout=5)
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            print("   ✅ Funcionou com Authorization!")
            data = response.json()
            print(f"   📊 Métricas: {json.dumps(data, indent=2)}")
            
    except Exception as e:
        print(f"   ⚠️ Erro: {e}")
    
    # Teste 3: Com cabeçalho X-API-Key
    print("\n📝 Teste 3: Com cabeçalho X-API-Key")
    headers = {"X-API-Key": "guigo_mestre_universo_2024"}
    try:
        response = requests.get(f"{base_url}/api/metrics", headers=headers, timeout=5)
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            print("   ✅ Funcionou com X-API-Key!")
            
    except Exception as e:
        print(f"   ⚠️ Erro: {e}")
    
    # Teste 4: Outros endpoints para comparação
    print("\n📝 Teste 4: Comparar com outros endpoints")
    endpoints = ["/api/status", "/api/health", "/api/list_documents"]
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"{base_url}{endpoint}", timeout=3)
            print(f"   {endpoint}: Status {response.status_code}")
        except Exception as e:
            print(f"   {endpoint}: Erro {e}")

def verificar_middleware_direto():
    """Verificar middleware analisando o código"""
    print("\n" + "="*60)
    print("🔍 ANALISANDO CÓDIGO DO MIDDLEWARE")
    print("="*60)
    
    # Padrões comuns de middleware
    padroes_middleware = [
        "before_request",
        "after_request", 
        "check_auth",
        "authenticate",
        "authorization",
        "api_key",
        "require_auth"
    ]
    
    try:
        with open('web_gui.go.py', 'r', encoding='utf-8') as f:
            linhas = f.readlines()
        
        encontrou_middleware = False
        
        for i, linha in enumerate(linhas, 1):
            if any(padrao in linha.lower() for padrao in padroes_middleware):
                print(f"\n📌 Linha {i}: {linha.strip()}")
                
                # Mostrar contexto
                inicio = max(1, i-2)
                fim = min(len(linhas), i+2)
                for j in range(inicio, fim+1):
                    prefixo = ">>>" if j == i else "   "
                    print(f"   {prefixo} {j}: {linhas[j-1].rstrip()}")
                
                encontrou_middleware = True
        
        if not encontrou_middleware:
            print("✅ Nenhum middleware de autenticação encontrado explicitamente")
            
    except Exception as e:
        print(f"⚠️ Erro ao analisar código: {e}")

def sugerir_solucao_definitiva():
    """Sugerir solução definitiva"""
    print("\n" + "="*60)
    print("🔧 SOLUÇÃO DEFINITIVA")
    print("="*60)
    
    print("\n📋 BASEADO NOS TESTES, ESCOLHA UMA OPÇÃO:")
    
    print("\n1️⃣ SE /api/metrics RETORNAR 401:")
    print("   Adicione este cabeçalho nos seus requests:")
    print("   curl -H \"Authorization: Bearer guigo_mestre_universo_2024\" http://localhost:5000/api/metrics")
    
    print("\n2️⃣ SE QUISER REMOVER A AUTENTICAÇÃO:")
    print("   Execute este comando para criar uma versão sem autenticação:")
    
    comando_patch = '''
import re

with open("web_gui.go.py", "r", encoding="utf-8") as f:
    content = f.read()

# Remover qualquer verificação de autenticação para /api/metrics
new_content = re.sub(
    r'(@app\\.before_request.*?def.*?check_auth.*?:.*?if.*?request\\.path.*?==.*?[\'\\"]/api/metrics[\'\\"].*?:.*?return.*?jsonify.*?\\{.*?\\}.*?,.*?401)',
    r'# \\1  # Comentado para desenvolvimento',
    content,
    flags=re.DOTALL | re.IGNORECASE
)

with open("web_gui.go.py", "w", encoding="utf-8") as f:
    f.write(new_content)

print("✅ Autenticação removida de /api/metrics")
'''
    
    print("   Crie um arquivo remove_auth.py com o conteúdo acima e execute")
    
    print("\n3️⃣ USE ENDPOINTS ALTERNATIVOS:")
    print("   • /api/status - Status do sistema (sem autenticação)")
    print("   • /api/health - Saúde do servidor")
    print("   • /api/diagnostic - Diagnóstico completo")

if __name__ == "__main__":
    testar_autenticacao()
    verificar_middleware_direto()
    sugerir_solucao_definitiva()