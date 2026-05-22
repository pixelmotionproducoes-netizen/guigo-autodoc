#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🎯 SISTEMA UNIFICADO G.U.I.G.O - Módulo Principal
================================================
Módulo de funcionalidades principais (não executável diretamente)
"""

import os
import sys
import json
import requests
from pathlib import Path
from datetime import datetime

class SistemaUnificado:
    """Sistema unificado minimalista"""
    
    def __init__(self):
        self.ollama_url = "http://localhost:11434/api/generate"
        self.modelo = "llama3.2"
        self.historico = []
    
    def verificar_ollama(self):
        """Verifica se Ollama está rodando"""
        try:
            response = requests.get("http://localhost:11434/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def enviar_para_ollama(self, prompt):
        """Envia prompt para Ollama"""
        if not self.verificar_ollama():
            return "❌ Ollama não está rodando. Execute: ollama run llama3.2"
        
        try:
            payload = {
                "model": self.modelo,
                "prompt": prompt,
                "stream": False
            }
            
            response = requests.post(self.ollama_url, json=payload, timeout=30)
            if response.status_code == 200:
                resultado = response.json()
                return resultado.get("response", "Sem resposta")
            else:
                return f"❌ Erro Ollama: {response.status_code}"
        except Exception as e:
            return f"❌ Erro de conexão: {str(e)}"
    
    def analisar_arquivo(self, caminho_arquivo):
        """Analisa conteúdo de arquivo"""
        try:
            caminho_arquivo = caminho_arquivo.strip('"').strip("'")
            if not Path(caminho_arquivo).exists():
                return {"erro": f"Arquivo não encontrado: {caminho_arquivo}"}
            
            with open(caminho_arquivo, 'r', encoding='utf-8', errors='ignore') as f:
                conteudo = f.read()[:2000]  # Limitar tamanho
            
            prompt = f"""
Analise este código e identifique:
1. Problemas de sintaxe ou erros
2. Melhorias de performance
3. Boas práticas
4. Possíveis vulnerabilidades

Código:
{conteudo}
"""
            
            analise = self.enviar_para_ollama(prompt)
            
            # Salvar resultado
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            nome_arquivo = Path(caminho_arquivo).stem
            resultado_arquivo = f"analise_{nome_arquivo}_{timestamp}.txt"
            
            with open(resultado_arquivo, 'w', encoding='utf-8') as f:
                f.write(f"ANÁLISE DO ARQUIVO: {caminho_arquivo}\n")
                f.write(f"DATA: {datetime.now()}\n")
                f.write("="*50 + "\n")
                f.write(analise)
            
            return {
                "sucesso": True,
                "arquivo_analisado": caminho_arquivo,
                "resultado_salvo": resultado_arquivo,
                "analise": analise[:500] + "..." if len(analise) > 500 else analise
            }
            
        except Exception as e:
            return {"erro": f"Erro na análise: {str(e)}"}
    
    def chat_consulta(self, pergunta):
        """Chat com IA"""
        contexto = "\n".join([f"Q: {h['pergunta']}\nA: {h['resposta']}" 
                             for h in self.historico[-3:]])  # Últimas 3 interações
        
        prompt = f"""
Você é um consultor técnico especializado em programação.
Responda de forma clara e objetiva.

Histórico:
{contexto}

Pergunta atual: {pergunta}
"""
        
        resposta = self.enviar_para_ollama(prompt)
        
        # Adicionar ao histórico
        self.historico.append({
            "pergunta": pergunta,
            "resposta": resposta,
            "timestamp": datetime.now().isoformat()
        })
        
        if len(self.historico) > 10:
            self.historico = self.historico[-10:]
        
        return resposta
    
    def obter_status(self):
        """Obtém status do sistema"""
        return {
            "ollama_ativo": self.verificar_ollama(),
            "modelo": self.modelo,
            "historico_perguntas": len(self.historico)
        }