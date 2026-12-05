-- Quem atendeu a ligação: o dono, um funcionário ou ninguém
-- e o que você descobriu para achar o dono (nome, quem atende, melhor horário)
alter table public.leads drop constraint if exists leads_ligacao_check;
alter table public.leads
  add constraint leads_ligacao_check check (ligacao in ('atendeu', 'funcionario', 'nao_atendeu')),
  add column dono_nome text,
  add column atendente text,
  add column melhor_horario text;
