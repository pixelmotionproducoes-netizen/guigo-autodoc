# 📘 Guia de Boas Práticas do G.U.I.G.O - Evite Cagadas com Estilo!

Olá, futuro(a) mestre(a) da documentação! Este guia foi feito especialmente para você que quer tirar o máximo proveito do G.U.I.G.O sem causar confusão ou sobrecarregar o sistema. Vamos tornar sua experiência mais leve, eficiente e bonitinha! 😎

---

## 🎯 Regras de Ouro (Simples e Diretas)

### 1. 🎯 Seja Específico no Alvo
O G.U.I.G.O é esperto, mas não é adivinho. Seja claro sobre o que quer saber.

- ❌ **Ruim:** "Como funciona o projeto?"
- ✅ **Bom:** "Explique a função `analyzer.py`"

> **Por quê?** Isso ajuda o sistema a focar apenas nas partes relevantes, economizando tempo e processamento.

---

### 2. 🧠 Gerencie a Janela de Contexto
O KoboldCPP tem um limite de 8k tokens (letras, palavras, etc). Não encha o chat com informações desnecessárias.

- ❌ **Ruim:** Colar 500 linhas de código no chat.
- ✅ **Bom:** "Resuma a função `process_file` em até 100 palavras."

> **Dica Pro:** Se o chat começar a repetir coisas, é hora de digitar `sair` e começar uma nova conversa.

---

### 3. 📁 Evite Pastas Pesadas
O G.U.I.G.O é configurado para ignorar pastas como `venv`, `node_modules`, etc. Mas se você apontar para uma pasta gigante...

- ⚠️ **Risco:** Processamento lento ou travamento.
- ✅ **Dica:** Use o `config.json` para definir quais pastas incluir/excluir.

---

### 4. 🧵 Use o Monitor com Sabedoria
O monitoramento em tempo real é incrível, mas pode ficar pesado se você tiver muitos arquivos.

- ❌ **Ruim:** Monitorar uma pasta com 10.000 arquivos.
- ✅ **Bom:** Monitorar apenas as pastas que você está editando no momento.

---

### 5. 🧼 Mantenha a Base de Conhecimento Limpa
A pasta `./auto_doc/knowledge_base/` cresce com o uso. De vez em quando:

- 🗑️ Apague arquivos antigos que não usa mais.
- 🔄 Recrie a documentação para projetos atualizados.

---

## 🧰 Dicas Extras para Usuários Espertos

### 💬 No Chat Consciente:
- Use frases como: "Explique como o chat funciona em 3 pontos."
- Peça resumos antes de pedir detalhes: "Resuma `web_gui.go.py` primeiro."

### 📂 Na Interface Web:
- Clique em "Atualizar Lista" para ver os novos documentos.
- Use o botão "Visualizar" para ler documentos sem sair da página.

### ⚙️ No `config.json`:
Configure pastas para incluir/excluir e ajustar a sensibilidade do monitor.

---

## 🚨 Sinais de Alerta (Quando as Coisas Vão Mal)

| Sinal | O que fazer |
|-------|-------------|
| Chat repetindo respostas | Digite `sair` e comece uma nova conversa |
| Interface lenta | Verifique se não há muitos arquivos sendo monitorados |
| Erros de conexão com IA | Confirme se o KoboldCPP está rodando na porta 5001 |
| Documentos não aparecem | Verifique se a pasta `./auto_doc/outputs/` existe |

---

## 🧠 Lembre-se: O G.U.I.G.O é seu Amigo!

Ele foi feito para facilitar sua vida, não complicar. Com estas dicas, você vai dominar a documentação automática com estilo e eficiência.

---

## 🎁 Bônus: Checklist do Mestre da Documentação

- [ ] KoboldCPP rodando na porta 5001
- [ ] `config.json` configurado com pastas certas
- [ ] Monitorando apenas pastas necessárias
- [ ] Usando o chat com perguntas específicas
- [ ] Visualizando documentos na interface web
- [ ] Limpando a base de conhecimento regularmente

---

Desenvolvido com ❤️ e um toque de humor para tornar sua jornada com o G.U.I.G.O incrível!