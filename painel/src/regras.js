// Regras do painel que não dependem do banco: nomes, links de contato e a mensagem de WhatsApp.

export const ETAPAS = [
  { id: "lead_novo", nome: "Lead novo" },
  { id: "em_contato", nome: "Em contato" },
  { id: "interessado", nome: "Cliente interessado" },
  { id: "fechado", nome: "Fechado" },
];
export const NOMES_ETAPA = Object.fromEntries(ETAPAS.map((e) => [e.id, e.nome]));
export const CLASSES = [
  { id: "potencial", nome: "Potencial" },
  { id: "talvez", nome: "Talvez" },
  { id: "pouco", nome: "Pouco potencial" },
];
export const SERVICOS = [
  { id: "maps", nome: "Google Maps" },
  { id: "site", nome: "Site" },
];
const SERVICOS_VALIDOS = new Set(SERVICOS.map((s) => s.id));
export const TIPOS_CONTATO = ["ligacao", "whatsapp", "visita", "email", "anotacao"];
export const NOMES_REDES = {
  instagram: "Instagram", facebook: "Facebook", tiktok: "TikTok", youtube: "YouTube",
  linkedin: "LinkedIn", linktree: "Linktree", ifood: "iFood", x: "X (Twitter)",
};
export const SITUACOES = {
  sem_site: "Sem site",
  so_rede_social: "Só rede social",
  site_fraco: "Site gratuito/fraco",
  fora_do_ar: "Site fora do ar",
  site_proprio: "Tem site próprio",
};

// ---------- Telefone e WhatsApp (mesmas regras do bot em Python) ----------
export function normalizarWhatsapp(telefone) {
  let numero = String(telefone || "").replace(/\D/g, "").replace(/^0+/, "");
  if (numero.startsWith("55") && (numero.length === 12 || numero.length === 13)) numero = numero.slice(2);
  if (numero.length !== 10 && numero.length !== 11) return "";
  return "55" + numero;
}

export function ehCelular(telefone) {
  const numero = normalizarWhatsapp(telefone);
  return numero.length === 13 && numero[4] === "9";
}

const TEXTOS_SERVICO = {
  maps: "vi o perfil de vocês no Google Maps e tenho algumas ideias para ele aparecer melhor para quem procura na região.",
  site: "vi vocês no Google Maps e reparei que ainda não têm um site próprio. Trabalho justamente com isso aqui na região.",
};

export function mensagemInicial(lead, seuNome) {
  const angulo = (lead.analise_ia?.angulo || "").trim();
  let corpo = angulo || TEXTOS_SERVICO[lead.servico_principal] || "vi vocês no Google Maps e queria conversar rapidinho.";
  if (!angulo) corpo = corpo[0].toUpperCase() + corpo.slice(1);
  return `Olá, ${lead.nome || ""}! Tudo bem? Meu nome é ${seuNome || ""}. ${corpo}\n\nPosso te explicar como funciona?`;
}

export function linkWhatsapp(lead, texto) {
  const contato = lead.whatsapp || normalizarWhatsapp(lead.telefone);
  const numero = lead.whatsapp || (ehCelular(contato) ? contato : "");
  return numero ? `https://wa.me/${numero}?text=${encodeURIComponent(texto)}` : "";
}

export function linkLigar(lead) {
  const numero = lead.whatsapp || normalizarWhatsapp(lead.telefone);
  return numero ? `tel:+${numero}` : "";
}

// Acrescenta ao lead os campos que o painel mostra (links prontos, rótulos)
export function enriquecer(lead, seuNome) {
  const mensagem = mensagemInicial(lead, seuNome);
  return {
    ...lead,
    // Leads analisados antes da mudança podem ter "desenvolvimento": some até a próxima análise
    oportunidades: (lead.oportunidades || []).filter((o) => SERVICOS_VALIDOS.has(o.servico)),
    situacao_rotulo: SITUACOES[lead.situacao_site] || "",
    mensagem,
    link_whatsapp: linkWhatsapp(lead, mensagem),
    link_ligar: linkLigar(lead),
  };
}

// ---------- Gancho da ligação e diagnóstico (a partir dos problemas do Maps) ----------
// O fato mais forte do perfil, em ordem de impacto. Sempre algo verdadeiro que o bot viu.
function fatoMaisForte(lead) {
  const sinais = lead.sinais || {};
  if (sinais.nao_reivindicado) {
    return "o perfil de vocês no Google está sem dono cadastrado, então qualquer pessoa pode sugerir mudança de telefone ou endereço";
  }
  const negativas = (lead.avaliacoes_lidas || []).filter((a) => (a.estrelas || 5) <= 2 && a.respondida === false);
  if (negativas.length) {
    const recente = negativas.reduce((a, b) => ((b.dias ?? 1e6) < (a.dias ?? 1e6) ? b : a));
    const estrelas = recente.estrelas === 1 ? "1 estrela" : `${recente.estrelas || 1} estrelas`;
    const quando = recente.quando ? `, ${recente.quando},` : "";
    return `tem uma avaliação de ${estrelas} de um cliente${quando} que ficou sem resposta no Google, e quem pesquisa vê ela`;
  }
  const fotos = sinais.total_fotos ?? (lead.fotos ? lead.fotos.length : null);
  if (fotos != null && fotos < 5) {
    const quantas = fotos === 0 ? "sem nenhuma foto" : `com só ${fotos} ${fotos === 1 ? "foto" : "fotos"}`;
    return `o perfil de vocês no Google aparece ${quantas}, enquanto outros da região aparecem com fachada e tudo`;
  }
  if (lead.avaliacoes != null && lead.avaliacoes < 10) {
    return lead.avaliacoes === 0
      ? "o perfil de vocês no Google não tem nenhuma avaliação ainda, e quem pesquisa acaba escolhendo quem tem"
      : `o perfil de vocês no Google tem só ${lead.avaliacoes} avaliações, e quem pesquisa acaba escolhendo quem tem mais`;
  }
  if (!(lead.horario || []).length) return "o perfil de vocês no Google está sem horário de funcionamento, e o cliente não sabe se vocês estão abertos";
  if (!lead.descricao) return "o perfil de vocês no Google está sem descrição dos serviços";
  if (["sem_site", "so_rede_social", "fora_do_ar"].includes(lead.situacao_site)) {
    return "quem pesquisa vocês no Google não encontra um site, só o perfil";
  }
  return "o perfil de vocês no Google está com pouca informação para quem pesquisa";
}

const lugar = (lead) => (lead.regiao || "").split(",")[0].trim();

// Duas frases prontas: para quem atende (achar o dono) e para o dono
export function ganchoDaLigacao(lead, seuNome) {
  const fato = fatoMaisForte(lead);
  const eu = `Aqui é o ${seuNome || "…"}${lugar(lead) ? `, aqui de ${lugar(lead)}` : ""}`;
  const dono = (lead.dono_nome || "").trim();
  const atendente = dono
    ? `Oi, bom dia! ${eu}. O ${dono} está? É rapidinho, sobre o perfil de vocês no Google.`
    : `Oi, bom dia! ${eu}. Quem é o responsável aí, é o dono mesmo? Como é o nome dele?`;
  return {
    fato,
    atendente,
    se_perguntar: `É que ${fato}. Preciso falar com o responsável rapidinho, é coisa de 2 minutos.`,
    dono: `Oi${dono ? `, ${dono}` : ""}, tudo bem? ${eu}. Tô ligando rapidinho porque ${fato}. Vocês sabiam?`,
  };
}

// Mensagem de WhatsApp com o diagnóstico do perfil (mande junto 1 ou 2 prints do perfil)
export function mensagemDiagnostico(lead, seuNome) {
  const problemas = (lead.problemas_maps || []).slice(0, 5);
  const lista = problemas.length ? problemas.map((p) => `• ${p}`).join("\n") : "• Perfil com pouca informação";
  const quem = (lead.dono_nome || "").trim();
  const categoria = (lead.categoria || "").toLowerCase();
  const onde = [categoria, lugar(lead) && `em ${lugar(lead)}`].filter(Boolean).join(" ");
  return `Olá${quem ? `, ${quem}` : ""}! Aqui é o ${seuNome || ""}. Como falei, segue o que encontrei no perfil de ${lead.nome} no Google:\n\n${lista}\n\n`
    + `Isso faz quem pesquisa ${onde || "na região"} escolher outro lugar. Eu resolvo isso: perfil completo, fotos do local e avaliações respondidas, `
    + "para vocês ganharem mais visibilidade e passarem mais confiança para o cliente.\n\nPosso te mostrar em 10 minutos?"
    + (lead.maps_url ? `\n\nSeu perfil: ${lead.maps_url}` : "");
}
