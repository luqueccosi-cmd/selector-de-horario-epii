-- Pegar en Supabase > SQL Editor y pulsar "Run" (una sola vez, después de progreso.sql).
-- Cada fila es "esta persona está en el grupo de este código". Solo guarda nombre y horas ocupadas.

create table public.miembros (
    codigo  text  not null check (codigo ~ '^[A-Z2-9]{8}$'),
    usuario uuid  not null default auth.uid() references auth.users (id) on delete cascade,
    nombre  text  not null check (char_length(nombre) between 1 and 60),
    horario jsonb not null default '[]',
    primary key (codigo, usuario)
);

alter table public.miembros enable row level security;

-- Códigos de los grupos de quien pregunta (security definer evita que la regla se llame a sí misma)
create function public.mis_codigos() returns setof text
    language sql stable security definer set search_path = ''
    as $$ select codigo from public.miembros where usuario = auth.uid() $$;

revoke execute on function public.mis_codigos() from public, anon;
grant execute on function public.mis_codigos() to authenticated;

create policy "ver a mi grupo" on public.miembros for select to authenticated
    using (usuario = (select auth.uid()) or codigo in (select public.mis_codigos()));
create policy "agregarme" on public.miembros for insert to authenticated
    with check (usuario = (select auth.uid()));
create policy "cambiar lo mio" on public.miembros for update to authenticated
    using (usuario = (select auth.uid())) with check (usuario = (select auth.uid()));
create policy "salirme" on public.miembros for delete to authenticated
    using (usuario = (select auth.uid()));

revoke all on public.miembros from anon;
grant select, insert, update, delete on public.miembros to authenticated;
