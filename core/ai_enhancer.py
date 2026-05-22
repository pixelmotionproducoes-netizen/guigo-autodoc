#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🤖 G.U.I.G.O AI ENHANCER
========================
Aprimorador de texto usando IA local com Ollama
"""

from ollama import Client
from rich.console import Console
import threading
import time

console = Console()

class AIEnhancer:
    def __init__(self, model_name: str = "llama3.1:8b"):
        """Inicializa o aprimorador de texto com Ollama"""
        self.model_name = model_name
        self.client = None
        self.keep_alive_thread = None
        self.keep_alive = True
        
        try:
            self.client = Client(host='http://localhost:11434')
            console.print("[green]✅ Ollama disponível e conectado![/green]")
            
            # Iniciar keep-alive thread
            self._start_keep_alive()
            
        except Exception as e:
            console.print(f"[yellow]⚠️ Ollama com problemas: {e}[/yellow]")
            self.client = None
    
    def _keep_alive_worker(self):
        """Worker thread para manter o modelo carregado"""
        while self.keep_alive:
            try:
                if self.client:
                    # Enviar uma requisição leve para manter o modelo ativo
                    self.client.generate(
                        model=self.model_name,
                        prompt=".",
                        stream=False,
                        options={
                            "temperature": 0.1,
                            "num_predict": 1
                        }
                    )
                time.sleep(20)  # Manter ativo a cada 20 segundos
            except Exception:
                pass  # Silenciar erros do keep-alive
    
    def _start_keep_alive(self):
        """Inicia o mecanismo de keep-alive"""
        try:
            self.keep_alive_thread = threading.Thread(target=self._keep_alive_worker, daemon=True)
            self.keep_alive_thread.start()
            console.print("[green]✅ Ollama Keeper iniciado[/green]")
        except Exception as e:
            console.print(f"[yellow]⚠️ Ollama Keeper não iniciado: {e}[/yellow]")
    
    def is_available(self) -> bool:
        """Verifica se o serviço de IA está disponível"""
        return self.client is not None
    
    def enhance_text(self, text: str, context: str = "") -> str:
        """Aprimora o texto usando IA"""
        if not self.client:
            return text
            
        try:
            prompt = f"""Você é um especialista em documentação técnica de software.
Melhore a seguinte documentação, tornando-a mais clara, profissional e completa:

Documento original:
{text}

Contexto adicional:
{context}

Instruções:
1. Mantenha a estrutura e formatação original quando apropriado
2. Melhore a clareza e fluidez do texto
3. Adicione explicações técnicas relevantes
4. Use linguagem profissional e técnica
5. Mantenha todos os elementos técnicos importantes

Documento aprimorado:"""
            
            response = self.client.generate(
                model=self.model_name,
                prompt=prompt,
                stream=False,
                options={
                    "temperature": 0.7,
                    "num_predict": 1000
                }
            )
            
            return response['response'].strip()
        except Exception as e:
            console.print(f"[yellow]⚠️ Erro no aprimoramento: {e}[/yellow]")
            return text
    
    def enrich(self, text: str, context: str = "") -> str:
        """Alias para enhance_text para compatibilidade"""
        return self.enhance_text(text, context)
    
    def enhance(self, text: str, context: str = "") -> str:
        """Alias para enhance_text para compatibilidade"""
        return self.enhance_text(text, context)
    
    def enhance_documentation(self, text: str, context: str = "") -> str:
        """Alias específico para documentação"""
        return self.enhance_text(text, context)
    
    def stop_keep_alive(self):
        """Para o mecanismo de keep-alive"""
        self.keep_alive = False
        if self.keep_alive_thread:
            self.keep_alive_thread.join(timeout=1)