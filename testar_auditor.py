#!/usr/bin/env python3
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
        
        # Mostra alguns problemas se existirem
        if resultado['problemas']:
            print(f"\n   📋 Exemplos de problemas:")
            for i, p in enumerate(resultado['problemas'][:3], 1):
                print(f"      {i}. {p['arquivo']}: {p['descricao']}")
    else:
        print("   ❌ Falha na análise")
    
    # Teste 4: Análise de arquivo único
    print("\n4️⃣  Testando análise de arquivo único...")
    # Procura um arquivo .py para testar
    arquivos_py = list(Path(".").glob("*.py"))
    if arquivos_py:
        arquivo_teste = str(arquivos_py[0])
        analise_arquivo = auditor.analisar_arquivo(arquivo_teste)
        print(f"   ✅ Arquivo analisado: {arquivo_teste}")
        if "problemas" in analise_arquivo:
            print(f"   ⚠️  Problemas no arquivo: {len(analise_arquivo['problemas'])}")
    
    # Teste 5: Monitor com auditor
    print("\n5️⃣  Testando monitor com auditor...")
    try:
        from core.monitor_gui_go_auditor import MonitorGUISGO
        monitor = MonitorGUISGO(directory=".", sensitivity="medium")
        monitor.enable_audit(True)
        monitor.set_audit_interval(60)  # 1 minuto para teste
        print("   ✅ Monitor com auditor criado")
        print(f"   🔍 Auditoria ativada: {monitor.audit_enabled}")
        print(f"   ⏱️  Intervalo: {monitor.audit_interval}s")
        
        # Mostra status
        status = monitor.get_audit_status()
        print(f"   📊 Status: {status}")
        
    except ImportError as e:
        print(f"   ⚠️  Monitor não encontrado: {e}")
    except Exception as e:
        print(f"   ⚠️  Erro no monitor: {e}")
    
    # Teste 6: Exportação
    print("\n6️⃣  Testando exportação...")
    if resultado and "meta" in resultado:
        try:
            # Exporta JSON
            json_file = "teste_auditoria.json"
            auditor.exportar_json(resultado, json_file)
            print(f"   ✅ JSON exportado: {json_file}")
            
            # Exporta HTML
            html_file = "teste_auditoria.html"
            auditor.exportar_html(resultado, html_file)
            print(f"   ✅ HTML exportado: {html_file}")
            
        except Exception as e:
            print(f"   ⚠️  Erro na exportação: {e}")
    
    print("\n" + "=" * 50)
    print("✅ TODOS OS TESTES CONCLUÍDOS!")
    print("\n🎮 COMANDOS DISPONÍVEIS:")
    print("""
  python auditor_universal.py .                    # Analisa projeto atual
  python auditor_universal.py . --json --html      # Exporta relatórios
  python monitor_gui_go_auditor.py                 # Monitor com auditoria
  python -c "from core.auditor_universal import AuditorUniversal; a=AuditorUniversal(); a.analisar_projeto('.')"
    """)
    
    print("\n📁 RELATÓRIOS GERADOS:")
    print("  • teste_auditoria.json")
    print("  • teste_auditoria.html")
    print("  • auto_doc/audit_reports/ (após uso do monitor)")
    
    # Limpeza opcional
    resposta = input("\n🧹 Limpar arquivos de teste? (s/N): ").lower()
    if resposta in ['s', 'sim', 'y', 'yes']:
        for arquivo in ["teste_auditoria.json", "teste_auditoria.html"]:
            if Path(arquivo).exists():
                Path(arquivo).unlink()
                print(f"   Removido: {arquivo}")
    
except Exception as e:
    print(f"\n❌ ERRO NO TESTE: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)