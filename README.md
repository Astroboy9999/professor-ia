# Professor IA

![Versão](https://img.shields.io/badge/versão-0.9-blue)
![Python](https://img.shields.io/badge/Python-3.x-yellow)
![Status](https://img.shields.io/badge/status-em%20desenvolvimento-green)

## Sobre o projeto

O Professor IA é uma plataforma de aprendizagem
assistida por inteligência artificial, especializada
em Ciências Econômicas.

O projeto combina inteligência artificial generativa,
materiais acadêmicos e computação simbólica para
auxiliar estudantes na compreensão de conceitos
econômicos e na resolução de problemas matemáticos.

## Objetivo

Desenvolver um assistente acadêmico capaz de estimular
o raciocínio econômico, matemático e analítico do aluno,
indo além do simples fornecimento de respostas.

## Áreas de conhecimento

- Microeconomia
- Macroeconomia
- Matemática aplicada à Economia
- Estatística
- Econometria
- História Econômica
- Economia Política
- Mercado Financeiro
- Contabilidade Social
- Economia Internacional

## Funcionalidades implementadas

- Interface interativa com Streamlit.
- Integração com a API do Google Gemini.
- Leitura de materiais acadêmicos em PDF.
- Memória conversacional.
- Resolução didática de exercícios.
- Referências às páginas dos materiais.
- Formatação matemática com LaTeX.
- Recuperação automática de erros temporários da API.
- Motor matemático simbólico com SymPy.
- Integração de ferramentas matemáticas com a IA.
- Testes automatizados.
- Recuperação inteligente de conhecimento (RAG).
- Recuperação textual utilizando TF-IDF.
- Monitoramento do consumo de tokens.
- Fallback automático entre modelos de IA.
- Motor de visualização gráfica econômica.
- Geração automática e seletiva de gráficos.
- Persistência dos gráficos no histórico da sessão.

## Motor matemático

O módulo matemático utiliza a biblioteca SymPy
para realizar operações computacionais, incluindo:

- Derivadas.
- Derivadas parciais.
- Integrais.
- Integrais definidas.
- Resolução de equações.
- Simplificação de expressões.
- Substituição de variáveis.
- Conversão de expressões para LaTeX.
- Maximização de lucro em concorrência perfeita
  com funções de custo quadráticas.

A inteligência artificial pode utilizar ferramentas
computacionais para obter resultados matemáticos
e apresentar sua interpretação econômica.

## Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python | Linguagem principal |
| Streamlit | Interface da aplicação |
| Google Gemini | Inteligência artificial generativa |
| SymPy | Computação matemática simbólica |
| LaTeX | Representação matemática |
| Unittest | Testes automatizados |
| Git | Controle de versões |
| GitHub | Hospedagem do código-fonte |
| Scikit-learn | Recuperação inteligente de conhecimento |
| Matplotlib | Visualização gráfica econômica |
| NumPy | Computação numérica |

## Estrutura do projeto

```text
professor-ia/
├── app.py
├── ia.py
├── biblioteca.py
├── conversa.py
├── matematica.py
├── ferramentas.py
├── rag.py
├── graficos.py
├── benchmark_rag.py
├── teste_matematica.py
├── teste_retry.py
├── teste_fallback.py
├── teste_rag.py
├── teste_graficos.py
├── materiais/
├── requirements.txt
├── .gitignore
└── README.md
```

## Instalação

Clone o repositório:

```bash
git clone https://github.com/Astroboy9999/professor-ia.git
cd professor-ia
```

Crie um ambiente virtual:

```bash
python -m venv .venv
```

Ative o ambiente virtual no Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Instale as dependências:

```bash
python -m pip install -r requirements.txt
```

Crie o arquivo `.streamlit/secrets.toml` e configure
sua chave da API do Gemini:

```toml
GEMINI_API_KEY = "SUA_CHAVE_API"
```

Nunca compartilhe ou publique sua chave de API.

Execute a aplicação:

```bash
python -m streamlit run app.py
```

## Testes

Para executar os testes matemáticos:

```## Testes

O Professor IA possui testes automatizados para validar seus principais componentes.

```bash
python teste_matematica.py
python teste_rag.py
python teste_graficos.py
python teste_retry.py
python teste_fallback.py
```

### Cobertura atual

| Componente | Verificações |
|---|---:|
| Motor matemático | 11 |
| Sistema RAG | 19 |
| Motor gráfico | 14 |
| Retentativas da API | 1 |
| Fallback automático | 1 |
| Total | 46 |

Para verificar a integridade das dependências:

```bash
python -m pip check
```

Para executar o benchmark do sistema RAG:

```bash
python benchmark_rag.py
```
```

## Histórico de versões

| Versão | Desenvolvimento |
|---|---|
| 0.1 | Estrutura inicial da aplicação |
| 0.2 | Integração com IA e materiais acadêmicos |
| 0.3 | Memória conversacional |
| 0.4 | Qualidade acadêmica e estabilidade |
| 0.5 | Motor matemático simbólico |
| 0.5.1 | Otimização e estabilidade da API |
| 0.6 | Recuperação inteligente de conhecimento (RAG) |
| 0.7 | Motor gráfico econômico |

## Roadmap

- [x] Estrutura inicial.
- [x] Integração com inteligência artificial.
- [x] Leitura de materiais acadêmicos.
- [x] Memória conversacional.
- [x] Aprimoramento da qualidade acadêmica.
- [x] Tratamento de erros temporários.
- [x] Motor matemático simbólico.
- [x] Motor de gráficos econômicos.
- [x] Recuperação inteligente de conteúdo (RAG).
- [ ] Motor estatístico e econométrico.
- [ ] Sistema personalizado de aprendizagem.
- [ ] Consolidação da versão 1.0.

## Limitações atuais

O Professor IA está em desenvolvimento.

As respostas geradas pela inteligência artificial
podem conter imprecisões e devem ser verificadas.

O motor matemático possui ferramentas específicas
e ainda não contempla todos os modelos econômicos.

## Autor

Matheus Siqueira

Graduando em Ciências Econômicas, com interesse
em análise de dados, tecnologia, econometria e
inteligência artificial aplicada à Economia.

## Status

Versão atual: 0.9

Projeto acadêmico e pessoal em desenvolvimento.


---

## Versão 0.5.1 — Otimização e estabilidade da API

### Melhorias implementadas

- Modelo principal: Gemini 3.5 Flash Lite.
- Modelo secundário: Gemini 3.1 Flash Lite.
- Sistema de fallback automático em caso de erro 429.
- Sistema de retentativas para erros temporários.
- Melhor tratamento de erros na interface.
- Remoção da exposição de detalhes técnicos das exceções.
- Otimização da capacidade de utilização da API gratuita.

### Validação técnica

- 11 testes unitários do motor matemático aprovados.
- Teste de retentativas aprovado.
- Teste simulado de fallback automático aprovado.
- Integração entre Gemini e SymPy validada na nuvem.
- Geração de respostas acadêmicas validada online.
- Aplicação acessível por computador e dispositivos móveis.

### Limites da API

- Modelo principal: 500 solicitações diárias.
- Modelo secundário: 500 solicitações diárias.
- Capacidade combinada teórica: 1.000 solicitações diárias.

Os limites correspondem às cotas observadas no Google AI Studio
e estão sujeitos a alterações pelo provedor.

### Aplicação online

https://economia-ia.streamlit.app/

### Melhorias futuras

- Aprimoramento da renderização das equações matemáticas.
- Maior rigor na demonstração das condições de otimização.
- Validação das referências bibliográficas.
- Validação do fallback em condições reais na nuvem.
- Aprimoramento do sistema de chamadas de ferramentas.

### Status

### Status

Versão funcional validada em ambiente local e em produção no Streamlit Community Cloud.

- 46 verificações automatizadas aprovadas.
- 5 testes funcionais em ambiente local aprovados.
- 5 testes funcionais em produção aprovados.
- Integração entre Gemini, SymPy, RAG, Matplotlib e Streamlit operacional.
- Persistência dos gráficos no histórico da sessão validada.
- Compatibilidade das novas dependências com o ambiente de produção validada.

Versão 0.7 aprovada para publicação oficial.

---

## Versão 0.6 — Recuperação Inteligente de Conhecimento (RAG)

### Objetivo

Implementar uma arquitetura RAG (Retrieval-Augmented Generation)
para recuperar os trechos mais relevantes dos materiais acadêmicos,
reduzindo o volume de contexto enviado à inteligência artificial.

### Melhorias implementadas

- Motor de recuperação de conhecimento em rag.py.
- Fragmentação dos documentos por página.
- Fragmentos de até 1.500 caracteres.
- Sobreposição de 200 caracteres entre fragmentos.
- Vetorização textual utilizando TF-IDF.
- Recuperação por similaridade de cosseno.
- Seleção de até cinco fragmentos relevantes.
- Normalização de acentos e letras maiúsculas.
- Preservação do nome do material e número da página.
- Fallback para o contexto original quando não há recuperação.
- Integração entre RAG, Gemini e SymPy.
- Monitoramento do consumo de tokens.
- Benchmark de eficiência do sistema RAG.

### Arquitetura de recuperação

1. Recebimento da pergunta do aluno.
2. Extração do conteúdo do material acadêmico.
3. Divisão do conteúdo em fragmentos.
4. Vetorização utilizando TF-IDF.
5. Cálculo da similaridade de cosseno.
6. Seleção dos fragmentos mais relevantes.
7. Montagem do contexto recuperado.
8. Envio do contexto ao modelo Gemini.
9. Utilização do motor matemático quando solicitado pelo modelo.
10. Apresentação da resposta acadêmica.

### Benchmark de desempenho

Material: CONC_PERFEITA_2024 (1).pdf

Modelo: Gemini 3.5 Flash Lite

Pergunta: Explique brevemente o conceito de custo marginal
em microeconomia.

| Indicador | Resultado |
|---|---:|
| Caracteres originais | 14.780 |
| Caracteres com RAG | 6.861 |
| Redução de caracteres | 53,58% |
| Tokens do prompt original | 5.072 |
| Tokens do prompt com RAG | 2.488 |
| Tokens economizados | 2.584 |
| Redução de tokens | 50,95% |
| Fragmentos totais | 14 |
| Fragmentos recuperados | 5 |
| Tempo de recuperação | 0,0148 segundos |

Os resultados representam um cenário específico de teste,
não uma média geral de desempenho da aplicação.

### Validação técnica

- 19 testes unitários do sistema RAG aprovados.
- 11 testes unitários do motor matemático aprovados.
- Teste de retentativas aprovado.
- Teste simulado de fallback automático aprovado.
- Integração local entre RAG, Gemini e SymPy validada.
- Benchmark de redução de tokens executado.
- Dependências locais verificadas com pip check.

### Novos arquivos

- rag.py: motor de recuperação de conhecimento.
- teste_rag.py: testes automatizados do sistema RAG.
- benchmark_rag.py: avaliação de eficiência da recuperação.

### Nova dependência

- scikit-learn 1.9.1.

### Limitações atuais

- Recuperação baseada em similaridade lexical.
- Ausência de embeddings semânticos.
- Ausência de banco de dados vetorial persistente.
- Possibilidade de recuperação de fragmentos pouco relevantes.
- Dependência da qualidade da extração textual dos PDFs.
- Limites de utilização da API Gemini.
- Integração entre RAG, Gemini e SymPy validada em produção.
---

## Versão 0.7 — Motor Gráfico Econômico

### Objetivo

Implementar um motor de visualização gráfica capaz de representar modelos econômicos de forma matemática, determinística e didática, integrando recursos visuais às respostas acadêmicas do Professor IA.

### Melhorias implementadas

- Motor gráfico econômico desenvolvido em Python.
- Geração de gráficos utilizando Matplotlib e NumPy.
- Representação do equilíbrio de mercado.
- Representação das curvas de custos de produção.
- Representação da maximização de lucro em concorrência perfeita.
- Integração das ferramentas gráficas com o Google Gemini.
- Geração seletiva de gráficos conforme a solicitação do aluno.
- Captura estruturada dos parâmetros gráficos.
- Conversão das figuras para imagens PNG em memória.
- Persistência dos gráficos no histórico da sessão.
- Separação entre histórico textual e conteúdo gráfico.
- Prevenção de solicitações gráficas duplicadas dentro de uma tentativa.
- Isolamento das solicitações gráficas entre retentativas da API.
- Tratamento de erros durante a geração dos gráficos.
- Liberação das figuras do Matplotlib após o processamento.
- Utilização do backend Agg para execução em servidores sem interface gráfica.

### Modelos econômicos disponíveis

| Modelo | Recursos |
|---|---|
| Oferta e demanda | Curvas lineares, preço e quantidade de equilíbrio |
| Custos de produção | CMg, CTMe, CVMe, CFMe e mínimo do CTMe |
| Maximização de lucro | Receita total, custo total, lucro econômico e quantidade ótima |

### Arquitetura do motor gráfico

1. Recebimento da pergunta do aluno.
2. Recuperação do contexto acadêmico pelo sistema RAG.
3. Envio da solicitação ao modelo Gemini.
4. Identificação da necessidade de representação gráfica.
5. Acionamento da ferramenta gráfica autorizada.
6. Captura dos parâmetros econômicos.
7. Processamento matemático e geração da figura.
8. Conversão da figura para PNG em memória.
9. Exibição da resposta acadêmica e do gráfico.
10. Armazenamento da resposta e da imagem no histórico da sessão.

### Validação econômica

| Cenário | Resultado |
|---|---|
| Quantidade de equilíbrio | 20 unidades |
| Preço de equilíbrio | R$ 60,00 |
| Quantidade de mínimo do CTMe | 11,18 unidades |
| Custo total médio mínimo | R$ 109,44 |
| Quantidade de maximização do lucro | 20 unidades |
| Receita total | R$ 3.600,00 |
| Custo total | R$ 2.500,00 |
| Lucro máximo | R$ 1.100,00 |

Os resultados correspondem aos cenários específicos utilizados durante a validação local.

### Validação técnica

| Sistema | Verificações aprovadas |
|---|---:|
| Motor gráfico | 14 |
| Motor matemático | 11 |
| Sistema RAG | 19 |
| Retentativas da API | 1 |
| Fallback automático | 1 |
| Total | 46 |

- Todos os testes automatizados executados foram aprovados.
- Integração local entre Gemini, RAG, SymPy e Matplotlib validada.
- Geração dos três modelos gráficos validada.
- Persistência dos gráficos durante a sessão validada.
- Preservação das mensagens anteriores validada.
- Ausência de novas chamadas à API durante a reexibição dos gráficos.
- Ausência de geração gráfica desnecessária em perguntas conceituais testadas.
- Dependências locais verificadas com pip check.

### Novos arquivos

- graficos.py: motor de visualização gráfica econômica.
- teste_graficos.py: testes automatizados do motor gráfico.

### Arquivos modificados

- app.py: processamento e exibição dos gráficos.
- conversa.py: armazenamento dos gráficos no histórico da sessão.
- ferramentas.py: ferramentas gráficas autorizadas para utilização pela IA.
- ia.py: captura das solicitações gráficas e integração com o Gemini.
- requirements.txt: inclusão das dependências gráficas.

### Novas dependências

- Matplotlib 3.11.2.
- NumPy 2.5.5.

### Limitações atuais

- Suporte inicial a modelos lineares de oferta e demanda.
- Suporte inicial a funções quadráticas de custos de produção.
- Ausência de gráficos interativos.
- Ausência de armazenamento permanente dos gráficos.
- Persistência limitada à sessão do Streamlit.
- Dependência da interpretação correta dos parâmetros pelo modelo Gemini.
- Ausência de suporte gráfico para todos os modelos microeconômicos, macroeconômicos e econométricos.
- Compatibilidade das novas dependências com o ambiente de produção ainda pendente de validação.

### Status

Versão funcional validada em ambiente local, com 46 verificações automatizadas aprovadas e integração gráfica operacional.

Publicação e validação no Streamlit Cloud pendentes.
## Versao 0.8 - Sistema Inteligente de Exercicios

- Geracao de exercicios fundamentados nos materiais academicos.
- Selecao de assunto, dificuldade e tipo de questao.
- Correcao automatica de questoes objetivas.
- Correcao discursiva com feedback pedagogico.
- Gabarito e resolucao comentada.
- Indicadores de aproveitamento.
- Preservacao dos resultados durante a sessao.
- 11 novos testes unitarios.

### Limitacoes conhecidas

- Resultados ainda nao possuem armazenamento permanente.
- Notas discursivas dependem da avaliacao da IA.
- Correcao matematica ainda requer validacao funcional.
- Gabaritos gerados pela IA podem conter erros.


## Versão 0.9 — Memória acadêmica persistente

### Funcionalidades implementadas

- Autenticação individual com Supabase.
- Banco de dados PostgreSQL.
- Persistência de conversas e gráficos.
- Histórico de exercícios, respostas e notas.
- Recuperação do histórico acadêmico.
- Isolamento dos registros por usuário com RLS.
- Prevenção de duplicidade dos resultados.

### Configuração adicional

Adicionar aos secrets do Streamlit:

- SUPABASE_URL
- SUPABASE_KEY (chave publicável)

### Validação técnica

- 88 testes unitários aprovados.
- 12 verificações básicas de segurança RLS aprovadas.
- Dependências e sintaxe verificadas.
- Validação local concluída.
- Validação em produção pendente.

### Próximas versões

- v0.9.1: Biblioteca privada individual.
- v0.10: Revisão inteligente personalizada.
- v0.11: Dashboard de desempenho.
- v0.12: RAG semântico.
- v0.13: Evolução matemática e gráfica.
- v1.0: Consolidação da plataforma.

### Limitações atuais

- Os PDFs ainda não possuem isolamento individual.
- A avaliação discursiva depende da IA.
- O sistema ainda não passou por auditoria completa de segurança.
## v0.10 - Revisão Inteligente Personalizada

### Novas funcionalidades

- Diagnóstico acadêmico por disciplina e assunto.
- Análise do histórico de exercícios e resultados.
- Cálculo automático do aproveitamento.
- Classificação do desempenho acadêmico.
- Identificação de questões incorretas e parcialmente corretas.
- Priorização dos assuntos com dificuldades.
- Geração de revisões personalizadas com inteligência artificial.
- Exemplos resolvidos e exercícios de reforço.
- Gabarito comentado e recomendações de estudo.
- Isolamento dos dados acadêmicos entre usuários.

### Validação

- 101 testes automatizados aprovados.
- 13 testes específicos do módulo de revisão.
- Dependências verificadas sem incompatibilidades.
- Testes funcionais locais aprovados.
- Isolamento entre contas validado na interface.

### Limitações atuais

- Diagnóstico preliminar para assuntos com menos de cinco questões respondidas.
- Revisões geradas ainda não possuem armazenamento permanente.
- Exercícios de reforço ainda não possuem correção interativa.
- Respostas geradas pela IA podem apresentar imprecisões.


---

## v0.11 — Painel de desempenho acadêmico

A versão v0.11 introduz um painel de acompanhamento
acadêmico individual, permitindo que o aluno acompanhe
seu progresso, identifique dificuldades e organize
suas prioridades de estudo.

### Novas funcionalidades

- Aproveitamento geral do aluno.
- Total de questões respondidas.
- Contagem de acertos, erros e acertos parciais.
- Quantidade de disciplinas e assuntos estudados.
- Quantidade de listas geradas e praticadas.
- Gráfico de evolução acadêmica diária e acumulada.
- Indicadores de desempenho por disciplina.
- Indicadores de desempenho por assunto.
- Filtros por disciplina.
- Identificação automática de prioridades de estudo.
- Integração com a revisão inteligente personalizada.
- Recuperação do histórico acadêmico pelo Supabase.
- Isolamento dos indicadores entre usuários.

### Classificação de desempenho

| Aproveitamento | Classificação |
|---|---|
| Menos de 50% | Dificuldade elevada |
| De 50% a menos de 70% | Precisa revisar |
| De 70% a menos de 90% | Bom desempenho |
| De 90% a 100% | Desempenho elevado |

A classificação exige pelo menos cinco questões
respondidas no grupo analisado.

Abaixo desse limite, o sistema apresenta um
diagnóstico preliminar.

O aproveitamento considera a média das notas,
incluindo os acertos parciais.

### Arquitetura

- desempenho.py: motor de análise estatística.
- teste_desempenho.py: testes automatizados.
- app.py: interface do painel acadêmico.
- memoria.py: recuperação dos dados persistentes.
- revisao.py: diagnóstico e classificação acadêmica.

Os indicadores são calculados deterministicamente
em Python, sem necessidade de chamadas à API de IA.

### Ambiente de desenvolvimento

Ambiente local validado:

- Windows 11.
- WSL 2.
- Ubuntu 26.04 LTS.
- Python 3.14.4.
- Ambiente virtual Python independente.
- Streamlit.
- Supabase.
- Matplotlib.
- NumPy.
- Scikit-learn.

O ambiente Linux foi adotado após bloqueios de
bibliotecas Python pelo controle de aplicativos
do Windows, sem desativar a proteção do sistema.

### Validação técnica

- 18 novos testes automatizados de desempenho.
- 119 testes automatizados aprovados no total.
- Dependências verificadas com pip check.
- Validação funcional dos indicadores.
- Validação dos filtros por disciplina.
- Validação dos gráficos de evolução.
- Validação da atualização após novos exercícios.
- Validação da persistência dos indicadores.
- Teste funcional de isolamento entre duas contas.
- Validação do painel sem histórico acadêmico.

### Limitações conhecidas

- Assuntos semelhantes com nomes diferentes podem
  ser contabilizados separadamente.
- Diagnósticos com poucas questões são preliminares.
- As datas da evolução acadêmica utilizam UTC.
- A causa de um ValueError observado na geração
  de exercícios ainda precisa ser investigada.
- Os indicadores dependem da qualidade dos
  exercícios, gabaritos e correções anteriores.
- Os testes de isolamento não substituem uma
  auditoria completa de segurança.
- A validação em produção permanece pendente.

### Próximas evoluções planejadas

- v0.12: RAG semântico.
- v0.13: aprimoramento matemático e gráfico.
- v1.0: consolidação da plataforma acadêmica.

---

## v0.11.1 — Manutenção e estabilidade

Versão dedicada à confiabilidade, segurança preventiva
e consistência dos dados acadêmicos.

### Melhorias implementadas

- Tratamento amigável da ausência de trechos relevantes.
- Tratamento de respostas inválidas na geração de exercícios.
- Validação da estrutura das questões geradas pela IA.
- Normalização dos nomes dos assuntos.
- Consolidação de variações de acentos, espaços e maiúsculas.
- Preservação dos registros acadêmicos originais.
- Padronização das datas no horário de Brasília.
- Correção do agrupamento diário do painel acadêmico.
- Formatação brasileira das datas na interface.
- Ampliação das regras de proteção do .gitignore.

### Horário e datas

Os registros persistentes continuam armazenados em UTC.

A apresentação das datas e o agrupamento diário
utilizam o fuso America/Sao_Paulo.

Datas inválidas ou ausentes recebem tratamento específico.

### Ambiente de desenvolvimento — Ubuntu WSL

Ambiente local validado:

- Windows 11.
- WSL 2.
- Ubuntu 26.04 LTS.
- Python 3.14.4.
- Ambiente virtual independente.
- Git e GitHub CLI.

O ambiente Linux permite desenvolver o projeto sem
desativar os mecanismos de segurança do Windows.

### Retomando o desenvolvimento

Abra o Ubuntu e execute:

```bash
cd /mnt/c/Users/mathe/professor-ia
source ~/.venvs/professor-ia/bin/activate
```

Os caminhos podem variar em outros computadores.

Verifique o ambiente:

```bash
python --version
git branch --show-current
git status
python -m pip check
```

### Executando a aplicação localmente

```bash
python -m streamlit run app.py --server.address 127.0.0.1
```

Acesse http://127.0.0.1:8501 pelo navegador.

Para interromper a aplicação, pressione Ctrl+C.

### Executando os testes automatizados

```bash
python -m unittest discover -s . -p "teste_*.py" -v
```

### Validação técnica

- 139 testes automatizados aprovados.
- 8 testes funcionais locais aprovados.
- 7 testes funcionais em produção aprovados.
- 20 novos testes em relação à v0.11.
- 6 testes de geração robusta.
- 6 testes de normalização de assuntos.
- 8 testes de datas e fuso horário.
- Dependências verificadas sem incompatibilidades.
- 14 novas regras de proteção no .gitignore.
- Auditoria preventiva de credenciais realizada.

### Segurança preventiva

- Credenciais locais excluídas do versionamento.
- Ambientes virtuais excluídos do versionamento.
- Materiais acadêmicos locais ignorados pelo Git.
- Proteção adicional para backups, logs e certificados.
- Busca por padrões conhecidos de credenciais no código
  e no histórico acessível do Git.
- Permissão 600 nas credenciais do GitHub CLI.

As verificações não substituem uma auditoria completa
de segurança.

### Limitações e pendências

- Token do GitHub CLI armazenado em texto simples,
  com acesso restrito ao proprietário.
- Normalização textual não identifica todos os sinônimos.
- Respostas da inteligência artificial podem conter erros.
- Diagnósticos com poucas questões são preliminares.
- Revisão do limite acumulado de chamadas à API.
- Renderização de algumas expressões LaTeX.
- Referências de imagens inválidas geradas pela IA.
- Possíveis imprecisões conceituais nas respostas.

### Novos arquivos

- datas.py
- teste_datas.py
- teste_geracao_robusta.py
- teste_normalizacao.py

### Status

Desenvolvimento concluído.
Publicação e validação em produção aprovadas.

---

## v0.12 — RAG híbrido e recuperação inteligente

### Objetivo

Melhorar a recuperação de conteúdo acadêmico,
combinando busca lexical e semântica, reduzindo
o contexto desnecessário enviado à inteligência artificial.

### Funcionalidades implementadas

- Motor de busca lexical baseado em TF-IDF.
- Motor de busca semântica baseado em embeddings.
- Modelo gemini-embedding-2 com 768 dimensões.
- Similaridade de cosseno.
- Motor híbrido com fusão ponderada de rankings (RRF).
- Cache de embeddings com reutilização de índices.
- Fallback lexical em caso de falha do motor semântico.
- Filtro de relevância semântica.
- Integração com a sala de aula e exercícios.
- Benchmark acadêmico comparativo.
- Diagnóstico da recuperação de fragmentos.

### Configuração inicial

- Peso semântico: 70%.
- Peso lexical: 30%.
- Constante RRF: 60.
- Limite de similaridade na integração: 0.60.
- Até 5 fragmentos recuperados por consulta.

### Benchmark acadêmico

O benchmark semântico utilizou 50 perguntas:

- 40 perguntas com resposta esperada.
- 10 perguntas sem resposta no material de referência.

Com limite de similaridade de 0.70:

- Hit Rate@1: 97,5%.
- Hit Rate@5: 97,5%.
- Recall@5: 97,5%.
- MRR: 0,975.
- Rejeição correta: 100%.

Os testes funcionais com materiais reais demonstraram
a necessidade de ajustar o limite de similaridade.

O limite de 0.60 foi adotado como configuração inicial
da integração, sem garantia de validade universal.

### Validação técnica

- 352 testes automatizados aprovados.
- 3 testes funcionais finais locais aprovados.
- Recuperação de conteúdo acadêmico validada.
- Reutilização do cache validada.
- Rejeição de pergunta irrelevante validada.
- Geração e correção de exercícios validadas.

Em uma consulta sobre custo marginal:

- Contexto original: 14.780 caracteres.
- Contexto recuperado: 796 caracteres.
- Redução do contexto: 94,6%.

Esse resultado representa uma consulta específica,
não uma média geral de desempenho.

### Limitações e pendências

- O limite de similaridade pode exigir ajustes futuros.
- Perguntas relevantes podem ser rejeitadas.
- Perguntas irrelevantes podem recuperar fragmentos.
- A redução do contexto não garante maior precisão.
- Os benchmarks não representam todos os materiais.
- A latência da recuperação local não representa
  o tempo total das chamadas à API.
- Respostas e gabaritos gerados pela IA podem conter erros.
- Validação em produção: 4 testes funcionais aprovados.

### Status

Desenvolvimento concluído.
Validação local aprovada.
Publicação e validação em produção aprovadas.

---

## v0.13 — Matemática econômica e gráficos avançados

### Objetivo

Aumentar a precisão dos cálculos econômicos e melhorar
a apresentação matemática e gráfica das aulas.

### Funcionalidades implementadas

- Normalização de expressões matemáticas em LaTeX.
- Melhoria da renderização de fórmulas na sala de aula.
- Preservação das mensagens originais do usuário.
- Normalização das respostas no histórico.
- Cálculos econômicos com SymPy e valores exatos.
- Equilíbrio de mercado com oferta e demanda lineares.
- Cálculo dos excedentes do consumidor e do produtor.
- Indicadores de custos de produção.
- Gráfico de excedentes econômicos com áreas sombreadas.
- Gráfico de maximização de lucro por análise marginal.
- Integração das novas ferramentas com a inteligência artificial.

### Validação técnica

- 401 testes automatizados aprovados.
- 49 novos testes em relação à v0.12.
- Renderização matemática validada visualmente.
- Gráfico de excedentes econômicos validado localmente.
- Gráfico de maximização de lucro validado localmente.
- Compatibilidade inicial com Base44 Code verificada.
- Desenvolvimento assistido por Base44 e ChatGPT.

### Resultados dos testes econômicos

Equilíbrio de mercado:

- Quantidade de equilíbrio: 20 unidades.
- Preço de equilíbrio: R$ 60.
- Excedente do consumidor: R$ 400.
- Excedente do produtor: R$ 400.
- Excedente total: R$ 800.

Maximização de lucro:

- Quantidade ótima: 10 unidades.
- Receita total: R$ 500.
- Custo total: R$ 400.
- Lucro econômico: R$ 100.

### Limitações e pendências

- A IA pode apresentar imprecisões conceituais.
- A descrição textual dos gráficos pode divergir
  dos limites dos eixos e do formato das curvas.
- Os modelos econômicos possuem hipóteses específicas.
- A normalização LaTeX não cobre todas as expressões possíveis.
- A formatação matemática de exercícios e revisão
  ainda precisa de melhorias.
- A execução das novas ferramentas pela IA ainda
  precisa de confirmação específica pelos logs.
- A IA pode gerar gráficos ASCII desnecessários.
- A geração simultânea de gráficos e explicações
  pode produzir respostas incompletas.
- A condição de segunda ordem pode ser omitida.

### Validação em produção

- Gráfico de excedentes econômicos aprovado.
- Cálculos de equilíbrio e excedentes aprovados.
- Gráfico de maximização de lucro aprovado.
- Resolução matemática complementar aprovada.
- Resposta simultânea de cálculo e gráfico incompleta.
- Validação funcional concluída com ressalvas.

### Status

Desenvolvimento concluído.
401 testes automatizados aprovados.
Validação local aprovada.
Publicação concluída.
Validação em produção concluída com ressalvas.

---

## v1.0 — Arquitetura multimodelo

### Fase 0 — Contratos e adaptador Gemini

- Contratos independentes de provedor.
- Registro de provedores de inteligencia artificial.
- Adaptador Gemini com comportamento preservado.
- Desacoplamento da geracao de respostas.
- 429 testes automatizados aprovados.

Status: concluida na branch de desenvolvimento.

### Fase 1 — Orquestrador proprio

#### Funcionalidades implementadas

- Orquestracao independente do provedor.
- Controle explicito das chamadas de ferramentas.
- Desativacao do function calling automatico do SDK.
- Registro e validacao das nove ferramentas economicas.
- Validacao de argumentos numericos.
- Limites de chamadas, execucoes e rodadas.
- Deduplicacao de execucoes de ferramentas.
- Taxonomia de erros dos provedores.
- Retry com espera exponencial.
- Fallback entre modelos com orcamento compartilhado.
- Isolamento de resultados graficos entre sessoes.
- Contabilizacao acumulada de tokens.
- Preservacao de identificadores e thought signatures.
- Integracao com a interface existente.

#### Validacao tecnica

- 449 testes automatizados aprovados.
- 20 testes adicionais em relacao a Fase 0.
- Tempo de execucao da suite: 2,067 segundos.
- Dois testes funcionais aprovados com a API real.
- Equilibrio de mercado calculado corretamente.
- Excedentes economicos calculados corretamente.
- Grafico e explicacao matematica entregues juntos.
- Execucao das ferramentas confirmada pelos logs.
- Cache e recuperacao hibrida do RAG preservados.

#### Consumo observado

Teste 1 - Equilibrio de mercado:

- Chamadas ao modelo: 2.
- Execucoes de ferramentas: 1.
- Tokens de entrada: 9085.
- Tokens de saida: 766.
- Total: 9851 tokens.

Teste 2 - Excedentes economicos e grafico:

- Chamadas ao modelo: 2.
- Execucoes de ferramentas: 2.
- Tokens de entrada: 10818.
- Tokens de saida: 1394.
- Total: 12212 tokens.

#### Limitacoes e pendencias

- Metadados de raciocinio, cache de tokens e ferramentas
  indisponiveis nos testes reais.
- Requisicoes internas do SDK ainda nao auditadas.
- Custo efetivamente faturado ainda nao verificado.
- Referencias bibliograficas da IA nao auditadas.
- Fallback e retry validados por testes simulados.
- Otimizacao de prompts e historico reservada a Fase 3.
- Adaptadores OpenAI e Claude reservados a Fase 2.
- RAG e modelo de embeddings mantidos sem recalibracao.

#### Status

Implementacao concluida.
Validacao automatizada aprovada.
Validacao funcional local aprovada.
Publicacao em producao reservada para etapa posterior.

#### Validacao funcional complementar

- Gemini validado na sala de aula com API real.
- Equilibrio de mercado correto: Q = 20 e P = 60.
- Grafico de oferta e demanda gerado corretamente.
- RAG hibrido recuperou cinco fragmentos.
- Contexto reduzido de 14780 para 4488 caracteres.
- Tres chamadas ao modelo e duas execucoes de ferramentas.
- 13982 tokens de entrada e 1081 de saida.
- Total registrado: 15063 tokens.
- Nenhuma falha de encerramento observada.

### v1.0 — Fase 2: integracao multimodelo

- Integracao dos provedores Google Gemini, OpenAI e Claude.
- Selecao individual do provedor pela interface.
- Disponibilidade condicionada as credenciais configuradas.
- Fallback entre modelos do mesmo provedor.
- Encerramento seguro dos clientes apos a geracao.
- Cache de revisao separado por provedor.
- Gemini permanece responsavel pelos embeddings.
- 462 testes aprovados ao final da fase, em duas execucoes.
- Gemini validado em ambiente local.
- OpenAI e Claude validados por simulacoes, sem chamadas reais.

### v1.0 — Fase 3: otimizacao de consumo e custos

Validacao local: 27/12/2026.

#### Implementacoes

- Registro estruturado de consumo por chamada, modelo e provedor.
- Identificacao individual de cada geracao.
- Registro de duracao, sucesso, falhas e tokens conhecidos.
- Estimativa financeira em USD mediante tarifas configuradas.
- Distincao entre valores desconhecidos e valores iguais a zero.
- Historico limitado a 8 mensagens e 8000 caracteres.
- Preservacao do historico integral armazenado.
- Aviso quando parte do historico for omitida.
- Compactacao do prompt principal.
- Prompts especializados para geracao e correcao de exercicios.
- Exclusao das ferramentas graficas nas operacoes de exercicios.
- Preservacao das quatro ferramentas matematicas.
- Orcamento de 60000 tokens conhecidos por geracao.
- Orcamento compartilhado entre tentativas e fallback.
- Preservacao do contexto academico dos exercicios.
- Nenhuma alteracao no banco de dados ou no algoritmo RAG.

#### Reducao de contexto fixo

| Componente | Antes | Depois | Reducao |
|---|---:|---:|---:|
| Prompt principal | 5310 | 2738 | 48,44% |
| Prompt de geracao de exercicios | 5310 | 486 | 90,85% |
| Prompt de correcao de exercicios | 5310 | 518 | 90,24% |
| Esquemas de ferramentas dos exercicios | 4709 | 2040 | 56,68% |
| Contexto fixo da geracao de exercicios | 10019 | 2526 | 74,79% |
| Contexto fixo da correcao de exercicios | 10019 | 2558 | 74,47% |

Valores em caracteres. O contexto fixo considera as
instrucoes de sistema e os esquemas de ferramentas,
sem incluir perguntas, respostas ou material academico.

#### Validacao comparativa da sala de aula

Modelo: gemini-3.5-flash-lite.

Problema de equilibrio de mercado:
demanda P = 100 - 2Q e oferta P = 20 + 2Q.

Resultado correto: Q = 20 e P = 60.

| Indicador | Fase 1 | Fase 2 | Fase 3 |
|---|---:|---:|---:|
| Tokens de entrada | 9085 | 13982 | 11774 |
| Tokens de saida | 766 | 1081 | 1097 |
| Total de tokens | 9851 | 15063 | 12871 |
| Chamadas | 2 | 3 | 3 |
| Execucoes de ferramentas | 1 | 2 | 2 |

Reducao observada frente a Fase 2:

- Tokens de entrada: 15,79%.
- Total de tokens: 14,55%.
- Economia observada: 2192 tokens.
- Orcamento utilizado: 21,45%.
- Duracao acumulada das chamadas: 10,51 segundos.
- Grafico e resolucao matematica apresentados corretamente.

#### Validacao dos exercicios especializados

Exercicio matematico de nivel intermediario.

Demanda P = 100 - 2Q e oferta P = 10 + Q.

Resultado correto: Q = 30 e P = 40.

Resposta do aluno corrigida com nota de 100%.

| Indicador | Geracao | Correcao |
|---|---:|---:|
| Tokens de entrada | 2265 | 2935 |
| Tokens de saida | 359 | 125 |
| Total de tokens | 2624 | 3060 |
| Chamadas | 2 | 2 |
| Execucoes matematicas | 1 | 1 |
| Orcamento utilizado | 4,37% | 5,10% |

Consumo do ciclo completo do exercicio: 5684 tokens.

Consumo total dos tres fluxos validados: 18555 tokens.

#### Testes automatizados

- 6 testes de registro de consumo.
- 8 testes de estimativa financeira.
- 9 testes de limitacao de historico.
- 4 testes de especializacao.
- 9 testes de controle de orcamento.
- Total de novos testes: 36.
- Suite completa: 498 testes aprovados em 2,580 segundos.

#### Limitacoes conhecidas

- A reducao observada de tokens nao representa uma media
  estatistica nem uma economia financeira comprovada.
- O consumo da Fase 3 foi superior ao teste da Fase 1,
  que utilizou menos chamadas.
- Nao existe medicao anterior equivalente para os exercicios.
- Tarifas reais ainda nao configuradas.
- Estimativas financeiras nao auditadas contra faturamento.
- Metadados de cache, raciocinio e ferramentas podem faltar.
- Chamadas internas dos SDKs nao sao integralmente auditadas.
- O limite de tokens nao constitui teto financeiro garantido.
- Uma chamada pode ultrapassar o limite antes de retornar.
- Tokens desconhecidos nao integram o limite conhecido.
- Novas geracoes possuem orcamentos independentes.
- Mensagens muito extensas podem ser omitidas integralmente.
- Referencias ao PDF nao foram auditadas individualmente.
- Imprecisao conceitual pontual na explicacao da formacao
  do preco de equilibrio, apesar dos calculos corretos.
- Formatacao LaTeX irregular no modulo de exercicios.
- OpenAI e Claude ainda sem validacao real de API.
- Validacao restrita ao ambiente local.

### v1.0 — Decisao arquitetural sobre embeddings

Decisao registrada em 27/12/2026.

A Fase 4 (embeddings multimodelo) foi adiada.

A arquitetura de geracao de respostas permanece
independente do mecanismo de embeddings.

O estudante pode selecionar os provedores de geracao
disponiveis, enquanto o Gemini permanece responsavel
pelos embeddings e pela recuperacao semantica.

Motivos da decisao:

- Preservar o RAG hibrido previamente validado.
- Preservar os indices e caches existentes.
- Evitar recalibracoes desnecessarias.
- Reduzir riscos de regressao e custos de desenvolvimento.
- Priorizar melhorias na experiencia academica.

A implementacao futura de embeddings multimodelo
devera considerar isolamento dos indices por modelo,
compatibilidade vetorial, versionamento do cache,
migracao e validacao comparativa da recuperacao.

O ciclo de implementacao multimodelo da v1.0
encerra-se na Fase 3, com 498 testes aprovados.

A validacao real de OpenAI e Claude, a auditoria
financeira e a validacao em producao permanecem
pendentes.

### v1.0 — Validacao final em producao

Data: 27/12/2026.

Ambiente: Streamlit Cloud.
Commit funcional publicado: 95ae6c9.

#### Resultados

1. Inicializacao e autenticacao: aprovadas.
   Seletor de IA disponivel e Gemini selecionado.
   Materiais academicos anteriores preservados.

2. Sala de aula: aprovada com ressalvas.
   Demanda P = 100 - 2Q e oferta P = 20 + 2Q.
   Equilibrio correto: Q = 20 e P = 60.
   Resolucao matematica e grafico corretos.
   Referencias academicas apresentadas.

3. Geracao de exercicio: aprovada.
   Exercicio matematico sobre equilibrio de mercado.
   Demanda P = 100 - 2Q e oferta P = 10 + Q.
   Enunciado valido e equacoes renderizadas.

4. Correcao automatica: aprovada.
   Equilibrio correto: Q = 30 e P = 40.
   Nota atribuida: 100%.
   Feedback e gabarito matematicamente corretos.

5. Persistencia: indicadores preservados na
   verificacao final informada pelo usuario.
   - 20 questoes respondidas.
   - 14 acertos e 6 erros.
   - Aproveitamento de 70%.
   - 8 listas praticadas e 12 geradas.
   - 2 disciplinas e 6 assuntos estudados.
   - Historico de evolucao academica preservado.

#### Balanco da versao

- 498 testes automatizados aprovados localmente.
- 97 novos testes em relacao a v0.13.
- 5 fluxos funcionais verificados em producao.
- Gemini validado com chamadas reais.
- OpenAI e Claude integrados experimentalmente.
- RAG hibrido e embeddings Gemini preservados.
- Controle de consumo e orcamento implementados.
- Fase 4 de embeddings multimodelo adiada.

#### Limitacoes e melhorias futuras

- OpenAI e Claude sem validacao real de API.
- Tarifas financeiras reais nao configuradas.
- Consumo em producao nao auditado pelos logs.
- Orcamento de tokens nao garante teto financeiro.
- Reducao de tokens baseada em teste local pontual.
- Referencias aos PDFs nao auditadas individualmente.
- Imprecisoes conceituais pontuais na sala de aula.
- Formulacao inadequada sobre excesso de oferta
  e excesso de demanda na resposta validada.
- Quebras de linha e formatacao matematica
  inconsistentes nas respostas e gabaritos.
- Diversidade dos exercicios nao avaliada.
- Correcao de respostas incorretas e parcialmente
  corretas nao testada em producao nesta versao.
- Auditoria de seguranca preliminar, nao exaustiva.

A v1.0 consolida a arquitetura multimodelo.
As proximas evolucoes deverao priorizar a
experiencia academica e a qualidade da interface.

## v1.1 — Reformulacao visual e experiencia do usuario

Inicio do planejamento: 01/01/2027.
Versao de referencia: v1.0.
Commit de referencia: 562c478.

### Objetivos

- Modernizar a interface academica.
- Melhorar navegacao e usabilidade.
- Aprimorar a apresentacao matematica.
- Preservar a infraestrutura da v1.0.
- Melhorar responsividade e acessibilidade.

### Identidade visual aprovada

Cor oficial da marca: bordo.

Tema escuro: Midnight Bordeaux.
- Fundo: #0B1120.
- Menu lateral: #111827.
- Superficies: #151E30.
- Bordo institucional: #800020.
- Destaques: #C86B85.
- Texto: #F8FAFC.

Tema claro: Bordeaux Light.
- Fundo: #F7F5F2.
- Menu lateral: #800020.
- Superficies: #FFFFFF.
- Destaques: #800020.
- Texto: #25202A.

Cores pedagogicas:
- Verde: acertos e sucesso.
- Vermelho: erros e falhas.
- Amarelo: acertos parciais e atencao.
- Azul: informacoes e orientacoes.

O estudante devera poder escolher seu tema.
As cores serao complementadas por textos e simbolos.

### Roadmap

- Fase 0: diagnostico e planejamento.
- Fase 1: design system e temas.
- Fase 2: modularizacao, navegacao e inicio.
- Fase 3: sala de aula.
- Fase 4: biblioteca e exercicios.
- Fase 5: revisao e desempenho.
- Fase 6: responsividade e acessibilidade.
- Fase 7: validacao e publicacao.

### Decisoes tecnologicas

- Manter Streamlit 1.67.0 como base inicial.
- Priorizar configuracoes e componentes nativos.
- Evitar CSS dependente de estruturas internas.
- Utilizar Base44 como apoio opcional a prototipacao.
- Preservar arquitetura multimodelo, RAG e Supabase.
- Preservar motores matematico e grafico.
- Preservar controle de consumo de IA.
- Desenvolver em branch independente da main.

### Fase 0 — Diagnostico

- Ambiente e repositorio verificados.
- Componentes da interface mapeados.
- Seis telas analisadas visualmente.
- app.py possui 1104 linhas.
- exercicios.py possui 626 linhas.
- desempenho.py possui 287 linhas.
- Configuracoes independentes de temas identificadas.
- Cores semanticas configuraveis identificadas.
- Branch desenvolvimento-v1.1 criada.

### Pendencias de validacao

- Alternancia individual dos temas.
- Persistencia da preferencia visual.
- Contraste e acessibilidade.
- Diagnostico da tela de login.
- Responsividade em dispositivos moveis.
- Consistencia dos indicadores academicos.
- Viabilidade dos prototipos no Streamlit.
- Disponibilidade de creditos no Base44.

A v1.1 nao contempla migracao de frontend,
recalibracao do RAG ou embeddings multimodelo.

### Fase 1 — Design system e temas

Status: concluida com ressalvas.

#### Implementacoes

- Temas Midnight Bordeaux e Bordeaux Light.
- Alternancia pelo menu nativo do Streamlit.
- Paletas institucionais e pedagogicas.
- Ajustes de contraste das cores funcionais.
- Camada visual reutilizavel em interface.py.
- Cabecalhos, cartoes e indicadores academicos.
- Selos, barras de progresso e estados vazios.
- Mensagens e icones padronizados.
- Prototipo independente com dados ficticios.

#### Validacao

- 32 novos testes automatizados.
- Suite completa: 530 testes aprovados localmente.
- Validacao visual dos dois temas.
- Verde para acertos preservado.
- Vermelho para erros preservado.
- Amarelo para acertos parciais preservado.
- Azul para informacoes preservado.
- Nenhuma nova dependencia adicionada.
- Infraestrutura academica preservada.

#### Integracao

- Apoio do Base44 na implementacao.
- Pull Request #3 revisado e integrado.
- Commit da implementacao: 846983f.
- Commit de integracao: 49efabe.
- Branch: desenvolvimento-v1.1.
- Main e versao v1.0 preservadas.

#### Limitacoes e pendencias

- Identificacao do tema pode ficar defasada
  ate o recarregamento da pagina.
- Persistencia individual da preferencia visual
  ainda nao comprovada.
- Contraste do preenchimento do botao principal
  na barra lateral clara: 2,09:1.
- Alguns titulos de indicadores aparecem cortados.
- Distribuicao de espaco precisa ser aprimorada.
- Responsividade em dispositivos moveis pendente.
- Acessibilidade integral ainda nao certificada.
- Preview do app principal no Base44 bloqueado
  por credenciais ficticias do Supabase.
- Componentes ainda nao integrados ao app.py.
- Indicadores do prototipo sao demonstrativos.

A Fase 2 utilizara o design system na aplicacao
real, preservando as regras de negocio existentes.

### Fase 2 — Modularizacao, navegacao e inicio

Status: implementada e validada localmente.

#### Implementacoes

- Modulo independente navegacao.py.
- Modulo independente pagina_inicio.py.
- Navegacao organizada por grupos funcionais.
- Identificacao visual da pagina ativa.
- Icones institucionais padronizados.
- Reformulacao visual do login.
- Logout reposicionado na barra lateral.
- Nova pagina inicial com indicadores reais.
- Consulta do desempenho persistido.
- Atalhos funcionais para as paginas academicas.
- Integracao dos componentes do design system.
- Ajustes de alinhamento e hierarquia visual.
- Preservacao dos provedores de IA existentes.

#### Validacao

- 8 novos testes de navegacao.
- 11 novos testes da pagina inicial.
- 11 testes de autenticacao preservados e adaptados.
- Suite completa: 549 testes aprovados.
- Tempo de execucao local: 2,702 segundos.
- Nenhuma falha ou erro na suite final.
- Validacao visual dos dois temas.
- Navegacao pelas seis paginas verificada.
- Login valido, invalido e campos vazios verificados.
- Indicadores corretos imediatamente apos login.
- Botao de acesso a sala de aula funcional.
- Quatro atalhos academicos funcionais.

#### Indicadores observados na validacao

- 1 material cadastrado.
- 20 questoes respondidas.
- 70% de aproveitamento.
- 2 disciplinas estudadas.

Os indicadores correspondem aos dados da conta
utilizada na validacao, sem valores ficticios.

#### Limitacoes e pendencias

- Modularizacao das demais paginas ainda pendente.
- Responsividade em dispositivos moveis pendente.
- Acessibilidade integral ainda nao certificada.
- Persistencia individual do tema nao comprovada.
- Contraste do item ativo no menu claro pendente.
- Desempenho das consultas iniciais nao mensurado.
- Validacao realizada localmente, nao em producao.
- Testes de autenticacao nao constituem nova
  auditoria de seguranca do Supabase.

A Fase 3 sera dedicada a reformulacao da sala
de aula, preservando a infraestrutura academica,
o RAG e a arquitetura multimodelo existentes.

### Fase 3 — Sala de aula

Status: concluida e validada localmente em 02/01/2027.

Implementacoes:
- Modularizacao da sala de aula em pagina_sala_aula.py.
- Controles academicos reorganizados.
- Seletor segmentado com quatro modos de aprendizagem.
- Identidade visual do professor nas mensagens.
- Historico recolhivel e gerenciamento de conversas.
- Renderizacao compartilhada de respostas e graficos.
- Graficos adaptados aos temas Midnight Bordeaux e Bordeaux Light.
- Bloqueio de novas perguntas durante pendencias de salvamento.
- Ajuste da hierarquia dos titulos.
- Ocultacao visual de blocos JSON graficos reconhecidos.

Validacao:
- 560 testes aprovados em 4,287 segundos.
- 11 novos testes automatizados.
- Cinco tipos de graficos testados nos dois temas.
- Preservacao dos dados das curvas testada.
- Controles validados visualmente nos dois temas.
- Geracao real com Gemini aprovada.
- Equilibrio: quantidade 20 e preco 60.
- Excedentes: consumidor 400, produtor 400 e total 800.
- Renderizacao LaTeX e grafico tematico aprovados.
- Conversa e grafico recuperados apos novo login.
- Remocao visual do JSON confirmada.

Limitacoes e pendencias:
- Graficos armazenados mantem o tema original.
- Contraste e responsividade serao tratados na Fase 6.
- Persistencia segura do login apos F5 prevista para a Fase 7.
- Falhas reais de salvamento ainda nao foram simuladas.
- Graficos novos no tema claro testados automaticamente,
  sem nova geracao real pela IA.
- Referencias bibliograficas nao auditadas nesta fase.
- Filtragem visual limitada aos formatos JSON reconhecidos.
- Validacao local, sem publicacao em producao.

RAG, prompts, arquitetura multimodelo, calculos economicos
e estrutura do Supabase preservados.

### Fase 4 — Biblioteca de materiais e exercicios

Status: concluida e validada localmente em 02/01/2027.

Implementacoes:
- Biblioteca modularizada em pagina_materiais.py, fora do app.py.
- Materiais agrupados por disciplina, com contagem por grupo.
- Indicadores de materiais e de disciplinas com arquivos.
- Envio com revisao do PDF antes de salvar (paginas e palavras).
- Estados vazio, de carregamento, de sucesso e de erro padronizados.
- Confirmacao de exclusao mantida e bloqueio por conversa pendente.
- Validacoes de PDF, limite de 20 MB e isolamento por usuario preservados.
- Exercicios reorganizados em pagina_exercicios.py em quatro etapas:
  configuracao, resolucao, correcao e resultados.
- Controles de disciplina, material, assunto, dificuldade, tipo e quantidade
  com chaves proprias, preservando as escolhas entre interacoes.
- Alternativas em formulario e respostas discursivas em area de texto.
- Formulas normalizadas por formatacao_matematica em enunciados, gabaritos,
  explicacoes e feedbacks.
- Selos semanticos a partir da nota ja calculada: verde para acertos,
  amarelo para acertos parciais e vermelho para erros.
- Historico de listas em secao recolhivel, com abertura de listas anteriores.
- Correcao pendente com nova tentativa de salvamento preservada.
- exercicios.py mantem apenas o dominio: geracao, validacao e correcao.

Validacao:
- 598 testes aprovados (560 anteriores e 38 novos).
- 16 novos testes para a biblioteca e 22 para exercicios.
- Estados vazios, PDF invalido, falhas de leitura e de salvamento cobertos.
- Exclusao testada com e sem confirmacao e com conversa pendente.
- Contratos de persistencia verificados por teste
  (salvar_exercicio, salvar_resultado e recuperar_lista).
- Paginas validadas visualmente nos temas Midnight Bordeaux e Bordeaux Light.
- git diff --check sem erros.

Limitacoes e pendencias:
- Validacao visual feita com dados ficticios, sem login real no Supabase.
- Revisao inteligente e desempenho ainda dentro do app.py.
- Responsividade em dispositivos moveis pendente.
- Upload real de PDF nao testado automaticamente (depende do Supabase).
- Historico limitado ao que a consulta inicial carrega.
- Persistencia individual do tema nao comprovada.
- Validacao local, sem publicacao em producao.

RAG, embeddings, prompts, arquitetura multimodelo, calculos economicos,
regras de geracao e correcao dos exercicios, estrutura do Supabase,
RLS e autenticacao preservados.
