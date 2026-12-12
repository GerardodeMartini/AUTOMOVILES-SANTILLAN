# Automóviles Santillán — Plataforma Web, Catálogo Multimarca y Panel Administrativo

Plataforma web integral desarrollada en **Django 5** para la concesionaria **Automóviles Santillán** (Quemú Quemú, La Pampa, Argentina). Combina un catálogo público moderno e interactivo en **Bootstrap 5.3** con conversión automática de imágenes a **WebP**, integración de entregas desde **Instagram**, contacto directo por **WhatsApp** y un **Panel Administrativo a medida**.

---

## 🎨 Sistema de Diseño & Identidad Visual (Referencia UI / Google Stitch)

- **Paleta de Colores Oficial:**
  - **Azul Marino Principal (`--santillan-navy`):** `#01072c` / `#00041d` / `#060e3b`
  - **Rojo Acento (`--santillan-red`):** `#e90b0f`
  - **Cian Detalles (`--santillan-cyan`):** `#72c5d6`
  - **Plata / Texto Secundario (`--santillan-silver`):** `#b8bccd`
  - **Dorado Destacados:** `#f59e0b` (sobre fondo `#fffbeb`)
  - **Fondo General:** `#f8fafc` con tarjetas blancas `#ffffff` y bordes `#e2e8f0`
- **Tipografías (Google Fonts):**
  - Títulos y marca: `Montserrat` (`400`, `600`, `700`, `800`)
  - Cuerpo e interfaz: `Open Sans` (`400`, `500`, `600`)
- **Iconografía:** Bootstrap Icons `1.11.3`

---

## 🧭 Arquitectura Visual de la Página Principal (`/`)

La portada pública (`templates/catalogo/lista_vehiculos.html` + `templates/base.html`) sigue este flujo vertical de secciones:

1. **Header Fijo (`navbar-santillan`):**
   - Logotipo oficial a la izquierda, enlaces rápidos (*Inicio*, *Catálogo*), botones directos de WhatsApp para asesores (**Pablo** y **Nacho**) y botón de acceso al **Panel Administrativo**.
2. **Hero Portada Full-Width:**
   - Imagen panorámica a pantalla completa con superposición azul marino en degradado, propuesta de valor, botón CTA *"Ver Catálogo"*, accesos a ventas y tarjeta flotante con contador en vivo de **Vehículos Disponibles**.
3. **Autos Destacados (`#autos-destacados`):**
   - **Formato Vitrina en Carrusel (1 vehículo a la vez):** Tarjeta dividida en 2 columnas (fotografía amplia a la izquierda + ficha técnica, precio, píldoras de especificaciones y botón *"Ver más detalles"* a la derecha).
   - **Rotación automática cada 5 segundos** (`5000 ms`) con pausa en `hover`.
   - **Selector de mini-imágenes debajo:** Tira horizontal de miniaturas con indicador activo para cambiar manualmente entre autos destacados.
   - **Visor de Imagen Completa (Lightbox Modal):** Al hacer clic en la foto del destacado se abre un modal oscuro a pantalla completa con la imagen sin recortes y navegación entre todas las fotos de esa unidad.
4. **Carrusel Infinito de Marcas Líderes (`#marcas-trabajadas`):**
   - Encabezado *"Trabajamos con las marcas líderes del mercado"*.
   - Banda continua en bucle infinito de **derecha a izquierda** con los **11 logos originales oficiales** locales (`static/img/marcas/`): **Ford, Volkswagen, Chevrolet, Chery, Renault, Peugeot, Toyota, Fiat, Citroën, Nissan y Jeep**.
   - **Efecto Gris → Color Oficial:** En reposo se muestran en escala de grises uniforme y al pasar el mouse (`hover`) revelan su color original oficial; al hacer clic filtran el catálogo inferior por esa marca.
5. **Catálogo Completo (`#catalogo` + `#catalogo-content-area`):**
   - Encabezado **Catálogo Completo** acompañado por la barra integrada de **Filtrar por Categoría** (*Todas, Destacados, Pick up, Hatchback, Sedan, Utilitario, 7 asientos*) y buscador de texto (*marca, modelo, motor, año*).
   - **Filtrado instantáneo vía AJAX (`fetch` + `History API`)** sin recargar la página ni reiniciar los carruseles superiores.
   - Grilla responsiva (`1 / 2 / 3` columnas) de tarjetas de vehículos con foto WebP, badges flotantes y lista técnica resumida.
6. **Confiaron en nosotros (`#confianza`):**
   - Grilla de tarjetas estilo Instagram alimentadas desde el modelo `EntregaInstagram` con foto de entrega real, descripción, hashtags y enlace directo al post original en `@automovilessantillan`.
7. **Formulario de Contacto Directo con Pablo (`#contacto-directo`):**
   - Formulario validado con **Nombre y apellido**, **Teléfono o celular**, **Mensaje** y botón **Enviar**, que formatea la consulta y abre directamente la conversación de WhatsApp con **Pablo** (`+54 9 2302 51-8898`).
8. **Pie de Página Institucional (`footer#contacto`):**
   - Distribución en 4 columnas:
     1. Logo redondo oficial.
     2. Navegación rápida, WhatsApp (*Pablo* / *Nacho*) e íconos de Facebook e Instagram.
     3. **Horarios de atención:**
        - *Lun a Vie:* `8:00–12:30 · 16:00–20:00`
        - *Sábados:* `8:30–12:15`
        - *Dom y feriados:* `Cerrado`
     4. Mapa interactivo de **Google Maps** embebido y enlace directo a *Bartolomé Mitre 86, Quemú Quemú, La Pampa*.

---

## ⚙️ Otras Vistas y Funcionalidades Backend

- **Detalle de Vehículo (`/vehiculo/<id>/`):**
  - Carrusel Bootstrap 5 con miniaturas, descripción completa, tabla de ficha técnica, botones de consulta pre-cargada por WhatsApp para Pablo y Nacho, llamada telefónica y sugerencia de vehículos relacionados de la misma categoría.
- **Panel Administrativo a Medida (`/panel/`):**
  - Login exclusivo para superusuarios/administradores (`/panel/login/`).
  - Dashboard con métricas de stock (*Total*, *Visibles*, *Pausados*, *Destacados*), buscador interno, toggles rápidos AJAX/POST para **Disponible** y **Destacado**.
  - Alta y edición de vehículos con carga múltiple de **hasta 20 fotos** convertidas automáticamente a **WebP** optimizado (`catalogo/utils.py`) y limpieza automática de archivos originales.
  - Módulo de importación y gestión de posteos de **Instagram** para la sección *Confiaron en nosotros* (`catalogo/utils_instagram.py`).

---

## 🗂 Estructura del Proyecto

```text
automoviles santillan/
├── catalogo/                        # App principal
│   ├── management/commands/         # crear_superusuario, poblar_catalogo, limpiar_media_huerfana
│   ├── migrations/                  # Esquema ORM (Vehiculo, VehiculoImagen, EntregaInstagram)
│   ├── models.py                    # Modelos de datos y conversión WebP automática
│   ├── views.py                     # Vistas públicas del catálogo y CRUD del panel
│   ├── urls.py                      # 16 rutas públicas y administrativas
│   ├── forms.py                     # Formularios validados con estilos Bootstrap 5
│   ├── utils.py                     # Optimización de imágenes a WebP con Pillow
│   └── utils_instagram.py           # Extracción de metadatos e imagen de posts de Instagram
├── concesionaria/                   # Configuración global del proyecto Django
│   ├── settings.py                  # PostgreSQL / SQLite, WhiteNoise, variables .env
│   └── urls.py                      # Enrutador raíz y archivos multimedia
├── static/img/                      # Identidad gráfica, portada y logos oficiales en static/img/marcas/
├── templates/
│   ├── base.html                    # Layout maestro, navbar fijo, variables CSS y footer de 4 columnas
│   ├── catalogo/                    # lista_vehiculos.html y detalle_vehiculo.html
│   └── panel/                       # Pantallas del panel administrativo
├── Dockerfile & entrypoint.sh       # Contenedor listo para producción (Gunicorn + WhiteNoise)
├── .agentignore & .clineignore      # Exclusión estricta de contexto para agentes de IA y LM Studio
└── requirements.txt                 # Django 5.x, psycopg2-binary, Pillow, django-environ, gunicorn, whitenoise
```

---

## 🛠 Instalación y Puesta en Marcha Local

1. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configurar variables de entorno (`.env`):**
   Copiar `.env.example` a `.env` (`USE_SQLITE=True` para desarrollo local rápido o `USE_SQLITE=False` con credenciales PostgreSQL).

3. **Ejecutar migraciones y datos iniciales:**
   ```bash
   python manage.py migrate
   python manage.py crear_superusuario
   python manage.py poblar_catalogo
   ```

4. **Iniciar servidor local:**
   ```bash
   python manage.py runserver
   ```

---

## 🌐 URLs Principales

| Vista | Ruta | Descripción |
|---|---|---|
| **Inicio / Catálogo** | `/` | Portada, Autos Destacados, Marcas, Catálogo AJAX, Entregas y Contacto con Pablo |
| **Detalle de Unidad** | `/vehiculo/<id>/` | Galería con miniaturas, ficha técnica completa y contacto directo |
| **Panel Administrativo** | `/panel/` | Gestión integral de stock, destacados y entregas de Instagram |
| **Login del Panel** | `/panel/login/` | Acceso restringido a administradores |
| **Nuevo Vehículo** | `/panel/vehiculo/nuevo/` | Carga de unidad con hasta 20 fotos auto-optimizadas a WebP |
