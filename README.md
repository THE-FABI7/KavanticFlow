# KavanticFlow v2 — con Supabase + JWT + Vercel

Dashboard de gestión de tareas tipo Kanban con autenticación JWT, base de datos Supabase (PostgreSQL) y despliegue en Vercel.

---

## 🗂 Estructura del proyecto

```
kavanticflow/
├── api/
│   └── index.py              ← Entry point para Vercel
├── app/
│   ├── main.py               ← FastAPI app principal
│   ├── dependencies.py       ← Helpers JWT / sesión
│   ├── models/schemas.py     ← Dataclasses y constantes
│   ├── repositories/
│   │   ├── supabase_repo.py  ← Acceso a Supabase (PostgreSQL)
│   │   └── json_repo.py      ← Shim → supabase_repo
│   ├── routers/
│   │   ├── auth.py           ← Login/Logout con JWT cookie
│   │   ├── tasks.py          ← CRUD de tareas
│   │   ├── reports.py        ← Exportar CSV/PDF
│   │   └── admin.py          ← Gestión de usuarios (solo admin)
│   ├── services/
│   │   ├── auth_service.py   ← bcrypt + JWT
│   │   ├── task_service.py
│   │   └── report_service.py
│   └── templates/
│       ├── base.html
│       ├── login.html
│       ├── board.html
│       ├── task_list.html
│       ├── task_detail.html
│       └── admin_users.html  ← Panel gestión de usuarios
├── supabase_schema.sql        ← Schema a ejecutar en Supabase
├── requirements.txt
├── vercel.json
├── run.py                     ← Servidor local
└── .env.example               ← Plantilla de variables de entorno
```

---

## 🛠 Configuración paso a paso

### 1. Crear el schema en Supabase

1. Ve a [supabase.com](https://supabase.com) → tu proyecto
2. Abre **SQL Editor**
3. Pega el contenido de `supabase_schema.sql` y ejecuta
4. Verifica que se crearon las tablas `users` y `tasks`

### 2. Obtener credenciales de Supabase

En tu proyecto Supabase → **Settings → API**:
- **Project URL**: `https://mrqosjziunfkiquumych.supabase.co`
- **service_role key**: la clave larga que empieza con `eyJ...` (¡mantenla secreta!)

> ⚠️ Usa la `service_role` key (no la `anon` key). La `service_role` bypasea RLS y permite operaciones admin.

### 3. Configurar variables de entorno locales

```bash
cp .env.example .env
# Editar .env con tus valores reales
```

Contenido del `.env`:
```env
SUPABASE_URL=https://mrqosjziunfkiquumych.supabase.co
SUPABASE_SERVICE_KEY=tu_service_role_key_aqui
SECRET_KEY=genera_una_clave_aleatoria_larga
```

Genera `SECRET_KEY`:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 4. Instalar dependencias y correr localmente

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

Accede en: `http://localhost:8000`  
Usuario admin: `admin` / `admin123`

---

## 🚀 Despliegue en Vercel

### Opción A — Vercel CLI (recomendado)

```bash
npm i -g vercel
vercel login
vercel
```

Cuando te pregunte por el framework, selecciona **Other**.

### Opción B — Vercel Dashboard

1. Sube el proyecto a GitHub
2. Ve a [vercel.com](https://vercel.com) → **New Project** → importa el repo
3. Framework: **Other**

### Variables de entorno en Vercel

En Vercel → tu proyecto → **Settings → Environment Variables**, agrega:

| Variable | Valor |
|---|---|
| `SUPABASE_URL` | `https://mrqosjziunfkiquumych.supabase.co` |
| `SUPABASE_SERVICE_KEY` | Tu service_role key |
| `SECRET_KEY` | Tu clave aleatoria larga |

### Variables secretas con Vercel CLI

```bash
vercel secrets add supabase_url "https://mrqosjziunfkiquumych.supabase.co"
vercel secrets add supabase_service_key "tu_service_role_key"
vercel secrets add secret_key "tu_clave_secreta"
```

---

## 👥 Panel de administración de usuarios

El administrador accede desde el navbar → **👥 Usuarios** (solo visible con rol `admin`).

Desde ahí puede:
- **Crear** nuevos usuarios con nombre, email, contraseña, rol y color de avatar
- **Activar / Desactivar** usuarios sin eliminarlos
- **Cambiar contraseña** de cualquier usuario
- **Eliminar** usuarios

---

## 🔐 Flujo de autenticación JWT

1. Usuario hace POST `/login` con `username` + `password`
2. Se verifica con bcrypt contra `password_hash` en Supabase
3. Se genera un JWT firmado con `SECRET_KEY` (expira en 8h)
4. El JWT se almacena en una **cookie HttpOnly** (`kf_token`)
5. Cada request protegido decodifica la cookie para obtener `user_id` y `role`

---

## 🧑‍💻 Usuarios por defecto (seed)

Si la base de datos está vacía al iniciar, se crean automáticamente:

| Usuario | Contraseña | Rol |
|---|---|---|
| `admin` | `admin123` | Administrador |
| `ana` | `ana123` | Miembro |
| `carlos` | `carlos123` | Miembro |
| `lucia` | `lucia123` | Miembro |

> Cambia las contraseñas desde el panel de administración antes de producción.
