-- ============================================================
-- KavanticFlow — Schema para Supabase
-- Ejecutar en: Supabase Dashboard → SQL Editor
-- ============================================================

-- ── Extensión UUID ────────────────────────────────────────
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ── Tabla: users ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS public.users (
    id            TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,
    username      TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    full_name     TEXT NOT NULL,
    email         TEXT UNIQUE NOT NULL,
    avatar_color  TEXT DEFAULT '#6366f1',
    role          TEXT DEFAULT 'member' CHECK (role IN ('admin', 'member')),
    active        BOOLEAN DEFAULT TRUE,
    created_at    TIMESTAMPTZ DEFAULT NOW()
);

-- ── Tabla: tasks ──────────────────────────────────────────
CREATE TABLE IF NOT EXISTS public.tasks (
    id           TEXT PRIMARY KEY DEFAULT gen_random_uuid()::TEXT,
    title        TEXT NOT NULL,
    description  TEXT DEFAULT '',
    status       TEXT DEFAULT 'To Do' CHECK (status IN ('To Do', 'In Progress', 'Done')),
    priority     TEXT DEFAULT 'Media' CHECK (priority IN ('Alta', 'Media', 'Baja')),
    creator_id   TEXT REFERENCES public.users(id) ON DELETE SET NULL,
    assigned_to  TEXT REFERENCES public.users(id) ON DELETE SET NULL,
    created_at   TIMESTAMPTZ DEFAULT NOW(),
    due_date     DATE,
    completed_at TIMESTAMPTZ,
    tags         JSONB DEFAULT '[]',
    comments     JSONB DEFAULT '[]'
);

-- ── Índices ───────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_tasks_status      ON public.tasks(status);
CREATE INDEX IF NOT EXISTS idx_tasks_assigned_to ON public.tasks(assigned_to);
CREATE INDEX IF NOT EXISTS idx_tasks_priority    ON public.tasks(priority);
CREATE INDEX IF NOT EXISTS idx_users_username    ON public.users(username);

-- ── RLS: desactivar para uso con service_role key ────────
-- (La app usa SUPABASE_SERVICE_KEY que bypasea RLS)
ALTER TABLE public.users DISABLE ROW LEVEL SECURITY;
ALTER TABLE public.tasks DISABLE ROW LEVEL SECURITY;

-- ── Confirmar ────────────────────────────────────────────
SELECT 'Schema creado exitosamente ✅' AS resultado;
