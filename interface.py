"""Camada de apresentação reutilizável do Professor IA v1.1.

Design system dos temas aprovados: Midnight Bordeaux (escuro) e Bordeaux
Light (claro). Este módulo é somente apresentação:

- não importa módulos de IA, RAG, Supabase, autenticação ou persistência;
- não define critérios nem limites de classificação acadêmica: recebe
  valores, rótulos e classificações já determinados pela aplicação;
- usa apenas componentes e configurações públicas do Streamlit 1.67.0,
  sem CSS dependente de seletores internos.

Exemplo de uso:

    import interface

    interface.cabecalho("Professor IA", "Economia", icone="school")
    with interface.cartao("Aproveitamento", icone="insights"):
        interface.indicador("Exercícios respondidos", 12)
"""

from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType
from typing import Any, Mapping, Sequence

import streamlit as st

__all__ = [
    "TEMA_CLARO",
    "TEMA_ESCURO",
    "META_TEXTO",
    "META_CONTROLE",
    "Tom",
    "Paleta",
    "PALETA_ESCURA",
    "PALETA_CLARA",
    "PALETAS",
    "ICONES",
    "CORES_SELO",
    "tema_ativo",
    "paleta",
    "luminancia_relativa",
    "contraste",
    "combinacoes_funcionais",
    "icone_material",
    "cabecalho",
    "secao",
    "cartao",
    "indicador",
    "linha_indicadores",
    "selo",
    "barra_progresso",
    "estado_vazio",
    "mensagem_sucesso",
    "mensagem_erro",
    "mensagem_atencao",
    "mensagem_informacao",
]

TEMA_ESCURO = "dark"
TEMA_CLARO = "light"

# Limites de acessibilidade (WCAG 2.1 AA) usados pelos testes e pelo protótipo.
META_TEXTO = 4.5
META_CONTROLE = 3.0


@dataclass(frozen=True)
class Tom:
    """Cor funcional: o texto usado sobre o seu próprio fundo."""

    texto: str
    fundo: str


@dataclass(frozen=True)
class Paleta:
    """Paleta imutável de um tema."""

    nome: str
    fundo: str
    superficie: str
    superficie_menu: str
    texto: str
    texto_menu: str
    texto_secundario: str
    borda_decorativa: str
    borda_controle: str
    bordo: str
    destaque: str
    destaque_controle: str
    sucesso: Tom
    erro: Tom
    atencao: Tom
    informacao: Tom


PALETA_ESCURA = Paleta(
    nome="Midnight Bordeaux",
    fundo="#0B1120",
    superficie="#151E30",
    superficie_menu="#111827",
    texto="#F8FAFC",
    texto_menu="#F8FAFC",
    texto_secundario="#C2CBD8",
    borda_decorativa="#29364B",
    borda_controle="#64748B",
    bordo="#800020",
    destaque="#C86B85",
    destaque_controle="#A8516A",
    sucesso=Tom(texto="#34D399", fundo="#12291F"),
    erro=Tom(texto="#F87171", fundo="#2A1519"),
    atencao=Tom(texto="#FBBF24", fundo="#2A2110"),
    informacao=Tom(texto="#60A5FA", fundo="#10202F"),
)

PALETA_CLARA = Paleta(
    nome="Bordeaux Light",
    fundo="#F7F5F2",
    superficie="#FFFFFF",
    superficie_menu="#800020",
    texto="#25202A",
    texto_menu="#FFFFFF",
    texto_secundario="#5C5561",
    borda_decorativa="#E4DCE0",
    borda_controle="#8B8592",
    bordo="#800020",
    destaque="#800020",
    destaque_controle="#800020",
    sucesso=Tom(texto="#15803D", fundo="#ECF8F1"),
    erro=Tom(texto="#B91C1C", fundo="#FBEAEA"),
    atencao=Tom(texto="#8A5306", fundo="#FBF1DC"),
    informacao=Tom(texto="#1D4ED8", fundo="#E8EEFC"),
)

PALETAS = MappingProxyType({TEMA_ESCURO: PALETA_ESCURA, TEMA_CLARO: PALETA_CLARA})

# Ícones Material padronizados. Os componentes aceitam tanto o nome curto
# ("school") quanto a referência completa (":material/school:").
ICONES = MappingProxyType(
    {
        "inicio": ":material/home:",
        "aula": ":material/school:",
        "biblioteca": ":material/menu_book:",
        "exercicio": ":material/quiz:",
        "desempenho": ":material/insights:",
        "revisao": ":material/rate_review:",
        "sucesso": ":material/check_circle:",
        "erro": ":material/error:",
        "atencao": ":material/warning:",
        "informacao": ":material/info:",
        "vazio": ":material/inbox:",
    }
)

CORES_SELO = MappingProxyType(
    {
        "sucesso": "green",
        "erro": "red",
        "atencao": "yellow",
        "informacao": "blue",
        "neutro": "gray",
    }
)


def _tipo_tema_contexto() -> str | None:
    """Tipo do tema informado pela API pública `st.context.theme`."""
    try:
        return st.context.theme.type
    except Exception:
        return None


def tema_ativo() -> str:
    """Tema ativo: "dark" ou "light".

    Consulta `st.context.theme.type` e, quando o contexto não informa o tema,
    usa a configuração pública `theme.base`. Sem informação, assume o escuro.
    """
    tipo = _tipo_tema_contexto()
    if tipo in PALETAS:
        return tipo
    try:
        base = st.get_option("theme.base")
    except Exception:
        base = None
    return base if base in PALETAS else TEMA_ESCURO


def paleta(tema: str | None = None) -> Paleta:
    """Paleta do tema informado ou do tema ativo."""
    return PALETAS[tema if tema in PALETAS else tema_ativo()]


def _componentes(cor: str) -> tuple[float, float, float]:
    valor = str(cor).strip()
    if not valor.startswith("#") or len(valor) != 7:
        raise ValueError(f"Cor hexadecimal inválida: {cor!r}")
    try:
        return tuple(int(valor[i : i + 2], 16) / 255 for i in (1, 3, 5))
    except ValueError as erro:
        raise ValueError(f"Cor hexadecimal inválida: {cor!r}") from erro


def luminancia_relativa(cor: str) -> float:
    """Luminância relativa de uma cor hexadecimal `#RRGGBB`."""

    def linear(canal: float) -> float:
        return canal / 12.92 if canal <= 0.04045 else ((canal + 0.055) / 1.055) ** 2.4

    vermelho, verde, azul = (linear(canal) for canal in _componentes(cor))
    return 0.2126 * vermelho + 0.7152 * verde + 0.0722 * azul


def contraste(cor_a: str, cor_b: str) -> float:
    """Relação de contraste entre duas cores hexadecimais."""
    alta = max(luminancia_relativa(cor_a), luminancia_relativa(cor_b))
    baixa = min(luminancia_relativa(cor_a), luminancia_relativa(cor_b))
    return (alta + 0.05) / (baixa + 0.05)


def combinacoes_funcionais(paleta: Paleta) -> list[tuple[str, str, str, float]]:
    """Combinações que precisam de contraste acessível em um tema.

    Retorna tuplas (descrição, cor de frente, cor de fundo, meta).
    """
    combinacoes = [
        ("Texto sobre o fundo", paleta.texto, paleta.fundo, META_TEXTO),
        ("Texto sobre a superfície", paleta.texto, paleta.superficie, META_TEXTO),
        (
            "Texto secundário sobre o fundo",
            paleta.texto_secundario,
            paleta.fundo,
            META_TEXTO,
        ),
        (
            "Texto secundário sobre a superfície",
            paleta.texto_secundario,
            paleta.superficie,
            META_TEXTO,
        ),
        ("Texto do menu lateral", paleta.texto_menu, paleta.superficie_menu, META_TEXTO),
        ("Texto dos botões principais", "#FFFFFF", paleta.destaque_controle, META_TEXTO),
        ("Destaque sobre o fundo", paleta.destaque, paleta.fundo, META_TEXTO),
        (
            "Limite de controles sobre o fundo",
            paleta.borda_controle,
            paleta.fundo,
            META_CONTROLE,
        ),
        (
            "Limite de controles sobre a superfície",
            paleta.borda_controle,
            paleta.superficie,
            META_CONTROLE,
        ),
    ]
    for rotulo, tom in (
        ("Sucesso (acertos)", paleta.sucesso),
        ("Erro (erros)", paleta.erro),
        ("Atenção (acertos parciais)", paleta.atencao),
        ("Informação", paleta.informacao),
    ):
        combinacoes.extend(
            [
                (f"{rotulo} sobre o próprio fundo", tom.texto, tom.fundo, META_TEXTO),
                (f"{rotulo} sobre o fundo do tema", tom.texto, paleta.fundo, META_TEXTO),
                (
                    f"{rotulo} sobre a superfície",
                    tom.texto,
                    paleta.superficie,
                    META_TEXTO,
                ),
            ]
        )
    return combinacoes


def icone_material(nome: str | None) -> str | None:
    """Padroniza um ícone Material no formato `:material/nome:`."""
    if not nome:
        return None
    if nome in ICONES:
        return ICONES[nome]
    if nome.startswith(":material/") and nome.endswith(":"):
        return nome
    return f":material/{nome}:"


def _com_icone(texto: str, nome_icone: str | None) -> str:
    referencia = icone_material(nome_icone)
    return f"{referencia} {texto}" if referencia else texto


def cabecalho(
    titulo: str, subtitulo: str | None = None, icone: str | None = None
) -> None:
    """Cabeçalho institucional de página."""
    st.title(_com_icone(titulo, icone))
    if subtitulo:
        st.caption(subtitulo)


def secao(titulo: str, subtitulo: str | None = None, icone: str | None = None) -> None:
    """Cabeçalho de seção dentro de uma página."""
    st.subheader(_com_icone(titulo, icone))
    if subtitulo:
        st.caption(subtitulo)


def cartao(
    titulo: str | None = None,
    descricao: str | None = None,
    icone: str | None = None,
):
    """Cartão com borda; devolve o container para receber o conteúdo."""
    container = st.container(border=True)
    with container:
        if titulo:
            st.markdown(f"#### {_com_icone(titulo, icone)}")
        if descricao:
            st.caption(descricao)
    return container


def indicador(
    rotulo: str,
    valor: Any,
    variacao: Any = None,
    ajuda: str | None = None,
    icone: str | None = None,
):
    """Indicador acadêmico. O valor e a variação vêm prontos da aplicação."""
    return st.metric(
        label=rotulo,
        value="—" if valor is None else valor,
        delta=variacao,
        help=ajuda,
        icon=icone_material(icone),
        border=True,
    )


def linha_indicadores(itens: Sequence[Mapping[str, Any]]) -> list:
    """Fileira de indicadores, um por coluna."""
    itens = list(itens)
    if not itens:
        return []
    indicadores = []
    for coluna, item in zip(st.columns(len(itens)), itens):
        with coluna:
            indicadores.append(indicador(**item))
    return indicadores


def selo(texto: str | None, tipo: str = "informacao", icone: str | None = None):
    """Selo semântico. `tipo`: sucesso, erro, atencao, informacao ou neutro."""
    if not texto:
        return None
    cor = CORES_SELO.get(tipo)
    if cor is None:
        raise ValueError(f"Tipo de selo desconhecido: {tipo!r}")
    return st.badge(texto, icon=icone_material(icone), color=cor)


def barra_progresso(valor: float | None, rotulo: str | None = None):
    """Barra de progresso com rótulo. O valor chega pronto da aplicação (0 a 1)."""
    fracao = 0.0 if valor is None else min(max(float(valor), 0.0), 1.0)
    return st.progress(fracao, text=rotulo)


def estado_vazio(
    titulo: str, descricao: str | None = None, icone: str = "vazio"
):
    """Estado vazio para listas e seções sem conteúdo."""
    container = st.container(border=True)
    with container:
        st.markdown(f"#### {_com_icone(titulo, icone)}")
        if descricao:
            st.caption(descricao)
    return container


def mensagem_sucesso(texto: str, icone: str | None = None):
    """Mensagem de sucesso (acertos)."""
    return st.success(texto, icon=icone_material(icone))


def mensagem_erro(texto: str, icone: str | None = None):
    """Mensagem de erro."""
    return st.error(texto, icon=icone_material(icone))


def mensagem_atencao(texto: str, icone: str | None = None):
    """Mensagem de atenção (acertos parciais)."""
    return st.warning(texto, icon=icone_material(icone))


def mensagem_informacao(texto: str, icone: str | None = None):
    """Mensagem informativa."""
    return st.info(texto, icon=icone_material(icone))
