-- Pegar en Supabase > SQL Editor y pulsar "Run" (una sola vez).

create table public.progreso (
    usuario uuid primary key references auth.users (id) on delete cascade,
    datos   jsonb not null
);

-- Seguridad por filas: cada persona solo puede ver y cambiar su propia fila
alter table public.progreso enable row level security;

create policy "cada quien su progreso" on public.progreso
    for all to authenticated
    using ((select auth.uid()) = usuario)
    with check ((select auth.uid()) = usuario);

revoke all on public.progreso from anon;
grant select, insert, update, delete on public.progreso to authenticated;
