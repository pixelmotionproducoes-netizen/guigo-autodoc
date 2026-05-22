# G.U.I.G.O Auto Doc v1.0

**G.U.I.G.O** = **Gerador Universal de Inteligência e Gestão de Outputs**

Sistema de documentação automática de código Python com IA local via Ollama. Escaneia projetos, extrai estrutura (funções, classes, variáveis), gera documentação em Markdown e permite conversar com o código via chat contextual.

---

## O que ele faz

1. **Lê automaticamente** arquivos Python de um projeto
2. **Entende a estrutura** — extrai funções, classes, variáveis e complexidade
3. **Gera documentação** em Markdown organizada por sessão
4. **Responde perguntas** sobre o código via chat com IA local (Ollama)
5. **Monitora alterações** em tempo real (opcional)

---

## Requisitos

- Python 3.12+
- [Ollama](https://ollama.com) rodando localmente na porta `11434`
- Dependências Python:
  ```bash
  pip install rich requests watchdog flask ollama
  ```

---

## Estrutura do Sistema

```
guigo_autodoc/
├─ core/                        # Núcleo do sistema
│  ├─ analyzer.py              # Análise de estrutura de código Python
│  ├─ ai_enhancer.py           # Conexão com Ollama para enriquecer documentos
│  ├─ auto_doc_system.py       # Coordenação principal (básica)
│  ├─ auto_doc_system_enhanced.py  # Coordenação principal (completa)
│  ├─ code_miner.py            # Mineração de padrões e complexidade
│  ├─ file_watcher.py          # Monitoramento de arquivos em tempo real
│  ├─ config.py                # Gerenciamento de configurações
│  ├─ debugger.py              # Dashboard de performance
│  └─ interfaces/              # Interfaces auxiliares
├─ auto_doc/
│  ├─ outputs/                 # Documentos .md gerados
│  └─ knowledge_base/          # Base de conhecimento para o chat
├─ app_cli.py                  # CLI interativa (menu com Rich)
├─ web_gui.go.py              # Servidor web (Flask, porta 5000)
├─ chat_contextual.py         # Chat para perguntar sobre o código
├─ gui.go_cli.py              # CLI avançada com subcomandos
├─ config.json                # Configurações do projeto
└─ outputs/                   # Relatórios e auditorias
```

---

## Como Usar

### Modo 1 — Interface Web (recomendado)

```bash
python web_gui.go.py
```

- Abre servidor em `http://localhost:5000`
- Interface com abas: Documentação, Chat, Monitoramento
- Endpoints da API:
  - `GET /api/status` — Status do sistema
  - `POST /api/initialize` — Inicializar componentes
  - `POST /api/start_monitor` — Iniciar monitoramento de pasta

### Modo 2 — CLI Interativa

```bash
python app_cli.py
```

Menu interativo com Rich:

```
[1] Trilha Guiada: Analisar novo projeto
[2] Chat Consciente: Conversar com a base de dados
[3] Monitoramento: Ativar File Watcher
[4] Dashboard de Performance: Ver métricas do sistema
[0] Sair
```

### Modo 3 — CLI com Subcomandos

```bash
python gui.go_cli.py verificar          # Verifica dependências
python gui.go_cli.py iniciar             # Inicia servidor web
python gui.go_cli.py processar script.py # Processa arquivo
python gui.go_cli.py projeto ./pasta     # Processa projeto inteiro
```

### Modo 4 — Chat Direto

```bash
python chat_contextual.py
```

Pergunte sobre o código já processado. Exemplo:
- "Explique a função `analyzer.py`"
- "Resuma o fluxo de `app_cli.py`"
- Digite `sair` para encerrar

---

## Fluxo de Trabalho

1. **Configure** `config.json` com os caminhos do projeto e modelo Ollama
2. **Execute** `python app_cli.py` e escolha `[1] Trilha Guiada`
3. **Aponte** para a pasta do projeto Python que quer documentar
4. **O GUIGO gera** documentos `.md` em `./auto_doc/outputs/`
5. **Use o chat** para tirar dúvidas sobre o código gerado

---

## Configuração (`config.json`)

```json
{
  "project_name": "G.U.I.G.O Auto Doc",
  "project_description": "Sistema de Documentação Automática com IA",
  "watch_paths": ["./core", "./"],
  "include_extensions": [".py", ".json", ".md"],
  "exclude_patterns": [
    "venv/*", ".venv/*", "__pycache__/*", "*.pyc", ".git/*",
    "auto_doc/outputs/*", "auto_doc/knowledge_base/*"
  ],
  "output_path": "./auto_doc/outputs",
  "output_settings": {
    "base_path": "./auto_doc/outputs",
    "versioned": true,
    "max_versions": 5
  },
  "ai_settings": {
    "ollama_enabled": true,
    "ollama_url": "http://localhost:11434/api/generate",
    "ollama_model": "phi4:14b"
  }
}
```

---

## Dicas para o Chat

- ❌ Não diga: "Explique o projeto"
- ✅ Diga: "Explique a função `analyzer.py`"

- ❌ Não cole códigos inteiros
- ✅ Peça: "Resuma o fluxo de `app_cli.py`"

- 🔄 Se o chat repetir respostas, digite `sair` e reinicie

---

## Próximos Passos do Projeto

- [ ] Melhorar conexão keep-alive com Ollama
- [ ] Criar analogias automáticas para explicações mais simples
- [ ] Adicionar mais formatos de saída (HTML, PDF)
- [ ] Criar requirements.txt formal
- [ ] Adicionar testes automatizados com pytest

---

## Licença

MIT — Use, modifique e compartilhe livremente.

---

> Desenvolvido para tornar a documentação de código mais acessível e inteligente.
