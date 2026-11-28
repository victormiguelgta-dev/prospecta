-- Resultado da última ligação de cada lead (botões Atendeu / Não atendeu do painel)
-- ligacao vazio = ainda não liguei
alter table public.leads
  add column ligacao text check (ligacao in ('atendeu', 'nao_atendeu')),
  add column ligacao_em timestamptz,
  add column tentativas integer not null default 0;

create index leads_ligacao on public.leads (ligacao);
