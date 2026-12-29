-- foorBOSS / basketBOSS: βάση δεδομένων για τη beta
-- Τρέχει ΜΙΑ φορά: Supabase -> SQL Editor -> New query -> κόλλα όλο το αρχείο -> Run.
-- Χρειάζεται ενεργό "Anonymous sign-ins" (Authentication -> Sign In / Providers).
-- Σχέδιο: δεν δοκιμάστηκε σε πραγματικό Supabase από το περιβάλλον όπου γράφτηκε.

create extension if not exists pgcrypto;

-- 1. Παίκτες (ένας ανώνυμος λογαριασμός ανά κινητό)
create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  name text not null check (char_length(name) between 1 and 40),
  level text not null default 'casual' check (level in ('casual','regular','pro')),
  created_at timestamptz not null default now()
);

-- 2. Ματς
create table if not exists public.matches (
  id uuid primary key default gen_random_uuid(),
  code text not null unique default substr(replace(gen_random_uuid()::text,'-',''),1,8),
  sport text not null check (sport in ('futsal','basket')),
  host_id uuid not null references public.profiles(id) on delete cascade,
  venue_name text not null,
  venue_area text,
  starts_at timestamptz not null,
  capacity int not null check (capacity between 4 and 24),
  price_total numeric(8,2) not null check (price_total >= 0),
  mode text not null default 'fun' check (mode in ('fun','level')),
  is_open boolean not null default false,       -- ψάχνει αντίπαλη παρέα / παίκτη
  status text not null default 'open' check (status in ('open','full','cancelled')),
  created_at timestamptz not null default now()
);

-- 3. Παίκτες ανά ματς
create table if not exists public.match_players (
  match_id uuid not null references public.matches(id) on delete cascade,
  player_id uuid not null references public.profiles(id) on delete cascade,
  paid boolean not null default false,          -- στη beta η πληρωμή είναι ψεύτικη
  waiting boolean not null default false,       -- αναμονή αν είναι γεμάτο
  joined_at timestamptz not null default now(),
  primary key (match_id, player_id)
);

create index if not exists matches_open_idx on public.matches (is_open, starts_at);

-- 4. Ασφάλεια (Row Level Security)
alter table public.profiles enable row level security;
alter table public.matches enable row level security;
alter table public.match_players enable row level security;

-- Προφίλ: ο καθένας βλέπει και αλλάζει μόνο το δικό του
drop policy if exists profiles_self on public.profiles;
create policy profiles_self on public.profiles for all to authenticated
  using (id = auth.uid()) with check (id = auth.uid());

-- Οι παίκτες ενός ματς βλέπουν τα ονόματα των άλλων στο ίδιο ματς
drop policy if exists profiles_same_match on public.profiles;
create policy profiles_same_match on public.profiles for select to authenticated
  using (exists (
    select 1 from public.match_players a join public.match_players b on a.match_id = b.match_id
    where a.player_id = auth.uid() and b.player_id = profiles.id));

-- Ματς: τα ανοιχτά τα βλέπουν όλοι οι συνδεδεμένοι, τα υπόλοιπα όσοι συμμετέχουν
drop policy if exists matches_read on public.matches;
create policy matches_read on public.matches for select to authenticated
  using (is_open or host_id = auth.uid() or exists (
    select 1 from public.match_players mp where mp.match_id = matches.id and mp.player_id = auth.uid()));
drop policy if exists matches_insert on public.matches;
create policy matches_insert on public.matches for insert to authenticated
  with check (host_id = auth.uid());
drop policy if exists matches_update on public.matches;
create policy matches_update on public.matches for update to authenticated
  using (host_id = auth.uid()) with check (host_id = auth.uid());
drop policy if exists matches_delete on public.matches;
create policy matches_delete on public.matches for delete to authenticated
  using (host_id = auth.uid());

-- Συμμετοχές: βλέπεις τις συμμετοχές των ματς που είσαι μέσα ή που είναι ανοιχτά
drop policy if exists mp_read on public.match_players;
create policy mp_read on public.match_players for select to authenticated
  using (player_id = auth.uid() or exists (
    select 1 from public.matches m where m.id = match_players.match_id and (m.is_open or m.host_id = auth.uid())));
drop policy if exists mp_update_own on public.match_players;
create policy mp_update_own on public.match_players for update to authenticated
  using (player_id = auth.uid()) with check (player_id = auth.uid());
drop policy if exists mp_delete_own on public.match_players;
create policy mp_delete_own on public.match_players for delete to authenticated
  using (player_id = auth.uid());
-- Δεν υπάρχει policy insert: η είσοδος σε ματς γίνεται ΜΟΝΟ από τις συναρτήσεις παρακάτω.

-- 5. Συναρτήσεις

-- Δημιουργία ματς: ο διοργανωτής μπαίνει αυτόματα ως πρώτος παίκτης
create or replace function public.create_match(
  p_sport text, p_venue_name text, p_venue_area text, p_starts_at timestamptz,
  p_capacity int, p_price_total numeric, p_mode text, p_is_open boolean
) returns public.matches language plpgsql security definer set search_path = public as $$
declare m public.matches;
begin
  if auth.uid() is null then raise exception 'not signed in'; end if;
  insert into public.matches(sport,host_id,venue_name,venue_area,starts_at,capacity,price_total,mode,is_open)
  values (p_sport,auth.uid(),p_venue_name,p_venue_area,p_starts_at,p_capacity,p_price_total,p_mode,p_is_open)
  returning * into m;
  insert into public.match_players(match_id,player_id) values (m.id,auth.uid());
  return m;
end $$;

-- Είσοδος με το link πρόσκλησης (code). Αν είναι γεμάτο, μπαίνεις σε αναμονή.
create or replace function public.join_match(p_code text)
returns table(match_id uuid, waiting boolean) language plpgsql security definer set search_path = public as $$
declare m public.matches; n int; w boolean;
begin
  if auth.uid() is null then raise exception 'not signed in'; end if;
  select * into m from public.matches where code = p_code and status <> 'cancelled';
  if not found then raise exception 'match not found'; end if;
  select count(*) into n from public.match_players mp where mp.match_id = m.id and not mp.waiting;
  w := n >= m.capacity;
  insert into public.match_players(match_id,player_id,waiting) values (m.id,auth.uid(),w)
  on conflict (match_id,player_id) do nothing;
  if not w and n + 1 >= m.capacity then update public.matches set status='full' where id = m.id; end if;
  return query select m.id, w;
end $$;

-- Προβολή ματς από link πριν μπεις (μόνο τα βασικά, όχι λίστα παικτών)
create or replace function public.match_by_code(p_code text)
returns table(id uuid, sport text, venue_name text, venue_area text, starts_at timestamptz,
              capacity int, price_total numeric, mode text, status text, host_name text, players int)
language sql security definer set search_path = public as $$
  select m.id,m.sport,m.venue_name,m.venue_area,m.starts_at,m.capacity,m.price_total,m.mode,m.status,
         p.name,(select count(*)::int from public.match_players mp where mp.match_id=m.id and not mp.waiting)
  from public.matches m join public.profiles p on p.id = m.host_id
  where m.code = p_code and m.status <> 'cancelled';
$$;

grant execute on function public.create_match, public.join_match, public.match_by_code to authenticated;
