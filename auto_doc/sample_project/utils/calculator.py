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