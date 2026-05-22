#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🚀 START G.U.I.G.O WEB - Ponto de Entrada Web
============================================
Inicia interface web completa do G.U.I.G.O
"""

import sys
import os
from pathlib import Path

# Adicionar o diretório atual ao path
sys.path.append(str(Path(__file__).parent))

def main():
    """Ponto de entrada para interface web"""
    try:
        # Importar e executar servidor web
        from web_gui.go import main as web_main
        return web_main()
    except ImportError as e:
        print(f"❌ Erro ao importar servidor web: {e}")
        print("💡 Verifique se todos os arquivos estão no lugar certo")
        return 1
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())