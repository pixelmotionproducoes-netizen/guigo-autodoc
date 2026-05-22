#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🚀 G.U.I.G.O Auto Doc - Gerador de Documentação
==============================================

Script principal para executar a documentação automática do projeto.
"""

import sys
import os

# Garante que a pasta atual está no caminho de busca do Python
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from core.auto_doc_system import AutoDocSystem
    
    if __name__ == "__main__":
        print("🚀 Iniciando G.U.I.G.O Auto Doc...")
        system = AutoDocSystem()
        system.process_all_files()
        print("✅ Processo concluído com sucesso!")
except ImportError as e:
    print(f"❌ Erro de importação: {e}")
    print("Verifique se a pasta 'core' contém todos os arquivos necessários:")
    print("  - __init__.py")
    print("  - auto_doc_system.py")
    print("  - code_miner.py")
    print("  - analyzer.py")
    print("  - ai_enhancer.py")
    print("  - file_watcher.py")
    print("  - config.py")
except Exception as e:
    print(f"💥 Ocorreu um erro inesperado: {e}")
    import traceback
    traceback.print_exc()