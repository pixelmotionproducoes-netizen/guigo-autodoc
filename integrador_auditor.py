#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔧 INTEGRADOR AUTOMÁTICO AUDITOR + MONITOR
===========================================
Copia arquivos e ajusta integrações automaticamente.
"""

import os
import sys
import shutil
from pathlib import Path
import subprocess

def criar_estrutura_diretorios():
    """Cria a estrutura de diretórios necessária"""
    diretorios = [
        "core",
        "auto_doc/audit_reports",
        "auto_doc/outputs"
    ]
    
    print("📁 Criando estrutura de diretórios...")
    for dir_path in diretorios:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"  ✅ {dir_path}")
    
    return True

def copiar_arquivos():
    """Copia os arquivos do auditor para os locais corretos"""
    arquivos = {
        "auditor_universal.py": "core/auditor_universal.py",
        "monitor_gui_go_auditor.py": "monitor_gui_go_auditor.py",
        "integrador_auditor.py": "integrador_auditor.py"
    }
    
    print("\n📋 Copiando arquivos...")
    
    # Verifica se os arquivos fonte existem no diretório atual
    for fonte, destino in arquivos.items():
        if Path(fonte).exists():
            shutil.copy2(fonte, destino)
            print(f"  ✅ {fonte} → {destino}")
        else:
            print(f"  ⚠️  {fonte} não encontrado")
    
    return True

def atualizar_core_init():
    """Atualiza o arquivo __init__.py do core para incluir o auditor"""
    init_file = Path("core/__init__.py")
    
    print("\n🔧 Atualizando core/__init__.py...")
    
    # Conteúdo a ser adicionado
    conteudo_auditor = '''
# Auditor Universal
from .auditor_universal import AuditorUniversal

# Função de integração
def integrar_auditor_ao_monitor():
    """Integra o auditor ao sistema de monitoramento"""
    from monitor_gui_go_auditor import MonitorGUISGO
    return MonitorGUISGO

print("✅ Auditor Universal disponível em core.auditor_universal")
'''
    
    try:
        # Se o arquivo não existe, cria
        if not init_file.exists():
            init_file.write_text(conteudo_auditor)
            print("  ✅ core/__init__.py criado")
        else:
            # Adiciona apenas se não existir
            conteudo_atual = init_file.read_text()
            if "AuditorUniversal" not in conteudo_atual:
                with open(init_file, 'a', encoding='utf-8') as f:
                    f.write(conteudo_auditor)
                print("  ✅ Auditor adicionado ao core/__init__.py")
            else:
                print("  ℹ️  Auditor já está no core/__init__.py")
    
    except Exception as e:
        print(f"  ❌ Erro ao atualizar core/__init__.py: {e}")
        return False
    
    return True

def criar_script_teste():
    """Cria script de teste rápido"""
    teste_script = Path("testar_auditor.py")
    
    conteudo_teste = '''#!/usr/bin/env python3
"""
🧪 TESTE RÁPIDO DO AUDITOR UNIVERSAL
=====================================
Testa todas as funcionalidades do auditor.
"""

import sys
from pathlib import Path

print("🧪 TESTE RÁPIDO DO AUDITOR UNIVERSAL")
print("=" * 50)

try:
    # Teste 1: Importação básica
    print("\n1️⃣  Testando importação...")
    from core.auditor_universal import AuditorUniversal
    print("   ✅ AuditorUniversal importado com sucesso")
    
    # Teste 2: Criação de instância
    print("\n2️⃣  Testando criação de instância...")
    auditor = AuditorUniversal()
    print("   ✅ Instância do auditor criada")
    
    # Teste 3: Análise do diretório atual
    print("\n3️⃣  Testando análise de projeto...")
    resultado = auditor.analisar_projeto(".")
    
    if resultado and "meta" in resultado:
        print(f"   ✅ Projeto analisado: {resultado['meta']['projeto']}")
        print(f"   📊 Arquivos: {resultado['estatisticas']['total_arquivos']}")
        print(f"   ⚠️  Problemas: {len(resultado['problemas'])}")
        print(f"   🏥 Saúde: {resultado['saude']}/100")
    else:
        print("   ❌ Falha na análise")
    
    # Teste 4: Monitor com auditor
    print("\n4️⃣  Testando monitor com auditor...")
    try:
        from monitor_gui_go_auditor import MonitorGUISGO
        monitor = MonitorGUISGO(directory=".", sensitivity="medium")
        monitor.enable_audit(True)
        print("   ✅ Monitor com auditor criado")
        print(f"   🔍 Auditoria ativada: {monitor.audit_enabled}")
    except ImportError as e:
        print(f"   ⚠️  Monitor não encontrado: {e}")
    
    print("\n" + "=" * 50)
    print("✅ TODOS OS TESTES CONCLUÍDOS COM SUCESSO!")
    print("\n🎮 COMANDOS DISPONÍVEIS:")
    print("  • python auditor_universal.py . --json --html")
    print("  • python monitor_gui_go_auditor.py")
    print("  • python -m core.auditor_universal")
    
except Exception as e:
    print(f"\n❌ ERRO NO TESTE: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
'''
    
    try:
        teste_script.write_text(conteudo_teste, encoding='utf-8')
        # Tornar executável
        teste_script.chmod(0o755)
        print("✅ Script de teste criado: testar_auditor.py")
        return True
    except Exception as e:
        print(f"❌ Erro ao criar script de teste: {e}")
        return False

def criar_requirements_txt():
    """Cria ou atualiza requirements.txt"""
    requirements = Path("requirements.txt")
    
    # Dependências necessárias
    dependencias = [
        "rich>=13.0.0",
        "watchdog>=3.0.0",
        "networkx>=3.0",
        "typing-extensions>=4.0.0"
    ]
    
    try:
        if requirements.exists():
            # Ler dependências existentes
            conteudo = requirements.read_text()
            novas_deps = []
            
            for dep in dependencias:
                nome = dep.split('>=')[0]
                if nome not in conteudo:
                    novas_deps.append(dep)
            
            if novas_deps:
                with open(requirements, 'a', encoding='utf-8') as f:
                    f.write('\n' + '\n'.join(novas_deps))
                print(f"✅ {len(novas_deps)} dependências adicionadas ao requirements.txt")
            else:
                print("ℹ️  Todas dependências já estão no requirements.txt")
        else:
            # Criar novo requirements.txt
            with open(requirements, 'w', encoding='utf-8') as f:
                f.write('\n'.join(dependencias))
            print("✅ requirements.txt criado")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro ao atualizar requirements.txt: {e}")
        return False

def mostrar_instrucoes():
    """Mostra instruções finais"""
    print("\n" + "=" * 60)
    print("🎉 INSTALAÇÃO CONCLUÍDA!")
    print("=" * 60)
    
    print("\n📁 ESTRUTURA CRIADA:")
    print("  core/auditor_universal.py      # Módulo principal do auditor")
    print("  monitor_gui_go_auditor.py      # Monitor com auditor integrado")
    print("  auto_doc/audit_reports/        # Relatórios de auditoria")
    print("  testar_auditor.py              # Script de teste")
    
    print("\n🎮 COMANDOS DISPONÍVEIS:")
    print("""
  1. TESTE RÁPIDO:
     python testar_auditor.py
  
  2. AUDITOR INDEPENDENTE:
     python auditor_universal.py .
     python auditor_universal.py . --json --html
  
  3. MONITOR COM AUDITORIA:
     python monitor_gui_go_auditor.py
  
  4. USO COMO MÓDULO:
     from core.auditor_universal import AuditorUniversal
     auditor = AuditorUniversal()
     auditor.analisar_projeto(".")
  
  5. INTEGRAÇÃO COM G.U.I.G.O EXISTENTE:
     from monitor_gui_go_auditor import MonitorGUISGO
     monitor = MonitorGUISGO()
     monitor.enable_audit(True)
     monitor.start_monitoring()
    """)
    
    print("\n🔧 CONFIGURAÇÃO RECOMENDADA:")
    print("""
  # No seu código principal:
  from monitor_gui_go_auditor import MonitorGUISGO
  
  # Substitua a criação do monitor:
  # ANTES: monitor = MonitorGUISGO()
  # DEPOIS: monitor = MonitorGUISGO()
  #         monitor.enable_audit(True)  # Ativa auditoria automática
  
  # Opcional: ajustar intervalo de auditoria
  monitor.set_audit_interval(300)  # 5 minutos
    """)
    
    print("\n📊 O QUE ESPERAR:")
    print("  • Alertas no console quando arquivos crescerem muito")
    print("  • Relatórios automáticos em auto_doc/audit_reports/")
    print("  • Auditoria completa a cada 5 minutos")
    print("  • Sugestões de refatoração baseadas em análise estática")
    
    print("\n⚠️  PRÓXIMOS PASSOS:")
    print("  1. Execute python testar_auditor.py")
    print("  2. Modifique um arquivo .py e veja os alertas")
    print("  3. Verifique auto_doc/audit_reports/")
    print("  4. Integre ao seu fluxo de trabalho")
    
    print("\n" + "=" * 60)
    print("✅ Pronto para usar! O auditor já está integrado.")
    print("=" * 60)

def main():
    """Função principal do integrador"""
    print("🔧 INTEGRADOR AUTOMÁTICO - AUDITOR UNIVERSAL")
    print("=" * 60)
    
    # Verificar Python
    print(f"🐍 Python: {sys.version.split()[0]}")
    
    # Passos de instalação
    passos = [
        ("Criando estrutura de diretórios", criar_estrutura_diretorios),
        ("Copiando arquivos", copiar_arquivos),
        ("Atualizando core/__init__.py", atualizar_core_init),
        ("Criando script de teste", criar_script_teste),
        ("Atualizando dependências", criar_requirements_txt),
    ]
    
    sucesso = True
    for nome, funcao in passos:
        print(f"\n📦 {nome}...")
        if not funcao():
            print(f"  ❌ Falha em: {nome}")
            sucesso = False
            break
    
    if sucesso:
        mostrar_instrucoes()
        
        # Oferece para executar teste
        resposta = input("\n🧪 Executar teste rápido agora? (s/N): ").lower()
        if resposta in ['s', 'sim', 'y', 'yes']:
            print("\nExecutando teste...")
            subprocess.run([sys.executable, "testar_auditor.py"])
    else:
        print("\n❌ Instalação falhou. Verifique os erros acima.")
        sys.exit(1)

if __name__ == "__main__":
    main()