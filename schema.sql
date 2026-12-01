-- God's Canopy Fundraising database
-- Run this script in Supabase Dashboard > SQL Editor.
-- The Streamlit server uses the service_role key stored in secrets.
-- Never place the service_role key in public code or the browser.

create extension if not exists pgcrypto;

create table if not exists public.pledges (
    id uuid primary key default gen_random_uuid(),
    full_name text not null,
    phone text not null,
    pledge_amount bigint not null check (pledge_amount > 0),
    preferred_method text not null default 'Either / not decided',
    supporter_note text,
    status text not null default 'Pledged',
    created_at timestamptz not null default now()
);

create table if not exists public.payments (
    id uuid primary key default gen_random_uuid(),
    pledge_id uuid not null references public.pledges(id) on delete restrict,
    amount bigint not null check (amount > 0),
    payment_method text not null,
    transaction_reference text,
    payment_date date not null default current_date,
    recorded_by text not null default 'Administrator',
    created_at timestamptz not null default now()
);

create index if not exists idx_pledges_created_at on public.pledges(created_at desc);
create index if not exists idx_payments_pledge_id on public.payments(pledge_id);
create index if not exists idx_payments_date on public.payments(payment_date desc);

alter table public.pledges enable row level security;
alter table public.payments enable row level security;

-- Do not create anon/authenticated policies for these tables.
-- Only the server-side service_role key in Streamlit should access them.
