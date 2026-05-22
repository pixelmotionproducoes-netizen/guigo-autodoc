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