#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🔄 SISTEMA DE CONTINUIDADE - G.U.I.G.O
====================================
Rastreamento de etapas e progresso do projeto
"""
import uuid
import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional

class Etapa:
    """Representa uma etapa do projeto"""
    def __init__(self, nome: str, descricao: str, responsavel: str = "", tags: List[str] = None):
        self.id = str(uuid.uuid4())[:8]
        self.nome = nome
        self.descricao = descricao
        self.responsavel = responsavel
        self.tags = tags or []
        self.status = "pendente"  # pendente, em_progresso, concluida, bloqueada
        self.data_criacao = datetime.now().isoformat()
        self.data_atualizacao = datetime.now().isoformat()
        self.comentarios = []
    
    def to_dict(self):
        """Converte a etapa para dicionário"""
        return {
            "id": self.id,
            "nome": self.nome,
            "descricao": self.descricao,
            "responsavel": self.responsavel,
            "tags": self.tags,
            "status": self.status,
            "data_criacao": self.data_criacao,
            "data_atualizacao": self.data_atualizacao,
            "comentarios": self.comentarios
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        """Cria uma etapa a partir de um dicionário"""
        etapa = cls(
            data["nome"],
            data["descricao"],
            data.get("responsavel", ""),
            data.get("tags", [])
        )
        etapa.id = data["id"]
        etapa.status = data["status"]
        etapa.data_criacao = data["data_criacao"]
        etapa.data_atualizacao = data["data_atualizacao"]
        etapa.comentarios = data.get("comentarios", [])
        return etapa


class RastreadorContinuidade:
    """Rastreador de continuidade do projeto"""
    
    def __init__(self, arquivo_dados: str = "./auto_doc/project_tracker.json"):
        self.arquivo_dados = Path(arquivo_dados)
        self.arquivo_dados.parent.mkdir(parents=True, exist_ok=True)
        self.etapas: List[Etapa] = self._carregar_dados()
    
    def _carregar_dados(self):
        """Carrega os dados do arquivo JSON"""
        if self.arquivo_dados.exists():
            try:
                with open(self.arquivo_dados, 'r', encoding='utf-8') as f:
                    dados = json.load(f)
                    return [Etapa.from_dict(etapa_data) for etapa_data in dados]
            except Exception as e:
                print(f"Erro ao carregar dados: {e}")
                return []
        return []
    
    def _salvar_dados(self):
        """Salva os dados no arquivo JSON"""
        try:
            with open(self.arquivo_dados, 'w', encoding='utf-8') as f:
                json.dump([etapa.to_dict() for etapa in self.etapas], f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Erro ao salvar dados: {e}")
    
    def criar_etapa(self, nome: str, descricao: str, responsavel: str = "", tags: List[str] = None) -> Etapa:
        """Cria uma nova etapa"""
        etapa = Etapa(nome, descricao, responsavel, tags)
        self.etapas.append(etapa)
        self._salvar_dados()
        return etapa
    
    def listar_etapas(self, status: Optional[str] = None) -> List[Etapa]:
        """Lista todas as etapas, opcionalmente filtradas por status"""
        if status:
            return [etapa for etapa in self.etapas if etapa.status == status]
        return self.etapas
    
    def atualizar_status_etapa(self, etapa_id: str, novo_status: str, comentario: str = "") -> bool:
        """Atualiza o status de uma etapa"""
        for etapa in self.etapas:
            if etapa.id == etapa_id:
                etapa.status = novo_status
                etapa.data_atualizacao = datetime.now().isoformat()
                if comentario:
                    etapa.comentarios.append({
                        "data": datetime.now().isoformat(),
                        "texto": comentario
                    })
                self._salvar_dados()
                return True
        return False
    
    def buscar_etapa_por_nome(self, nome: str) -> Optional[Etapa]:
        """Busca uma etapa pelo nome"""
        for etapa in self.etapas:
            if etapa.nome == nome:
                return etapa
        return None
    
    def gerar_relatorio_progresso(self) -> dict:
        """Gera um relatório de progresso das etapas"""
        total = len(self.etapas)
        if total == 0:
            return {
                "progresso": 0,
                "total_etapas": 0,
                "concluidas": 0,
                "em_progresso": 0,
                "bloqueadas": 0,
                "pendentes": 0
            }
        
        concluidas = len([e for e in self.etapas if e.status == "concluida"])
        em_progresso = len([e for e in self.etapas if e.status == "em_progresso"])
        bloqueadas = len([e for e in self.etapas if e.status == "bloqueada"])
        pendentes = len([e for e in self.etapas if e.status == "pendente"])
        
        progresso = int((concluidas / total) * 100) if total > 0 else 0
        
        return {
            "progresso": progresso,
            "total_etapas": total,
            "concluidas": concluidas,
            "em_progresso": em_progresso,
            "bloqueadas": bloqueadas,
            "pendentes": pendentes
        }

# Exemplo de uso:
if __name__ == "__main__":
    # Teste rápido
    rastreador = RastreadorContinuidade()
    
    # Criar algumas etapas de exemplo
    etapa1 = rastreador.criar_etapa(
        "Documentação Inicial", 
        "Criar documentação básica do projeto",
        "Desenvolvedor",
        ["documentacao", "inicio"]
    )
    
    etapa2 = rastreador.criar_etapa(
        "Implementação Core", 
        "Implementar funcionalidades principais",
        "Equipe Técnica",
        ["desenvolvimento", "core"]
    )
    
    # Atualizar status
    rastreador.atualizar_status_etapa(etapa1.id, "concluida", "Documentação completa")
    rastreador.atualizar_status_etapa(etapa2.id, "em_progresso", "Começando implementação")
    
    # Mostrar relatório
    relatorio = rastreador.gerar_relatorio_progresso()
    print("Relatório de Progresso:")
    for chave, valor in relatorio.items():
        print(f"  {chave}: {valor}")