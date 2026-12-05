"""
Testes da classificação: saúde do Maps, oportunidades (Maps e site), nota de potencial e descarte.
Nenhum teste abre o Maps nem chama a IA.
"""
from conftest import lead_exemplo

from core.oportunidades import detectar, juntar_com_ia, saude_maps, servico_principal
from core.potencial import PESOS_PADRAO, calcular, motivo_descarte


def test_saude_do_maps_conta_os_problemas():
    nota, problemas = saude_maps(lead_exemplo())
    assert "1 avaliação negativa sem resposta (a mais recente há 2 semanas)" in problemas
    assert "Só 2 fotos na ficha" in problemas
    assert "Sem descrição do negócio" in problemas
    assert any("Nenhuma das últimas 6 avaliações" in p for p in problemas)
    assert nota == 100 - 20 - 15 - 10 - 10


def test_sinal_desconhecido_nao_tira_ponto():
    # O bot não conseguiu ler fotos nem avaliações: nada disso pode virar problema
    lead = lead_exemplo(sinais={}, fotos=None, avaliacoes_lidas=None, descricao="Cortes clássicos")
    nota, problemas = saude_maps(lead)
    assert nota == 100 and problemas == []


def test_negocio_novo_vira_oportunidade_de_maps():
    lead = lead_exemplo(avaliacoes=0, nota=None, avaliacoes_lidas=[])
    _, problemas = saude_maps(lead)
    assert "Nenhuma avaliação no Google" in problemas
    assert motivo_descarte(lead, PESOS_PADRAO) == ""   # poucas avaliações nunca eliminam


def test_maps_primeiro_depois_site():
    oportunidades = detectar(lead_exemplo())
    assert [o["servico"] for o in oportunidades] == ["maps", "site"]
    site = oportunidades[1]
    assert site["forca"] == "alta"
    assert "O link de site do Maps leva para Instagram" in site["evidencias"]
    assert "4.800 seguidores e 250 posts no Instagram" in site["evidencias"]
    assert servico_principal(oportunidades) == "maps"


def test_maps_e_site_bons_nao_tem_oportunidade():
    # Automação não é mais classificada: quem já tem Maps e site bons fica sem oportunidade
    lead = lead_exemplo(situacao_site="site_proprio", site="https://barbeariaze.com.br", descricao="Cortes",
                        fotos=["f"] * 10, avaliacoes_lidas=[], sinais={"tem_agendar": False, "total_fotos": None,
                                                                         "site": {"https": True, "celular": True}})
    assert detectar(lead) == []


def test_site_com_problemas():
    lead = lead_exemplo(situacao_site="site_proprio", site="http://pizzaria.com.br", descricao="Pizzas",
                        avaliacoes_lidas=[], fotos=["f"] * 10,
                        sinais={"tem_pedido": False, "site": {"https": False, "celular": False}})
    oportunidades = {o["servico"]: o for o in detectar(lead)}
    assert set(oportunidades) == {"site"}
    assert oportunidades["site"]["forca"] == "media"
    assert "Site sem versão para celular" in oportunidades["site"]["evidencias"]
    assert servico_principal(list(oportunidades.values())) == "site"


def test_ia_soma_evidencias_e_servicos():
    regras = [{"servico": "site", "forca": "alta", "motivo": "Não tem site", "evidencias": ["Não tem site"]}]
    juntas = juntar_com_ia(regras, [{"servico": "site", "motivo": "6 avaliações perguntam preço"},
                                    {"servico": "maps", "motivo": "fotos antigas de 2019"},
                                    {"servico": "desenvolvimento", "motivo": "pedem agendamento pelo WhatsApp"},
                                    {"servico": "inventado", "motivo": "x"}])
    assert [o["servico"] for o in juntas] == ["maps", "site"]   # automação e inventado ficam de fora
    assert "IA: 6 avaliações perguntam preço" in juntas[1]["evidencias"]
    assert juntas[0]["forca"] == "media"


def test_perfil_sem_dono_e_o_problema_mais_grave():
    nota, problemas = saude_maps(lead_exemplo(sinais={"nao_reivindicado": True}, avaliacoes_lidas=[], fotos=None,
                                              descricao="d"))
    assert problemas == ["Perfil sem dono cadastrado no Google (qualquer um pode sugerir mudanças)"]
    assert nota == 75


def test_nota_e_classe():
    # Quanto pior o Maps, maior a nota (soma dos problemas) + 10 se dá para falar direto com o dono
    resultado = calcular(lead_exemplo(), PESOS_PADRAO)
    assert resultado["nota_potencial"] == sum(d["pontos"] for d in resultado["nota_detalhe"]) == 55 + 10
    assert resultado["saude_maps"] == 45
    assert resultado["classe"] == "potencial"
    assert resultado["nota_detalhe"][0]["pontos"] == 20
    assert resultado["nota_detalhe"][-1]["sinal"].startswith("Tem celular/WhatsApp")
    bom = calcular(lead_exemplo(descricao="d", fotos=["f"] * 10, avaliacoes_lidas=[], sinais={}, whatsapp="",
                                telefone="(61) 3333-4444"), PESOS_PADRAO)
    assert bom["nota_potencial"] == 0 and bom["classe"] == "pouco"


def test_faixas_das_classes():
    pesos = {**PESOS_PADRAO, "faixas": {"potencial": 50, "talvez": 25}}
    fixo = {"whatsapp": "", "telefone": "(61) 3333-4444"}
    # Só sem horário e sem descrição: 20 pontos, pouco potencial
    pouco = calcular(lead_exemplo(avaliacoes=50, avaliacoes_lidas=[], fotos=["f"] * 10, sinais={},
                                  descricao="", horario=[], **fixo), pesos)
    assert pouco["nota_potencial"] == 20 and pouco["classe"] == "pouco"
    # Poucas avaliações + poucas fotos: 30 pontos, talvez
    talvez = calcular(lead_exemplo(avaliacoes=5, avaliacoes_lidas=[], fotos=["f"], sinais={}, descricao="d",
                                   **fixo), pesos)
    assert talvez["nota_potencial"] == 30 and talvez["classe"] == "talvez"


def test_descarte():
    assert motivo_descarte(lead_exemplo(sinais={"fechado": "permanentemente"}), PESOS_PADRAO).startswith("Fechado")
    assert motivo_descarte(lead_exemplo(telefone="", whatsapp=""), PESOS_PADRAO) == "Sem telefone na ficha"
    assert "franquia" in motivo_descarte(lead_exemplo(nome="Smart Fit Taguatinga"), PESOS_PADRAO)
    assert "3 regiões" in motivo_descarte(lead_exemplo(), PESOS_PADRAO, regioes_com_mesmo_nome=3)
    assert motivo_descarte(lead_exemplo(), PESOS_PADRAO) == ""
    # Negócio grande não é o público
    assert motivo_descarte(lead_exemplo(avaliacoes=450), PESOS_PADRAO) == "Negócio grande: 450 avaliações no Google"
    # Quem já tem site (próprio ou gratuito) não entra, mesmo com o Maps ruim
    assert motivo_descarte(lead_exemplo(situacao_site="site_proprio"), PESOS_PADRAO) == "Já tem site"
    assert motivo_descarte(lead_exemplo(situacao_site="site_fraco"), PESOS_PADRAO) == "Já tem site"
    assert motivo_descarte(lead_exemplo(situacao_site="fora_do_ar"), PESOS_PADRAO) == ""
    # Negócio parado: a avaliação mais recente tem mais de 6 meses
    parado = lead_exemplo(avaliacoes_lidas=[{"estrelas": 5, "texto": "ok", "dias": 400, "quando": "há 1 ano"}])
    assert motivo_descarte(parado, PESOS_PADRAO).startswith("Negócio parado")
    # Sem avaliações lidas (o bot não leu) ou negócio novo: não descarta
    assert motivo_descarte(lead_exemplo(avaliacoes_lidas=[], avaliacoes=0), PESOS_PADRAO) == ""
