# Professor IA

![Versão](https://img.shields.io/badge/versão-0.5-blue)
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

## Estrutura do projeto

```text
professor-ia/
├── app.py
├── ia.py
├── biblioteca.py
├── conversa.py
├── matematica.py
├── ferramentas.py
├── teste_matematica.py
├── teste_retry.py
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

```bash
python teste_matematica.py
```

Para testar a recuperação de erros temporários:

```bash
python teste_retry.py
```

## Histórico de versões

| Versão | Desenvolvimento |
|---|---|
| 0.1 | Estrutura inicial da aplicação |
| 0.2 | Integração com IA e materiais acadêmicos |
| 0.3 | Memória conversacional |
| 0.4 | Qualidade acadêmica e estabilidade |
| 0.5 | Motor matemático simbólico |

## Roadmap

- [x] Estrutura inicial.
- [x] Integração com inteligência artificial.
- [x] Leitura de materiais acadêmicos.
- [x] Memória conversacional.
- [x] Aprimoramento da qualidade acadêmica.
- [x] Tratamento de erros temporários.
- [x] Motor matemático simbólico.
- [ ] Motor de gráficos econômicos.
- [ ] Recuperação inteligente de conteúdo (RAG).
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

Versão atual: 0.5.1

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

Versão funcional validada em ambiente local e na nuvem,
com pendências de validação e melhorias futuras.
