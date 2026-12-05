-- Scripts de ligação e de WhatsApp, separados por categoria (aba Scripts do painel).
-- [dono], [região], [fato], [ramo] e [nome] são espaços para trocar na hora.
create table public.scripts (
  id bigint generated always as identity primary key,
  categoria text not null,
  titulo text not null,
  texto text not null default '',
  ordem integer not null default 0,
  criado_em timestamptz not null default now()
);
create index scripts_categoria on public.scripts (categoria, ordem);
alter table public.scripts enable row level security;
create policy "acesso_painel_scripts" on public.scripts for all to anon, authenticated using (true) with check (true);
grant select, insert, update, delete on public.scripts to anon, authenticated;

insert into public.scripts (categoria, titulo, texto, ordem) values
('1. Funcionário atendeu', 'Abertura: achar o dono',
'Oi, bom dia! Aqui é o Victor, aqui de [região]. Quem é o responsável aí, é o dono mesmo? Como é o nome dele?

(anote o nome dele e o de quem atendeu)

E que horas ele costuma estar aí?', 1),
('1. Funcionário atendeu', 'Dono não está',
'Sem problema. Me passa o WhatsApp dele, ou o do negócio, que eu mando o print do Google, aí ele vê quando chegar.

E qual o melhor horário para eu ligar de novo? Obrigado, [nome de quem atendeu]!', 2),
('1. Funcionário atendeu', 'Segunda ligação (já sei o nome)',
'Oi, [nome de quem atendeu]! É o Victor de novo. O [dono] já chegou? É rapidinho, sobre o perfil de vocês no Google.', 3),

('2. "Do que se trata?"', 'Perfil sem dono cadastrado',
'É que o perfil de vocês no Google está sem dono cadastrado, então qualquer pessoa pode sugerir mudança de telefone ou endereço. Preciso falar com o responsável rapidinho, é coisa de 2 minutos.', 1),
('2. "Do que se trata?"', 'Avaliação ruim sem resposta',
'É que tem uma avaliação de 1 estrela de um cliente no Google que ficou sem resposta, e quem pesquisa vê ela primeiro. Preciso falar com o responsável rapidinho, é coisa de 2 minutos.', 2),
('2. "Do que se trata?"', 'Sem fotos / poucas avaliações',
'É sobre o perfil de vocês no Google: ele aparece sem fotos e com poucas avaliações, enquanto outros da região aparecem com fachada e tudo. Preciso falar com o responsável rapidinho, é coisa de 2 minutos.', 3),

('3. Dono atendeu', 'Abertura (o fato primeiro)',
'Oi, [dono], tudo bem? Aqui é o Victor, aqui de [região]. Tô ligando rapidinho porque [fato]. Vocês sabiam?

(silêncio, deixe ele responder)', 1),
('3. Dono atendeu', 'Mostrar o problema',
'Pois é. Quem pesquisa [ramo] em [região] vê isso antes de ligar, e acaba escolhendo outro lugar que passa mais confiança.

Faz um teste: pesquisa aí "[ramo] [região]" no Google. Quem aparece primeiro?', 2),
('3. Dono atendeu', 'Apresentar a solução',
'Eu ajudo negócios aqui da região a ficarem mais visíveis e passarem mais confiança no Google: perfil completo, fotos do local e avaliações respondidas.

Posso passar aí para te mostrar em 10 minutos? Ou, se preferir, te mando uns prints no WhatsApp agora.', 3),
('3. Dono atendeu', 'Marcar o horário',
'Fechado. Te mando agora no WhatsApp. E eu passo aí amanhã às 10h ou às 15h, qual fica melhor?', 4),

('4. Objeções', 'Não tenho interesse',
'Tranquilo. Só queria te avisar do [fato]. Vou te mandar o print, aí você decide com calma.', 1),
('4. Objeções', 'Quanto custa?',
'Depende do que precisa. Primeiro te mostro o que eu vi, sem compromisso. Se não fizer sentido, não paga nada. Qual o seu WhatsApp?', 2),
('4. Objeções', 'Já tenho quem cuida',
'Ótimo! Então vale mostrar para essa pessoa: o [fato] ainda está lá. Te mando o print?', 3),
('4. Objeções', 'Manda por e-mail',
'Mando! Mas no WhatsApp vai com os prints do seu perfil e você vê na hora. Qual o número?', 4),
('4. Objeções', 'Meus clientes vêm por indicação',
'E quem é indicado pesquisa o nome de vocês no Google antes de ligar. Hoje ele encontra [fato]. Posso te mostrar?', 5),
('4. Objeções', 'Não tenho tempo',
'Por isso eu te mando no WhatsApp: você vê quando der. Qual o número?', 6),

('5. WhatsApp', 'Diagnóstico (depois da ligação)',
'Olá, [dono]! Aqui é o Victor. Como falei, segue o que encontrei no perfil de [nome] no Google:

• [problema 1]
• [problema 2]
• [problema 3]

Isso faz quem pesquisa [ramo] em [região] escolher outro lugar. Eu resolvo isso: perfil completo, fotos do local e avaliações respondidas, para vocês ganharem mais visibilidade e passarem mais confiança para o cliente.

Posso te mostrar em 10 minutos?

(mande junto 1 ou 2 prints do perfil)', 1),
('5. WhatsApp', 'Print antes de ligar',
'Olá! Aqui é o Victor, de [região]. Vi o perfil de [nome] no Google e reparei nisso aqui (print). Amanhã te ligo rapidinho para explicar, tudo bem?', 2),
('5. WhatsApp', 'Retorno (não respondeu)',
'Oi, [dono]! Conseguiu ver os prints do Google que te mandei? Posso passar aí essa semana, 10 minutos só. Quinta ou sexta fica melhor?', 3),

('6. Visita', 'Roteiro da visita',
'1. Mostre no celular dele o perfil atual e o do concorrente que aparece primeiro.
2. Mostre os problemas (use o diagnóstico da ficha).
3. Explique o que você faz: perfil completo, fotos do local tiradas por você, descrição, horário, respostas às avaliações.
4. Mostre a plaquinha com QR code para os clientes avaliarem.
5. Combine o valor e já peça o acesso de gerente do perfil (ou ajude a reivindicar o perfil, se estiver sem dono).', 1),
('6. Visita', 'Regras de ouro',
'• Nunca prometa "primeiro lugar no Google".
• Fale menos de 30 segundos seguidos: pergunte e deixe ele falar.
• Depois de uma pergunta, silêncio.
• Nunca saia sem o próximo passo marcado.', 2);
