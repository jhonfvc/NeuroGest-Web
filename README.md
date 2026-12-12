# NeuroGest-Web
Sistema Web de Historias Clínicas y Agendamiento para un consultorio neurológico en Villa El Salvador.
Proyecto de Ingeniería de Software – Grupo 3, UNTELS (2026).

**Stack:** Django 6.1 (patrón MVT) · Tailwind CSS · SQLite en desarrollo y PostgreSQL en producción (Render) · API REST de DNI.

**Versión final:** v1.1 (Sprint 4) · 20 historias de usuario · 103 pruebas automatizadas (cobertura 91 %).
**Sistema en línea:** https://neurogest-mvp.onrender.com

## Instalación local
```bash
git clone https://github.com/jhonfvc/NeuroGest-Web.git
cd NeuroGest-Web
python -m venv venv
venv\Scripts\activate            # Windows  (Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env           # Linux/Mac: cp .env.example .env
python manage.py migrate
python manage.py cargar_demo     # usuarios, pacientes y citas ficticias (opcional)
python manage.py runserver
```
Abrir http://127.0.0.1:8000.

`cargar_demo` crea los usuarios `admin`, `recepcion`, `dr.salazar` y `dra.paredes` con la contraseña definida en `DEMO_PASSWORD` del `.env`.

Sin `RENIEC_API_TOKEN` el sistema funciona igual: la búsqueda por DNI pasa automáticamente al registro manual (HU-07).

## Pruebas
```bash
python manage.py test                      # 103 pruebas
python -m coverage run --source=seguridad,admision,hce,reportes --omit="*/migrations/*,*/tests*.py" manage.py test
python -m coverage report                  # cobertura (91 % en v1.1)
```

## Despliegue en Render
- `render.yaml` (Blueprint) crea el servicio web y la base PostgreSQL; `build.sh` instala dependencias, ejecuta `collectstatic` y `migrate`, y carga los datos demo con `cargar_demo` si `CARGAR_DEMO=True`.
- El servicio despliega la rama `main` (versión v1.1). Variables: `DJANGO_SECRET_KEY`, `DATABASE_URL`, `CARGAR_DEMO`, `DEMO_PASSWORD` y, opcionales, `RENIEC_API_TOKEN` y `EMAIL_HOST*`.
- Verificar la configuración segura con `DEBUG=False python manage.py check --deploy`.
- La base PostgreSQL gratuita vence a los 30 días: respaldar con `pg_dump` antes del vencimiento y recrearla con *Blueprint → Manual Sync* (riesgo R-08).

## Versiones
| Etiqueta | Rama | Contenido |
|---|---|---|
| `v0.1-mvp` | `mvp` | MVP del Sprint 2 (HU-01 a HU-12) |
| `v1.0` | `main` | Código de las 20 HU |
| `v1.1` | `main` | Versión final del Sprint 4: configuración de producción y despliegue |

## Módulos y Historias de Usuario
| Épica | App | HU |
|---|---|---|
| E01 Seguridad | `seguridad` | HU-01 Login por roles · HU-02 Recuperación de clave · HU-03 Creación de usuarios · HU-04 Roles (RBAC) · HU-05 Desactivación de cuenta |
| E02 Admisión y Citas | `admision` | HU-06 Búsqueda por DNI (API) · HU-07 Registro manual · HU-08 Agendamiento · HU-09 Agenda diaria · HU-10 Reprogramación · HU-11 Cancelación · HU-12 Recepción del paciente |
| E03 Historias Clínicas | `hce` | HU-13 Búsqueda de expediente · HU-14 Historial cronológico · HU-15 Triaje e IMC · HU-16 Evolución médica · HU-17 Diagnóstico CIE-10 · HU-18 Prescripción médica |
| E04 Reportes | `reportes` | HU-19 Receta en PDF · HU-20 Reporte de atenciones (gráfico, Excel y PDF) |

### Catálogo CIE-10
La migración carga un catálogo base de diagnósticos neurológicos frecuentes. Para importar el catálogo completo:
```bash
python manage.py cargar_cie10 cie10.csv            # columnas: codigo,descripcion
python manage.py cargar_cie10 cie10.csv --delimitador ";"
```

### Datos del consultorio (membrete de la receta)
Se configuran con `CONSULTORIO_NOMBRE`, `CONSULTORIO_DIRECCION` y `CONSULTORIO_TELEFONO` en el `.env`.

### Permisos por rol (HU-04)
| Ruta | Administrador | Recepción | Médico |
|---|---|---|---|
| `/usuarios/` | ✔ | – | – |
| `/admision/` (pacientes) | ✔ | ✔ | – |
| `/citas/agenda/`, `/citas/calendario/` | ✔ | ✔ | ✔ (solo sus citas) |
| `/hce/` | ✔ | – | ✔ |
| `/reportes/` | ✔ | – | – |

## Flujo de trabajo (GitFlow)
- `main`: versión estable entregada · `develop`: integración del Sprint · `feature/*`: una rama por módulo/HU.
- Commits con el formato `[HU-XX] Descripción`.
- Todo cambio entra a `develop` mediante Pull Request.
- Nunca subir `venv/`, `db.sqlite3` ni `.env`.
