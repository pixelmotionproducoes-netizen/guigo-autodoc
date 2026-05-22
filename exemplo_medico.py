#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
📝 EXEMPLO DE USO DO AUDITOR MÉDICO
===================================
Exemplo prático de diagnóstico e tratamento de sistemas
"""

from core.auditor_medico import AuditorMedico
import json

def exemplo_diagnostico_completo():
    """Exemplo de diagnóstico completo do sistema"""
    print("🏥 Iniciando diagnóstico médico completo...")
    
    auditor = AuditorMedico()
    
    # Realizar diagnóstico
    resultado = auditor.diagnosticar_sistema(".", "completo")
    
    # Gerar relatório detalhado
    relatorio = auditor.gerar_relatorio_medico(resultado)
    print(relatorio)
    
    # Exportar para análise posterior
    json_file = auditor.exportar_relatorio(resultado, "json")
    txt_file = auditor.exportar_relatorio(resultado, "txt")
    
    print(f"\n💾 Relatórios salvos:")
    print(f"  • {json_file}")
    print(f"  • {txt_file}")
    
    return resultado

def exemplo_diagnostico_arquivo():
    """Exemplo de diagnóstico de arquivo específico"""
    print("🩺 Diagnóstico de arquivo específico...")
    
    auditor = AuditorMedico()
    
    # Diagnosticar arquivo crítico
    resultado = auditor.diagnosticar_arquivo("core/auditor_universal.py")
    
    print("\n📋 RESULTADO DO DIAGNÓSTICO:")
    print(json.dumps(resultado, indent=2, ensure_ascii=False))
    
    return resultado

# Executar exemplos
if __name__ == "__main__":
    # Exemplo 1: Diagnóstico completo
    print("=" * 50)
    print("EXEMPLO 1: DIAGNÓSTICO COMPLETO")
    print("=" * 50)
    exemplo_diagnostico_completo()
    
    print("\n" + "=" * 50)
    print("EXEMPLO 2: DIAGNÓSTICO DE ARQUIVO")
    print("=" * 50)
    exemplo_diagnostico_arquivo()