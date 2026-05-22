📖 Documentação Global: G.U.I.G.O Auto Doc v1.0
O G.U.I.G.O (Gerador Universal de Inteligência e Gestão de Outputs) é um ecossistema de ferramentas em Python projetado para ler, analisar e traduzir código-fonte complexo em conhecimento acessível para usuários leigos e desenvolvedores.

🏗️ Arquitetura do Sistema
O sistema é dividido em um núcleo de processamento (Core) e interfaces de interação (CLI/Web).

1. O Núcleo (Pasta core/)
analyzer.py: O motor de extração técnica. Ele utiliza a biblioteca ast para identificar funções, classes, argumentos e decoradores sem executar o código, garantindo segurança.

ai_enhancer.py: O tradutor de IA. Responsável por conectar-se ao KoboldCPP (via porta 5001) para transformar dados técnicos em explicações em linguagem natural.

auto_doc_system.py: O orquestrador central. Ele coordena o fluxo entre a leitura do arquivo, a análise da IA e o salvamento dos resultados.

code_miner.py: O minerador de insights. Realiza uma varredura global para identificar a saúde do projeto e áreas de risco (arquivos muito grandes ou complexos).

file_watcher.py: O monitor em tempo real. Utiliza a biblioteca watchdog para atualizar a documentação automaticamente sempre que um arquivo é salvo.

2. Interfaces de Comando
app_cli.py: A central integradora. Oferece a "Trilha Guiada" para analisar novos endereços de pastas e organiza os manuais por subpastas de projeto.

chat_contextual.py: O chat consciente. Permite que o usuário faça perguntas sobre o código utilizando a base de conhecimento JSON gerada durante a análise.

gerar_docs.py: Script de execução rápida para documentar o próprio diretório do G.U.I.G.O.

🛠️ Fluxo de Trabalho (Workflow)
Para operar o sistema de forma eficiente em projetos externos, o fluxo recomendado é:

Ingestão: O usuário fornece o caminho do projeto via app_cli.py.

Análise Estrutural: O analyzer decompõe os arquivos .py em componentes lógicos.

Geração de Conhecimento:

Arquivos .md (Markdown) são salvos em ./auto_doc/outputs/[Projeto] para leitura humana.

Arquivos .json são salvos em ./auto_doc/knowledge_base para consumo da IA no Chat.

Interação: O usuário utiliza o Chat Consciente para tirar dúvidas específicas sobre a lógica do projeto escaneado.

📋 Requisitos de Operação
Ambiente: Python 3.12+ com ambiente virtual (venv) ativo.

Dependências: rich, requests, watchdog.

IA Externa: KoboldCPP rodando localmente (recomendado para GPU AMD) na porta 5001.

Estrutura de Pastas: Presença obrigatória do arquivo config.json na raiz para definir caminhos de exclusão e inclusão.

🚀 Próximos Passos
Atualmente, o sistema já gera documentação técnica robusta. O próximo nível de desenvolvimento envolve a correção da conexão de "Keep-Alive" com o Kobold e a implementação de analogias automáticas para tornar as explicações ainda mais simples para o usuário final.

Deseja que eu crie um arquivo README.md oficial com esta documentação para você deixar na raiz do seu novo projeto?












📘 Guia de Boas Práticas: Chat de Contexto G.U.I.G.O
O segredo de um chat consciente funcional é fornecer o máximo de clareza com o mínimo de ruído.

1. Seja Específico no Alvo (Targeting)
Em vez de perguntar "Como o projeto funciona?", o que forçaria a IA a tentar ler todos os 66 documentos, direcione a pergunta para módulos específicos.

Ruim: "Explique o código."

Bom: "Explique a lógica de extração de funções dentro do arquivo analyzer.py."

Por que: Isso ajuda o AIEnhancer a filtrar apenas os blocos de código relevantes da knowledge_base, economizando sua janela de 8k.

2. Gerencie a Janela de Contexto (Tokens)
Como o Kobold está limitado a 8k de contexto, evite colar logs gigantescos ou códigos inteiros no chat.

Dica: Peça resumos técnicos primeiro. Se precisar de detalhes, peça para a IA analisar apenas uma função específica.

Limpeza: Se a conversa ficar muito longa e a IA começar a alucinar, digite sair e reinicie o chat para limpar a memória temporária.

3. Entenda a Estrutura do Conhecimento
O G.U.I.G.O salva dados em dois formatos. Use o chat sabendo o que ele está lendo:

Markdown (.md): Feito para você ler na pasta outputs.

JSON (.json): Feito para o Chat ler na knowledge_base. Ele contém metadados, análise técnica e o resumo gerado pela IA.

4. Formatação de Perguntas Técnicas
Para obter as melhores respostas do modelo Llama/Mistral no Kobold, use comandos de ação claros:

Análise de Fluxo: "Faça um passo a passo de como os dados saem do app_cli.py e chegam no auto_doc_system.py."

Busca de Erros: "Baseado na documentação do config.py, quais são os padrões de exclusão padrão?"

5. Mantenha o Motor Atualizado
A IA só sabe o que foi documentado. Se você alterou um código agora, a IA do chat não saberá até que você rode a documentação novamente.

Boa Prática: Sempre que fizer mudanças grandes, use a Opção 1 (Trilha Guiada) no app_cli.py para atualizar a base antes de entrar no chat.

🛠️ Checklist de Troubleshooting (Se "bugar")
IA repetindo frases: O contexto de 8k pode estar cheio. Reinicie o chat.

IA não encontra um arquivo: Verifique se o arquivo não foi ignorado pelos exclude_patterns no seu config.json.

Respostas lentas: O Kobold pode estar processando muitos documentos simultâneos. Tente ser mais específico na pergunta.

Deseja que eu adicione uma função no seu chat_contextual.py para ele mostrar quantos tokens (aproximadamente) você já usou na conversa atual? Isso ajudaria você a saber a hora exata de resetar o chat.