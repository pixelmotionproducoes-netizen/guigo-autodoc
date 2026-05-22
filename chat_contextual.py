#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
💬 Consulta Contextual CLI - G.U.I.G.O
====================================

Interface de chat com IA para consulta ao código documentado.
"""

import os
import sys
import json
import requests
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.prompt import Prompt
from datetime import datetime

console = Console()

class ChatContextual:
    def __init__(self):
        self.kobold_url = "http://localhost:5001/api/v1/generate"
        self.knowledge_base_path = Path("./auto_doc/knowledge_base")
        self.history = []
        
    def verificar_conexao_kobold(self):
        """Verifica se o KoboldCPP está conectado."""
        try:
            response = requests.get("http://localhost:5001/api/v1/model", timeout=3)
            return response.status_code == 200
        except:
            return False
    
    def carregar_base_conhecimento(self):
        """Carrega documentos da base de conhecimento."""
        documentos = []
        if self.knowledge_base_path.exists():
            for arquivo in self.knowledge_base_path.glob("*.md"):
                try:
                    with open(arquivo, 'r', encoding='utf-8') as f:
                        conteudo = f.read()
                        documentos.append({
                            "nome": arquivo.name,
                            "caminho": str(arquivo),
                            "conteudo": conteudo
                        })
                except Exception as e:
                    console.print(f"[red]❌ Erro ao ler {arquivo}: {e}[/red]")
        return documentos
    
    def buscar_documentos_relevantes(self, pergunta, documentos, limite=3):
        """Busca documentos relevantes com base na pergunta."""
        # Implementação simples de busca por palavras-chave
        palavras_chave = pergunta.lower().split()
        documentos_relevantes = []
        
        for doc in documentos:
            # Contar ocorrências de palavras-chave
            score = 0
            conteudo_lower = doc["conteudo"].lower()
            for palavra in palavras_chave:
                score += conteudo_lower.count(palavra)
            
            if score > 0:
                documentos_relevantes.append((doc, score))
        
        # Ordenar por relevância
        documentos_relevantes.sort(key=lambda x: x[1], reverse=True)
        return [doc for doc, score in documentos_relevantes[:limite]]
    
    def preparar_contexto(self, pergunta, documentos_relevantes):
        """Prepara o contexto para enviar à IA."""
        contexto = f"Pergunta: {pergunta}\n\n"
        contexto += "Documentos relevantes:\n\n"
        
        for i, doc in enumerate(documentos_relevantes, 1):
            contexto += f"=== Documento {i}: {doc['nome']} ===\n"
            contexto += doc["conteudo"][:2000]  # Limitar tamanho
            contexto += "\n\n"
        
        return contexto
    
    def consultar_kobold(self, prompt):
        """Consulta o KoboldCPP."""
        payload = {
            "prompt": prompt,
            "max_context_length": 4096,
            "max_length": 500,
            "temperature": 0.7,
            "top_p": 0.9
        }
        
        try:
            response = requests.post(self.kobold_url, json=payload, timeout=30)
            if response.status_code == 200:
                result = response.json()
                return result["results"][0]["text"]
            else:
                return f"Erro HTTP {response.status_code}: {response.text}"
        except Exception as e:
            return f"Erro na requisição: {str(e)}"
    
    def responder_modo_basico(self, pergunta, documentos_relevantes):
        """Responde em modo básico quando IA não está disponível."""
        resposta = "🤖 Resposta em modo básico (IA indisponível):\n\n"
        
        if not documentos_relevantes:
            resposta += "❌ Nenhum documento relevante encontrado na base de conhecimento.\n\n"
            resposta += "💡 Sugestões:\n"
            resposta += "1. Execute uma análise do projeto através do menu principal\n"
            resposta += "2. Verifique se a pasta ./auto_doc/knowledge_base contém documentos .md\n"
            resposta += "3. Certifique-se de que o KoboldCPP está em execução na porta 5001"
            return resposta
        
        resposta += f"🔍 Encontrados {len(documentos_relevantes)} documentos relevantes:\n\n"
        
        for i, doc in enumerate(documentos_relevantes, 1):
            resposta += f"{i}. 📄 {doc['nome']}\n"
            
            # Extrair título e primeiras linhas
            linhas = doc["conteudo"].split('\n')
            titulo = linhas[0] if linhas else "Sem título"
            preview = '\n'.join(linhas[1:6]) if len(linhas) > 1 else "Sem conteúdo"
            
            resposta += f"   Título: {titulo}\n"
            resposta += f"   Preview: {preview[:200]}...\n\n"
        
        resposta += "💡 Para obter respostas detalhadas, inicie o KoboldCPP e tente novamente."
        return resposta
    
    def iniciar_chat(self):
        """Inicia o loop de chat."""
        console.print(Panel.fit("💬 [bold blue]Consulta Contextual CLI[/bold blue]", border_style="blue"))
        
        # Carregar base de conhecimento
        console.print("[blue]📂 Carregando base de conhecimento...[/blue]")
        documentos = self.carregar_base_conhecimento()
        
        if not documentos:
            console.print("[yellow]⚠️  Nenhuma base de conhecimento encontrada![/yellow]")
            console.print("[yellow]Por favor, rode o Auto Doc primeiro para gerar os dados em ./auto_doc/knowledge_base[/yellow]")
            return
        
        console.print(f"[green]✅ {len(documentos)} documentos carregados[/green]")
        
        # Verificar conexão com IA
        ia_conectada = self.verificar_conexao_kobold()
        if ia_conectada:
            console.print("[green]✅ Conectado ao Kobold IA. Pergunte-me qualquer coisa sobre o código documentado.[/green]")
        else:
            console.print("[red]⚠️  Assistente de IA indisponível. Sistema operando em modo básico.[/red]")
            console.print("[yellow]💡 Execute o KoboldCPP e reinicie o chat para obter respostas da IA.[/yellow]")
        
        console.print(Panel("Digite 'sair' para encerrar", border_style="dim"))
        
        while True:
            try:
                pergunta = Prompt.ask("\nDúvida sobre o projeto")
                
                if pergunta.lower() in ['sair', 'quit', 'exit']:
                    console.print("[green]👋 Até logo![/green]")
                    break
                
                if not pergunta.strip():
                    continue
                
                # Buscar documentos relevantes
                documentos_relevantes = self.buscar_documentos_relevantes(pergunta, documentos)
                
                if ia_conectada:
                    # Modo IA
                    contexto = self.preparar_contexto(pergunta, documentos_relevantes)
                    prompt = f"Você é um assistente especializado em código Python. Responda à seguinte pergunta com base nos documentos fornecidos:\n\n{contexto}\n\nResposta:"
                    
                    resposta = self.consultar_kobold(prompt)
                else:
                    # Modo básico
                    resposta = self.responder_modo_basico(pergunta, documentos_relevantes)
                
                # Mostrar resposta
                console.print("\n" + "="*30)
                md = Markdown(f"## 🤖 Consulta Contextual CLI\n\n**Pergunta:** {pergunta}\n\n{resposta}")
                console.print(md)
                console.print("="*30)
                
            except KeyboardInterrupt:
                console.print("\n[green]👋 Até logo![/green]")
                break
            except Exception as e:
                console.print(f"[red]❌ Erro: {e}[/red]")

if __name__ == "__main__":
    chat = ChatContextual()
    chat.iniciar_chat()