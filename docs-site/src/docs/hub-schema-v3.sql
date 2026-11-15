-- =====================================================================
-- UpexFlow Hub — banco `upexflow` (Postgres) · FASE 1 · v3 · RASCUNHO
-- Nada aqui foi executado na VPS. Testado só em Postgres temporário.
--
-- Um banco, dois schemas:
--   catalog → o que a UpexFlow oferece e como perguntamos (listas de referência)
--   hub     → a raiz: o caminho de cada pessoa (entrada → pessoa → oportunidade → respostas → eventos → saídas)
--   galhos  → schemas futuros por serviço (systems, automations, consultoria...), ligados a hub.opportunities
--
-- Regras de todo o banco:
--   · nada é apagado de verdade: deleted_at (exclusão lógica)
--   · o status atual NÃO é um campo: é o último evento (hub.entry_status)
--   · "quem fez" = texto do ator (ex.: site:main, n8n:funil, pessoa:leonardo)
--   · fases futuras (atendimento, funil/kanban, automações, agenda) entram como
--     schemas novos, ligados a hub.contacts / hub.entries, sem mexer aqui.
-- =====================================================================
create schema if not exists catalog;
create schema if not exists hub;

create or replace function public.set_updated_at() returns trigger
language plpgsql as $$ begin new.updated_at := now(); return new; end $$;

-- ============================ CATALOG ================================

-- Canais por onde alguém chega. Canal novo = linha nova.
create table catalog.channels (
  id   uuid primary key default gen_random_uuid(),
  key  text not null unique check (key ~ '^[a-z0-9]+(-[a-z0-9]+)*$'),
  name text not null,
  type text not null check (type in ('site','message','social','ads','platform','email','other')),
  active boolean not null default true
);

-- Para onde um lead pode ser enviado e quem recebe.
create table catalog.destinations (
  id   uuid primary key default gen_random_uuid(),
  key  text not null unique check (key ~ '^[a-z0-9]+(-[a-z0-9]+)*$'),
  name text not null,
  kind text not null check (kind in ('spreadsheet','email','whatsapp','crm','webhook','database','other')),
  recipient text,                          -- quem recebe (nome/papel), sem dados sensíveis
  active boolean not null default true
);

-- Árvore de ofertas: o nível é a posição na árvore (sem coluna "kind").
create table catalog.offerings (
  id         uuid primary key default gen_random_uuid(),
  parent_id  uuid references catalog.offerings(id) on delete restrict,
  slug       text not null check (slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'),
  path       text not null unique,          -- ex.: systems/gestao/clinicas
  name       jsonb not null,                -- {"pt-br":"..","en":"..","es":".."}
  schema_name text,                         -- schema onde moram as tabelas específicas do galho (filhos herdam do pai)
  site       text,
  sort       int  not null default 0,
  active     boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create unique index offerings_parent_slug_uq
  on catalog.offerings (coalesce(parent_id,'00000000-0000-0000-0000-000000000000'::uuid), slug);
create index offerings_parent_idx on catalog.offerings (parent_id);
create trigger offerings_updated before update on catalog.offerings
  for each row execute function public.set_updated_at();

-- Quizzes com versão. offering_id é opcional (o quiz da Main não pertence a uma oferta só).
create table catalog.questionnaires (
  id           uuid primary key default gen_random_uuid(),
  key          text not null check (key ~ '^[a-z0-9]+(-[a-z0-9]+)*$'),
  version      int  not null check (version > 0),
  offering_id  uuid references catalog.offerings(id) on delete set null,
  title        jsonb not null,
  status       text not null default 'draft' check (status in ('draft','published','retired')),
  published_at timestamptz,
  created_at   timestamptz not null default now(),
  unique (key, version)
);

create table catalog.questions (
  id               uuid primary key default gen_random_uuid(),
  questionnaire_id uuid not null references catalog.questionnaires(id) on delete cascade,
  key              text not null check (key ~ '^[a-z0-9_]+$'),
  position         int  not null,
  type             text not null check (type in ('single','multi','text','number','scale')),
  label            jsonb not null,
  required         boolean not null default true,
  unique (questionnaire_id, key),
  unique (questionnaire_id, position)
);

-- Alternativas de cada pergunta; podem apontar para uma oferta (é assim que o quiz recomenda).
create table catalog.question_options (
  id          uuid primary key default gen_random_uuid(),
  question_id uuid not null references catalog.questions(id) on delete cascade,
  key         text not null check (key ~ '^[a-z0-9_]+$'),
  position    int  not null,
  label       jsonb not null,
  offering_id uuid references catalog.offerings(id) on delete set null,
  unique (question_id, key),
  unique (question_id, position)
);

-- =============================== CRM =================================

create table hub.contacts (
  id         uuid primary key default gen_random_uuid(),
  name       text,
  company    text,
  locale     text check (locale in ('pt-br','en','es')),
  merged_into uuid references hub.contacts(id),   -- junção: nada se apaga, só se liga
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz
);
create trigger contacts_updated before update on hub.contacts
  for each row execute function public.set_updated_at();

-- Uma pessoa, várias identidades (e-mail, telefone, Instagram...). Reconhece quem volta por outro canal.
create table hub.contact_identities (
  id         uuid primary key default gen_random_uuid(),
  contact_id uuid not null references hub.contacts(id) on delete restrict,
  kind       text not null check (kind in ('email','phone','whatsapp','instagram','facebook','linkedin','other')),
  value      text not null,                 -- e-mail em minúsculas; telefone só dígitos
  created_at timestamptz not null default now(),
  deleted_at timestamptz
);
create unique index identities_live_uq on hub.contact_identities (kind, value) where deleted_at is null;
create index identities_contact_idx on hub.contact_identities (contact_id);

-- OPORTUNIDADE: pessoa × serviço (a mesma pessoa pode ter vários).
create table hub.opportunities (
  id          uuid primary key default gen_random_uuid(),
  contact_id  uuid not null references hub.contacts(id) on delete restrict,
  offering_id uuid not null references catalog.offerings(id),
  status      text not null default 'open' check (status in ('open','won','lost')),
  opened_at   timestamptz not null default now(),
  closed_at   timestamptz,
  deleted_at  timestamptz
);
create index opportunities_contact_idx on hub.opportunities (contact_id);
create index opportunities_offering_idx on hub.opportunities (offering_id);

-- ENTRADA: uma linha por chegada. "raw" guarda o que veio, sem alterar.
create table hub.entries (
  id            uuid primary key,           -- gerado pelo site (idempotência: reenviar não duplica)
  contact_id    uuid not null references hub.contacts(id) on delete restrict,
  channel_id    uuid not null references catalog.channels(id),
  offering_id   uuid references catalog.offerings(id) on delete set null,       -- interesse
  opportunity_id uuid references hub.opportunities(id) on delete set null,
  questionnaire_id uuid references catalog.questionnaires(id) on delete set null,
  origin_site   text not null,              -- main, services, automations, systems...
  origin_form   text,
  origin_path   text,
  campaign      text,
  utm           jsonb not null default '{}'::jsonb,
  locale        text check (locale in ('pt-br','en','es')),
  human_requested boolean not null default false,
  raw           jsonb not null default '{}'::jsonb,
  received_at   timestamptz not null default now(),
  deleted_at    timestamptz
);
create index entries_contact_idx on hub.entries (contact_id, received_at);
create index entries_channel_idx on hub.entries (channel_id, received_at);
create index entries_offering_idx on hub.entries (offering_id);

-- INFORMAÇÃO: respostas do formulário e do quiz.
create table hub.answers (
  id          uuid primary key default gen_random_uuid(),
  entry_id    uuid not null references hub.entries(id) on delete restrict,
  question_id uuid references catalog.questions(id) on delete set null,
  option_id   uuid references catalog.question_options(id) on delete set null,
  question_key text not null,               -- cópia: sobrevive a mudanças no quiz
  value       jsonb not null,
  answered_at timestamptz not null default now(),
  unique (entry_id, question_key)
);

-- Consentimento (LGPD): versão e texto aceito.
create table hub.consents (
  id           uuid primary key default gen_random_uuid(),
  contact_id   uuid not null references hub.contacts(id) on delete restrict,
  entry_id     uuid references hub.entries(id) on delete set null,
  purpose      text not null default 'contact',
  text_version text not null,
  consent_text text not null,
  granted      boolean not null,
  granted_at   timestamptz not null default now(),
  ip_hash      text                          -- hash, nunca o IP puro
);

-- PROCESSAMENTO: linha do tempo. Status atual = último evento de status.
create table hub.events (
  id       bigint generated always as identity primary key,
  entry_id uuid not null references hub.entries(id) on delete restrict,
  type     text not null check (type in
    ('received','validated','quiz_started','quiz_completed','routed','notified',
     'contacted','qualified','won','lost','spam','note','status_changed',
     'data_confirmed','identity_linked','contact_merged','needs_review','quiz_abandoned')),
  actor    text not null,                    -- site:main · n8n:funil · pessoa:leonardo
  detail   jsonb not null default '{}'::jsonb,
  at       timestamptz not null default now()
);
create index events_entry_idx on hub.events (entry_id, at);

-- SAÍDA: para onde foi cada coisa, quem recebeu, deu certo?
create table hub.deliveries (
  id             uuid primary key default gen_random_uuid(),
  entry_id       uuid not null references hub.entries(id) on delete restrict,
  destination_id uuid not null references catalog.destinations(id),
  status         text not null default 'pending' check (status in ('pending','sent','failed','received')),
  attempts       int  not null default 0,
  sent_at        timestamptz,
  response       jsonb,
  created_at     timestamptz not null default now()
);
create index deliveries_entry_idx on hub.deliveries (entry_id);
create index deliveries_pending_idx on hub.deliveries (status) where status in ('pending','failed');

-- ======================= CONSULTAS PRONTAS ===========================

-- Estado atual de cada entrada (o último evento é o status).
create view hub.entry_status as
select distinct on (e.entry_id) e.entry_id, e.type as status, e.actor, e.at
from hub.events e order by e.entry_id, e.at desc, e.id desc;

-- História de cada entrada: pessoa, canal, interesse e cada passo.
create view hub.journey as
select en.id as entry_id, c.id as contact_id, c.name, ch.key as channel, en.origin_site, en.origin_form,
       o.path as interest, en.received_at, ev.type as step, ev.actor, ev.at as step_at
from hub.entries en
join hub.contacts c on c.id = en.contact_id
join catalog.channels ch on ch.id = en.channel_id
left join catalog.offerings o on o.id = en.offering_id
left join hub.events ev on ev.entry_id = en.id
where en.deleted_at is null and c.deleted_at is null;

-- Saídas: para onde foi cada entrada, quem recebe, se deu certo.
create view hub.delivery_log as
select dl.entry_id, d.key as destination, d.recipient, dl.status, dl.attempts, dl.sent_at
from hub.deliveries dl join catalog.destinations d on d.id = dl.destination_id;

-- ============================ SEMENTES ===============================
insert into catalog.channels (key, name, type) values
 ('site','Site','site'),('email','E-mail','email'),('whatsapp','WhatsApp','message'),
 ('instagram','Instagram','social'),('facebook','Facebook','social'),('ads','Tráfego pago','ads'),
 ('hotmart','Hotmart','platform'),('linkedin','LinkedIn','social');

insert into catalog.destinations (key, name, kind, recipient) values
 ('planilha-leads','Planilha de leads','spreadsheet','Leonardo'),
 ('email-aviso','Aviso por e-mail','email','Leonardo');

do $$
declare r record; pid uuid; n int;
begin
  for r in select * from (values
   ('hub','Hub','Hub','Hub','hub',0),
   ('hub/services','Services','Services','Services','services',10),
   ('hub/services/consultoria','Consultoria','Consulting','Consultoría','services',10),
   ('hub/services/systems','Systems','Systems','Sistemas','systems',20),
   ('hub/services/automations','Automations','Automations','Automatizaciones','automations',30),
   ('hub/services/integracoes','Integrações','Integrations','Integraciones','services',40),
   ('hub/upexnote','UpexNote','UpexNote','UpexNote','main',50),
   ('hub/services/systems/gestao','Sistemas de gestão','Management systems','Sistemas de gestión','systems',10),
   ('hub/services/systems/atendimento-crm','Atendimento e CRM','Support and CRM','Atención y CRM','systems',20),
   ('hub/services/systems/gestao/clinicas','Clínicas','Clinics','Clínicas','systems',10),
   ('hub/services/systems/gestao/odonto','Odontologia','Dental','Odontología','systems',20),
   ('hub/services/systems/gestao/estetica','Estética','Aesthetics','Estética','systems',30),
   ('hub/services/systems/gestao/salao','Salão','Salon','Salón','systems',40),
   ('hub/services/systems/gestao/barbearia','Barbearia','Barbershop','Barbería','systems',50),
   ('hub/services/systems/gestao/imobiliaria','Imobiliária','Real estate','Inmobiliaria','systems',60),
   ('hub/services/systems/gestao/oficina','Oficina','Auto shop','Taller','systems',70),
   ('hub/services/systems/gestao/restaurantes','Restaurantes','Restaurants','Restaurantes','systems',80),
   ('hub/services/systems/gestao/pet','Pet','Pet','Mascotas','systems',90),
   ('hub/services/systems/gestao/pousadas-hoteis','Pousadas e hotéis','Inns and hotels','Posadas y hoteles','systems',100),
   ('hub/services/systems/atendimento-crm/atendezap','AtendeZap','AtendeZap','AtendeZap','systems',10),
   ('hub/services/automations/recepcao-direcionamento','Recepção e direcionamento','Reception and routing','Recepción y derivación','automations',10),
   ('hub/services/automations/duvidas-frequentes','Dúvidas frequentes','Frequently asked questions','Preguntas frecuentes','automations',20),
   ('hub/services/automations/agendamentos-lembretes','Agendamentos e lembretes','Scheduling and reminders','Citas y recordatorios','automations',30),
   ('hub/services/automations/qualificacao-interessados','Qualificação de interessados','Lead qualification','Calificación de interesados','automations',40),
   ('hub/services/automations/follow-up-retomada','Follow-up e retomada','Follow-up and re-engagement','Seguimiento y retoma','automations',50),
   ('hub/services/automations/atendimento-automatico-ia','Atendimento automático com IA','Automatic AI service','Atención automática con IA','automations',60),
   ('hub/services/automations/assistente-vendas','Assistente de vendas','Sales assistant','Asistente de ventas','automations',70),
   ('hub/services/automations/recuperacao-carrinho','Recuperação de carrinho','Cart recovery','Recuperación de carrito','automations',80)
  ) as v(path,pt,en,es,site,sort)
  order by array_length(string_to_array(v.path,'/'),1), v.sort
  loop
    select id into pid from catalog.offerings where path = regexp_replace(r.path,'/[^/]+$','');
    insert into catalog.offerings (parent_id, slug, path, name, site, sort)
    values (pid, regexp_replace(r.path,'^.*/',''), r.path,
            jsonb_build_object('pt-br',r.pt,'en',r.en,'es',r.es), r.site, r.sort);
  end loop;
end $$;

update catalog.offerings set schema_name = 'hub'          where path = 'hub';
update catalog.offerings set schema_name = 'systems'      where path = 'hub/services/systems';
update catalog.offerings set schema_name = 'automations'  where path = 'hub/services/automations';
update catalog.offerings set schema_name = 'consultoria'  where path = 'hub/services/consultoria';
update catalog.offerings set schema_name = 'integracoes'  where path = 'hub/services/integracoes';
update catalog.offerings set schema_name = 'upexnote'     where path = 'hub/upexnote';

-- ============================ ACESSOS ================================
-- Senhas ficam fora deste arquivo: alter role ... password '...' direto no servidor.
do $$ begin
  if not exists (select 1 from pg_roles where rolname='upexflow_n8n')      then create role upexflow_n8n login; end if;
  if not exists (select 1 from pg_roles where rolname='upexflow_readonly') then create role upexflow_readonly login; end if;
end $$;
grant usage on schema hub, catalog to upexflow_n8n, upexflow_readonly;
grant select on all tables in schema catalog to upexflow_n8n, upexflow_readonly;
grant select, insert, update on all tables in schema hub to upexflow_n8n;   -- sem DELETE: exclusão é lógica
grant select on all tables in schema hub to upexflow_readonly;
grant usage, select on all sequences in schema hub to upexflow_n8n;
alter default privileges in schema hub     grant select, insert, update on tables to upexflow_n8n;
alter default privileges in schema hub     grant usage, select on sequences to upexflow_n8n;
alter default privileges in schema hub     grant select on tables to upexflow_readonly;
alter default privileges in schema catalog grant select on tables to upexflow_n8n, upexflow_readonly;
revoke create on schema public from public;
