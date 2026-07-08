# AnimalitoPlus 🐾

Plataforma de lotería de animalitos — apuestas en **Lotto Activo**, **La Granjita** y **Selva Plus** con 38 animales cada una. Pago Móvil (Mercantil), retiros, panel admin, referidos y más.

## Stack

- **Backend:** FastAPI + PostgreSQL + Docker (desplegado en Render)
- **Frontend:** HTML / CSS / JS puro + Bootstrap 5 + Font Awesome 6 + SweetAlert2 (desplegado en Vercel)
- **Auth:** JWT + bcrypt
- **Pagos:** Pago Móvil manual (Mercantil) — admin confirma la transferencia
- **PWA:** Instalable en dispositivos móviles (manifest.json + service worker)
- **Scraper:** Resultados automáticos desde loteriadehoy.com
- **Notificaciones:** Polling de novedades al cargar el dashboard

## Características

- **Registro** con código de referido — el referidor recibe 5% de bono en la primera recarga
- **Recargas** por Pago Móvil (el usuario ingresa referencia, el admin confirma)
- **Retiros** con validación de saldo disponible
- **Apuestas** con selección múltiple de animales, 3 loterías y 3 horarios
- **Resultados automáticos** vía scraper
- **Notificaciones** de resultados de apuestas al cargar el dashboard
- **Límites de apuesta** configurables por admin (máximo por apuesta / hora / día)
- **Panel admin:** gestión de pagos, resultados (manual + scraper), configuración, referidos, auditoría
- **Recuperación de contraseña** vía email (SMTP Gmail)
- **PWA** con manifest.json y service worker

## URLs

| Recurso | URL |
|---|---|
| Frontend | https://animalito-plus.vercel.app |
| Backend (API) | https://animalitoplus-production.onrender.com |
| Health check | https://animalitoplus-production.onrender.com/api/health |

## Despliegue

### Backend (Render + Docker)

El backend se despliega como servicio Docker en Render:

```bash
docker build -t animalitoplus-backend ./backend
docker push ...
```

Render usa el `Dockerfile` en `backend/` que instala dependencias y arranca con `uvicorn`. La base de datos PostgreSQL se conecta mediante el **connection pooler de Supabase** (IPv4, puerto 6543).

**Variables de entorno requeridas** (ver `backend/.env.example`):

| Variable | Descripción |
|---|---|
| `DATABASE_URL` | PostgreSQL connection string (Supabase pooler) |
| `SECRET_KEY` | Clave para JWT |
| `ALGORITHM` | Algoritmo JWT (HS256) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Expiración del token |
| `ADMIN_EMAIL` | Email del admin |
| `ADMIN_PASSWORD` | Password del admin |
| `TEST_EMAIL` | Email de usuario test |
| `TEST_PASSWORD` | Password de usuario test |
| `SMTP_HOST` | Servidor SMTP (smtp.gmail.com) |
| `SMTP_PORT` | Puerto SMTP (587) |
| `SMTP_USER` | Usuario SMTP |
| `SMTP_PASSWORD` | Contraseña de aplicación SMTP |
| `RESET_URL_BASE` | URL base para enlaces de reset (https://animalito-plus.vercel.app) |
| `CASA_NOMBRE` | Nombre del operador |
| `CASA_BANCO` | Banco del operador |
| `CASA_TELEFONO` | Teléfono del operador |
| `CASA_CEDULA` | Cédula/RIF del operador |
| `CASA_TITULAR` | Titular de la cuenta |

Render free tier **duerme tras 15 min de inactividad**. Se mantiene activo con un ping de cron-job.org cada 5 min. El frontend reintenta 503 una vez tras 2s.

### Frontend (Vercel)

El frontend está en la raíz del repositorio. Vercel se configura como static export apuntando a `index.html`. Cada push a `main` despliega automáticamente.

La URL del backend se define en `js/app.js` como `API_BASE` (auto-detecta localhost vs producción).

## Desarrollo local

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env
# Editar DATABASE_URL (PostgreSQL local o Supabase)

# Ejecutar
uvicorn main:application --reload --port 8000
```

Con Docker:

```bash
docker build -t animalitoplus-backend .
docker run -p 8000:8000 --env-file .env animalitoplus-backend
```

### Frontend

```bash
python3 -m http.server 3000 --bind localhost
# O con live-server:
npx live-server .
```

## Estructura del proyecto

```
├── backend/
│   ├── app/
│   │   ├── __init__.py          # App FastAPI + CORS
│   │   ├── config.py            # Settings (DB, JWT, SMTP)
│   │   ├── database.py          # SQLAlchemy engine + session
│   │   ├── models.py            # Modelos: Usuario, Apuesta, Resultado, etc.
│   │   ├── schemas.py           # Pydantic schemas (request/response)
│   │   ├── animales.py           # Catálogo de 38 animales
│   │   ├── seed.py               # Seed de usuarios iniciales
│   │   └── routes/
│   │       ├── auth.py          # Login / Register / Perfil / Password reset
│   │       ├── apuestas.py      # CRUD apuestas + novedades
│   │       ├── resultados.py    # Resultados + scraper + ganadores
│   │       ├── pagos.py         # Recargas / Retiros
│   │       └── admin.py         # Admin: todo
│   ├── main.py                  # Punto de entrada uvicorn
│   ├── Dockerfile               # Imagen Docker para Render
│   ├── .env.example             # Variables de entorno de ejemplo
│   └── requirements.txt
├── css/
│   └── style.css                # Estilos personalizados
├── js/
│   ├── app.js                   # Utilidades globales, API fetch, PWA
│   ├── auth.js                  # Login / Register
│   ├── dashboard.js             # Dashboard principal, apuestas
│   └── admin.js                 # Panel admin
├── img/
│   ├── animales/                # Fotos de animales (114 archivos)
│   │   ├── lotto_activo/
│   │   ├── la_granjita/
│   │   └── selvaplus/
│   ├── loterias/                # Logos de loterías (3 archivos)
│   ├── icon-192.svg
│   ├── icon-512.svg
│   └── og-image.svg             # Open Graph image para redes
├── manifest.json                # PWA manifest
├── service-worker.js            # Service worker
├── robots.txt                   # Instrucciones para crawlers
├── sitemap.xml                 # Mapa del sitio para Google
└── *.html                      # Páginas: index, login, register, dashboard, etc.
```

## API endpoints principales

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/api/auth/login` | Iniciar sesión |
| POST | `/api/auth/register` | Registrarse (con `codigo_referido` opcional) |
| GET | `/api/auth/perfil` | Obtener perfil |
| PUT | `/api/auth/perfil` | Actualizar perfil |
| PUT | `/api/auth/password` | Cambiar contraseña (requiere actual + nueva) |
| POST | `/api/auth/forgot-password` | Solicitar restablecimiento de contraseña (envía email) |
| POST | `/api/auth/reset-password` | Restablecer contraseña con token |
| GET | `/api/auth/balance` | Obtener saldo |
| POST | `/api/apuestas` | Crear apuesta |
| GET | `/api/apuestas?loteria=&fecha=&offset=` | Historial de apuestas (paginado, 50 por página) |
| GET | `/api/apuestas/novedades` | Resultados recientes no vistos |
| GET | `/api/resultados?loteria=&fecha=` | Resultados por lotería |
| GET | `/api/resultados/ganadores` | Ganadores (solo animales ganadores, no toda la apuesta) |
| GET | `/api/pagos/historial?tipo=` | Historial de recargas/retiros |
| POST | `/api/pagos/recarga` | Solicitar recarga |
| POST | `/api/pagos/retiro` | Solicitar retiro |
| GET | `/api/admin/pagos` | Listar pagos (admin) |
| PUT | `/api/admin/pagos/{id}/estado` | Cambiar estado de pago (admin) |
| POST | `/api/admin/resultados` | Ingresar resultado manual (admin) |
| POST | `/api/admin/scraper` | Ejecutar scraper (admin) |
| GET | `/api/admin/config/limites` | Ver límites (admin) |
| PUT | `/api/admin/config/limites` | Actualizar límites (admin) |
| GET | `/api/admin/config/casa` | Ver datos de CASA (admin) |
| PUT | `/api/admin/config/casa` | Actualizar datos de CASA (admin) |
| GET | `/api/admin/referidos` | Listar referidos (admin) |
| GET | `/api/admin/auditoría` | Ver auditoría (admin) |
| GET | `/api/health` | Health check |

## SEO

La página está optimizada para motores de búsqueda:

- **Meta tags** descriptivos en cada página pública
- **Open Graph** para previsualización en WhatsApp, Facebook, etc.
- **sitemap.xml** con todas las URLs públicas y prioridades
- **robots.txt** que bloquea páginas protegidas (dashboard, admin, etc.)
- **JSON-LD** con schema.org para que Google entienda la estructura del sitio

Para registrar el sitio en Google:

1. Ir a https://search.google.com/search-console
2. Agregar propiedad `https://animalito-plus.vercel.app`
3. Verificar con el meta tag `google-site-verification` (ya está en `index.html`)
4. Solicitar indexación

## Licencia

Proyecto privado — uso personal. No redistribuir sin autorización.