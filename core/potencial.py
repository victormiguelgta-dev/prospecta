"""
Nota de potencial (0 a 100) e classe de cada lead: quanto PIOR o perfil no Google Maps, MAIOR a nota.

  50 a 100  Potencial        (Maps muito ruim: o cliente mais fácil de vender)
  25 a 49   Talvez
  0 a 24    Pouco potencial

A nota é a soma dos problemas do perfil no Maps (veja oportunidades.py): poucas avaliações,
poucas fotos, sem horário, sem descrição, sem site, avaliações negativas sem resposta...
Ou seja, nota = 100 - saúde do Maps.

Quem tem celular ou WhatsApp na ficha ganha mais 10 pontos: dá para falar direto com o dono.

Não entram na carteira (são descartados): fechados, sem telefone, franquias e redes, negócios
grandes (muitas avaliações), quem já tem site (próprio ou gratuito) e negócio parado (nenhuma
avaliação nos últimos meses).

Os limites ficam em dados/potencial.json. Ajuste depois de ver quem fecha de verdade.
Ninguém é eliminado por ter poucas avaliações: negócio novo é justamente oportunidade de Maps.
"""
import copy
import json

from . import config
from .limpeza import eh_celular, normalizar_whatsapp
from .oportunidades import detectar, juntar_com_ia, problemas_do_maps, servico_principal

PESOS_PADRAO = {
    "faixas": {"potencial": 50, "talvez": 25},
    # Sem nenhuma avaliação nos últimos N dias: negócio parado, não entra na carteira
    "dias_sem_avaliacao": 180,
    # Pontos a mais para quem tem celular/WhatsApp (dá para falar direto com o dono)
    "pontos_celular": 10,
    # A partir de quantas avaliações o negócio é considerado grande demais (não é o público)
    "grande_avaliacoes": 300,
    # Nomes que indicam rede ou franquia (o dono não é o contato do Maps)
    "franquias": [
        "smart fit", "smartfit", "bodytech", "bluefit", "selfit", "pratique fitness", "panobianco",
        "domino's", "dominos", "pizza hut", "subway", "mcdonald", "burger king", "bob's", "habib's",
        "odontocompany", "oral sin", "sorridents", "odonto excellence",
        "barbearia corleone", "dom barbudo", "o boticário", "cacau show", "kopenhagen",
    ],
    # Em quantas regiões diferentes o mesmo nome precisa aparecer para ser tratado como rede
    "regioes_para_rede": 3,
}


def carregar_pesos() -> dict:
    """Lê dados/potencial.json; o que faltar lá vem do padrão acima."""
    pesos = copy.deepcopy(PESOS_PADRAO)
    if config.ARQUIVO_PESOS.exists():
        try:
            salvos = json.loads(config.ARQUIVO_PESOS.read_text(encoding="utf-8"))
        except ValueError:
            salvos = {}
        for chave, valor in salvos.items():
            if isinstance(valor, dict) and isinstance(pesos.get(chave), dict):
                pesos[chave].update(valor)
            else:
                pesos[chave] = valor
    return pesos


def motivo_descarte(lead: dict, pesos: dict, regioes_com_mesmo_nome: int = 1) -> str:
    """Devolve o motivo se o lead não deve nem entrar no quadro; senão, ''."""
    fechado = (lead.get("sinais") or {}).get("fechado")
    if fechado:
        return f"Fechado {fechado} no Google"
    numero = lead.get("whatsapp") or normalizar_whatsapp(lead.get("telefone"))
    if not numero:
        return "Sem telefone na ficha"
    nome = (lead.get("nome") or "").lower()
    if any(marca in nome for marca in pesos.get("franquias", [])):
        return "Rede ou franquia: o contato do Maps não é o dono"
    if regioes_com_mesmo_nome >= pesos.get("regioes_para_rede", 3):
        return f"Rede ou franquia: o mesmo nome aparece em {regioes_com_mesmo_nome} regiões"
    avaliacoes = lead.get("avaliacoes") or 0
    if avaliacoes >= pesos.get("grande_avaliacoes", 300):
        return f"Negócio grande: {avaliacoes} avaliações no Google"
    if lead.get("situacao_site") in ("site_proprio", "site_fraco"):
        return "Já tem site"
    dias = [a["dias"] for a in lead.get("avaliacoes_lidas") or [] if a.get("dias") is not None]
    limite = pesos.get("dias_sem_avaliacao", 180)
    if dias and min(dias) > limite:
        return f"Negócio parado? Nenhuma avaliação nos últimos {limite // 30} meses"
    return ""


def calcular(lead: dict, pesos: dict = None, sugestoes_ia: list = None) -> dict:
    """
    Calcula tudo o que é regra: saúde do Maps, oportunidades, nota e classe.
    Devolve só os campos de análise (para salvar no lead).
    """
    pesos = pesos or carregar_pesos()
    problemas = problemas_do_maps(lead)
    detalhe = [{"sinal": texto, "pontos": pontos} for pontos, texto in problemas]
    numero = lead.get("whatsapp") or normalizar_whatsapp(lead.get("telefone"))
    if lead.get("whatsapp") or eh_celular(numero):
        detalhe.append({"sinal": "Tem celular/WhatsApp: dá para falar direto com o dono",
                        "pontos": pesos.get("pontos_celular", 10)})
    saude = max(0, 100 - sum(p for p, _ in problemas))
    nota_final = min(100, sum(d["pontos"] for d in detalhe))
    faixas = pesos["faixas"]
    classe = "potencial" if nota_final >= faixas["potencial"] else "talvez" if nota_final >= faixas["talvez"] else "pouco"
    oportunidades = juntar_com_ia(detectar(lead), sugestoes_ia)
    return {
        "nota_potencial": nota_final,
        "classe": classe,
        "nota_detalhe": detalhe,
        "saude_maps": saude,
        "problemas_maps": [texto for _, texto in problemas],
        "oportunidades": oportunidades,
        "servico_principal": servico_principal(oportunidades),
    }
