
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
