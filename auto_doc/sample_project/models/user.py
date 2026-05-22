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