#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
💬 CHAT CONTEXTUAL TURBO - IA com Contexto de Documentação
======================================================
Chat inteligente com contexto de documentação gerada automaticamente
"""

import os
import sys
import json
import ollama
from pathlib import Path
from datetime import datetime

class ChatContextualTurbo:
    """Chat contextual com IA usando Ollama"""
    
    def __init__(self, model="phi4:14b"):
        self.model = model
        self.context_history = []
        self.document_context = []
        self.questions_answered = 0
        self.context_window = 10  # Número máximo de interações no contexto
        
        # Verificar se Ollama está disponível
        try:
            ollama.list()
            self.ollama_available = True
            print(f"✅ Ollama disponível com modelo: {self.model}")
        except Exception as e:
            self.ollama_available = False
            print(f"⚠️  Ollama não disponível: {e}")
    
    def add_document_context(self, doc_path, content):
        """Adicionar contexto de documento"""
        doc_context = {
            'path': str(doc_path),
            'content': content,
            'timestamp': datetime.now().isoformat()
        }
        self.document_context.append(doc_context)
        
        # Manter apenas os 5 documentos mais recentes
        if len(self.document_context) > 5:
            self.document_context = self.document_context[-5:]
        
        print(f"📄 Contexto de documento adicionado: {doc_path}")
    
    def add_context_history(self, role, content):
        """Adicionar interação ao histórico de contexto"""
        context_entry = {
            'role': role,
            'content': content,
            'timestamp': datetime.now().isoformat()
        }
        self.context_history.append(context_entry)
        
        # Manter apenas as últimas interações
        if len(self.context_history) > self.context_window:
            self.context_history = self.context_history[-self.context_window:]
    
    def build_context_prompt(self, question):
        """Construir prompt com contexto"""
        prompt = "Você é um assistente especializado em documentação técnica de código.\n\n"
        
        # Adicionar contexto dos documentos
        if self.document_context:
            prompt += "CONTEXTO DE DOCUMENTAÇÃO:\n"
            for doc in self.document_context:
                prompt += f"Documento: {doc['path']}\n"
                prompt += f"Conteúdo: {doc['content'][:500]}...\n\n"  # Limitar tamanho
        
        # Adicionar histórico de conversa
        if self.context_history:
            prompt += "HISTÓRICO DA CONVERSA:\n"
            for entry in self.context_history:
                prompt += f"{entry['role']}: {entry['content']}\n"
            prompt += "\n"
        
        prompt += f"PERGUNTA ATUAL: {question}\n\n"
        prompt += "Responda de forma técnica e detalhada, usando o contexto fornecido."
        
        return prompt
    
    def query(self, question, context=""):
        """Fazer consulta ao chat com IA"""
        try:
            if not self.ollama_available:
                return "❌ Ollama não está disponível. Instale o Ollama para usar o chat."
            
            # Adicionar pergunta ao contexto
            self.add_context_history("user", question)
            
            # Construir prompt com contexto
            full_prompt = self.build_context_prompt(question)
            if context:
                full_prompt += f"\n\nCONTEXTO ADICIONAL: {context}"
            
            print(f"💭 Enviando pergunta para IA: {question[:50]}...")
            
            # Fazer consulta ao Ollama
            response = ollama.generate(
                model=self.model,
                prompt=full_prompt,
                stream=False
            )
            
            answer = response['response'].strip()
            
            # Adicionar resposta ao contexto
            self.add_context_history("assistant", answer)
            self.questions_answered += 1
            
            print(f"✅ Resposta recebida ({len(answer)} caracteres)")
            return answer
            
        except Exception as e:
            error_msg = f"❌ Erro no chat: {str(e)}"
            print(error_msg)
            return error_msg
    
    def get_status(self):
        """Obter status do chat"""
        return {
            'model': self.model,
            'ollama_available': self.ollama_available,
            'questions_answered': self.questions_answered,
            'context_documents': len(self.document_context),
            'context_history': len(self.context_history)
        }
    
    def clear_context(self):
        """Limpar contexto do chat"""
        self.context_history = []
        self.document_context = []
        self.questions_answered = 0
        print("🧹 Contexto do chat limpo")

def main():
    """Função de teste"""
    print("💬 Testando ChatContextualTurbo...")
    
    # Criar instância de teste
    chat = ChatContextualTurbo()
    
    # Testar consulta
    if chat.ollama_available:
        response = chat.query("Como funciona o sistema de monitoramento?")
        print(f"Resposta: {response}")
    else:
        print("⚠️  Ollama não disponível para teste")

if __name__ == "__main__":
    main()