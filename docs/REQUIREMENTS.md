# 📋 Mapeo de los 150 Requerimientos Funcionales

Cada requerimiento está mapeado al archivo/endpoint que lo implementa.

## 1-10 · Interfaz Principal y Navegación

| # | Requerimiento | Implementación |
|---|---|---|
| 1 | Carrusel de imágenes destacadas | `frontend/js/modules/carousel.js` + `#heroCarousel` |
| 2 | Menú superior visible en todas las pantallas | `frontend/index.html` `.navbar` (sticky) |
| 3 | Menú con accesos Inicio/Galería/Cotizar/Contacto | `.navbar__links` |
| 4 | Clic en logo → página principal | `frontend/js/modules/navbar.js` data-goto |
| 5 | Responsive (celular/tablet/monitor) | `main.css` @media 1024px / 768px |
| 6 | Redes sociales en footer | `.footer__socials` con IG/FB/TK/WA |
| 7 | Botón fijo "Cotizar" inferior | `.cotizar-fab` (FAB flotante) |
| 8 | Texto sobre el artista en inicio | `.bio-section` + campo `StudioSettings.bio` |
| 9 | Dirección del estudio en footer | `.footer__col` data-label "Dirección" |
| 10 | Horarios de apertura en footer | `.footer__col` data-label "Horarios" |

## 11-25 · Explorador Anatómico (SVG)

| # | Requerimiento | Implementación |
|---|---|---|
| 11 | Figura del cuerpo humano SVG interactiva | `frontend/js/modules/bodyExplorer.js` |
| 12 | Vista frontal y trasera | `SVG_FRONT` y `SVG_BACK` en `bodyExplorer.js` |
| 13 | Botón frente/espalda | `.view-toggle` (2 botones) |
| 14 | Clic en zona del cuerpo | event `click` en `.body-zone-path` |
| 15 | Hover cambia color | CSS `.body-zone-path:hover` |
| 16 | Clic → abre galería | `onZoneClick` → `gallery.filterByZone()` |
| 17 | Galería filtra solo tatuajes de esa zona | `backend/app/api/endpoints/gallery.py` `body_zone` |
| 18 | Título "Trabajos en {zona}" | `#filterBanner` + `filterBannerText` |
| 19 | Botón "Quitar filtro" | `#clearFilterBtn` en `gallery.js` |
| 20 | Botón "Cotizar un tatuaje aquí" | `quote.fill({ body_zone })` |
| 21 | Auto-llena la zona en el cotizador | `quote.fill()` en `app.js` |
| 22 | SVG nítido en cualquier tamaño | `viewBox="0 0 200 400"` escalable |
| 23 | Panel admin puede desactivar zonas | `Artist.disabled_body_zones` (JSON) |
| 24 | Partes desactivadas en gris | CSS `.body-zone-path.disabled` |
| 25 | Icono de carga | `#galleryLoader` |

## 26-45 · Galería de Trabajos

| # | Requerimiento | Implementación |
|---|---|---|
| 26 | Diseño en cuadrícula | CSS `.gallery__grid` |
| 27 | Lazy loading | `<img loading="lazy">` |
| 28 | Tocar foto → pantalla completa | Lightbox en `gallery.js` |
| 29 | Info tamaño/estilo/zona en lightbox | `#lightboxInfo` |
| 30 | Botón "Quiero uno como este" | `#wantSameBtn` |
| 31 | Filtro por Estilo | `#filterStyle` |
| 32 | Filtro por Tamaño | `#filterSize` |
| 33 | Filtro por Zona | `#filterZone` |
| 34 | Varios filtros al mismo tiempo | Query combinada en `/api/v1/gallery` |
| 35 | Mensaje "no hay resultados" | `#galleryEmpty` |
| 36 | Cargar en bloques de 20 + "Ver más" | `PAGE_LIMIT = 20`, `#loadMoreBtn` |
| 37 | Compartir por WhatsApp | `#shareWaBtn` con `wa.me` |
| 38 | Ordenar por recientes | `sort=recent` default |
| 39 | Ordenar por más vistos | `sort=popular` (usa `GalleryItem.views`) |
| 40 | "Quiero uno como este" copia datos | `onWantSame` → `quote.fill()` |
| 41 | Alt text SEO | `GalleryItem.alt_text` |
| 42 | Oscurecer al filtrar | `.gallery__grid.loading` |
| 43 | Swipe móvil en lightbox | `touchstart/touchend` en `gallery.js` |
| 44 | "X" para cerrar lightbox | `#lightboxClose` |
| 45 | Tecla Escape cierra lightbox | event `keydown` |

## 46-65 · Formulario del Cotizador

| # | Requerimiento | Implementación |
|---|---|---|
| 46 | Formulario fácil de leer | `#quoteForm` con secciones |
| 47 | Campo Nombre | `[name="client_name"]` |
| 48 | Campo Email | `[name="client_email"]` |
| 49 | Campo WhatsApp | `[name="client_phone"]` |
| 50 | Validar formato email | `validateEmail()` en `quote.js` + Pydantic `EmailStr` |
| 51 | Validar WhatsApp solo números | `validatePhone()` + `validate_phone` (schema) |
| 52 | Lista desplegable Estilo | `<select name="style">` |
| 53 | Lista desplegable Tamaño | `<select name="size">` |
| 54 | Lista desplegable Zona | `<select name="body_zone">` |
| 55 | Caja de texto idea | `<textarea name="description">` |
| 56 | Máx 500 letras | `maxlength="500"` + Pydantic `max_length=500` |
| 57 | Subir hasta 3 fotos | `MAX_FILES = 3` |
| 58 | Solo JPG/PNG | `ALLOWED_MIME` + `validate_image` |
| 59 | Máx 5MB | `MAX_SIZE` + `max_upload_size_mb` |
| 60 | Borrar foto subida | `.upload-preview__remove` |
| 61 | Vista previa de fotos | `renderPreviews()` |
| 62 | Exigir campos requeridos | `validate()` en `quote.js` |
| 63 | Fotos y descripción opcionales | Sin `required` |
| 64 | Marcar en rojo campos vacíos | `.invalid` CSS + `showError()` |
| 65 | Botón "Ver precio y agendar" | `#showPriceBtn` |

## 66-75 · Cálculo de Precios y Puntos

| # | Requerimiento | Implementación |
|---|---|---|
| 66 | Precio inicial por tamaño | `pricing.py` `size_prices` |
| 67 | Multiplicar por estilo | `style_multipliers` |
| 68 | Sumar costo zona difícil | `zone_multipliers` (costillas 1.4, cuello 1.5) |
| 69 | Precio como rango | `format_price_range()` → "$1,500 - $2,000 MXN" |
| 70 | Texto "costo aproximado" | `PRICE_DISCLAIMER` |
| 71 | Precio cambia al instante | `debounce(previewPrice)` en `quote.js` |
| 72 | Puntos de energía por tamaño | `calculate_energy_points()` |
| 73 | Puntos no se muestran al cliente | Campo interno, no renderizado |
| 74 | Admin cambia precios | Endpoint `PUT /settings` |
| 75 | Multi-sesión aviso | `multi_session` + `#multiSessionNotice` |

## 76-95 · Calendario Inteligente

| # | Requerimiento | Implementación |
|---|---|---|
| 76 | Calendario mes actual | `calendar.js` `render()` |
| 77 | Bloquear días pasados | `calendar__day--past` |
| 78 | Sumar puntos con citas existentes | `_points_used_on()` en `calendar_service.py` |
| 79 | Verde = disponible | `color: 'green'` |
| 80 | Amarillo = apenas cabe | `color: 'yellow'` (< 15% libre) |
| 81 | Rojo = no alcanza | `color: 'red'`, no clickeable |
| 82 | Recalcular al cambiar tamaño | `calendar.setPoints()` |
| 83 | Ver mes siguiente/anterior | `#calPrev` / `#calNext` |
| 84 | Bloquear próximos 2 días | `min_booking_lead_days` |
| 85 | Tocar día verde/amarillo | `selectable: true` |
| 86 | Botones Mañana/Tarde | `#slotPicker` |
| 87 | Si día completo, sin turno | `slots_available: []` → fullday |
| 88 | Botón "Enviar Solicitud" | `#submitQuoteBtn` |
| 89 | Mensaje éxito + número de ticket | `#confirmModal` + `ticket_number` |
| 90 | Limpiar formulario | `form.reset()` |
| 91 | Correo al cliente | `send_email("quote_received")` |
| 92 | Correo con fecha y precio | template `quote_received` |
| 93 | Días de descanso en gris | `rest_weekdays` + `color: 'gray'` |
| 94 | Guardar en MySQL como "Pendiente" | `AppointmentStatus.PENDING` |
| 95 | Avisar que el artista confirmará | Modal + template |

## 96-105 · Seguridad y Panel Admin

| # | Requerimiento | Implementación |
|---|---|---|
| 96 | Pantalla login secreta | `admin.html` `#loginScreen` |
| 97 | Pedir email y contraseña | `#loginForm` |
| 98 | Bloquear 15 min tras 5 intentos | `failed_attempts` + `locked_until` |
| 99 | Contador de pendientes | `/dashboard/summary` → `#kpiPending` |
| 100 | Lista de citas de hoy | `#todayList` |
| 101 | Ingresos mes estimados | `month_revenue_projected` |
| 102 | Menú lateral | `.admin-sidebar` |
| 103 | Botón cerrar sesión | `#logoutBtn` → `doLogout()` |
| 104 | Auto-logout 2 horas | `INACTIVITY_MS` |
| 105 | Recuperar contraseña | `/auth/password/request` + `/reset` |

## 106-125 · Manejo de Citas (Admin)

| # | Requerimiento | Implementación |
|---|---|---|
| 106 | Tabla con todas las solicitudes | `GET /appointments` |
| 107 | Filtros Pendientes/Aprobadas/Terminadas | `?status=` |
| 108 | Clic en fila abre detalles | `openAppointmentDetail()` |
| 109 | Botón "Aprobar" | action=1 → PATCH status=approved |
| 110 | Reservar puntos permanentemente | `BLOCKING_STATUSES` |
| 111 | Admin ajusta precio manual | `final_price` en PATCH |
| 112 | Botón "Rechazar" con motivo | action=2 + `reject_reason` |
| 113 | "Sugerir otro día" | action=3 |
| 114 | Calendario para sugerir fecha | `POST /appointments/{id}/reschedule` |
| 115 | Botón WhatsApp del cliente | action=7 → `wa.me/{phone}` |
| 116 | Etiqueta "Anticipo Pagado" | action=4 → `deposit_paid=true` |
| 117 | Marcar "Trabajo terminado" | action=5 → `status=completed` |
| 118 | Cancelar cita aprobada | action=6 → `status=cancelled` |
| 119 | Vista calendario completo | `GET /calendar/admin` |
| 120 | Puntos gastados por día | `AdminDayInfo.points_used` / `points_free` |
| 121 | Bloquear día manual | `POST /calendar/blocks` |
| 122 | Agregar cita a mano | `POST /appointments/manual` |
| 123 | Cita manual resta puntos | Status APPROVED por default |
| 124 | Buscador por nombre | `?search=` |
| 125 | Descargar Excel | `GET /appointments/export/xlsx` |

## 126-135 · Galería y Contenido (Admin)

| # | Requerimiento | Implementación |
|---|---|---|
| 126 | Subir nuevas fotos | `POST /gallery/upload` |
| 127 | Marcar estilo/tamaño/zona | Form fields en upload |
| 128 | Subir varias a la vez | `files: List[UploadFile]` |
| 129 | Botón eliminar | `DELETE /gallery/{id}` (soft) |
| 130 | Corregir estilo/tamaño | `PUT /gallery/{id}` |
| 131 | Marcar como "Favorita" | `is_featured=true` |
| 132 | FastAPI guarda y anota ubicación | `image_url` en MySQL |
| 133 | Versión ligera auto | `generate_thumbnail()` → WebP |
| 134 | Editar biografía | `PUT /settings` `bio` |
| 135 | Cambiar links RRSS | `instagram_url`, `facebook_url`, etc. |

## 136-140 · Configuraciones y Usuarios

| # | Requerimiento | Implementación |
|---|---|---|
| 136 | Crear nuevos usuarios | `POST /auth/users` |
| 137 | Admin completo o solo vista | `UserRole.ADMIN` / `VIEWER` |
| 138 | Configurar puntos diarios | `daily_energy_points` |
| 139 | Cambiar precios por tamaño | `size_prices` JSON |
| 140 | Toggle anticipos obligatorios | `require_deposit` |

## 141-150 · Avisos Automáticos y Pagos

| # | Requerimiento | Implementación |
|---|---|---|
| 141 | Correo al aprobar cita | template `quote_approved` |
| 142 | Link de anticipo en correo | `deposit_link` en template |
| 143 | Correo al admin cada solicitud | template `admin_new_quote` |
| 144 | Recordatorio 24h antes | `scheduler.py` `send_24h_reminders()` |
| 145 | Consejos (dormir, comer) | template `reminder_24h` |
| 146 | Stripe/MercadoPago webhook | `POST /webhooks/stripe` |
| 147 | Cita → "Confirmada" automática | `AppointmentStatus.CONFIRMED` en webhook |
| 148 | Comprobante al cliente | Checkout success URL |
| 149 | Cuidados post-tatuaje | `scheduler.py` `send_aftercare_emails()` |
| 150 | Link a Google Maps review | `review_link` en template `aftercare` |

---

## Resumen por módulo

- **Auth (96-98, 103-105, 136-137):** `app/api/endpoints/auth.py`
- **Galería (16-17, 26-45, 126-133):** `app/api/endpoints/gallery.py`
- **Cotizador/Citas (46-75, 88-95, 106-125, 141-150):** `app/api/endpoints/appointments.py`
- **Calendario (76-95, 119-123):** `app/api/endpoints/calendar.py` + `app/services/calendar_service.py`
- **Uploads (57-61):** `app/api/endpoints/uploads.py` + `app/services/images.py`
- **Settings (74, 134-140):** `app/api/endpoints/settings.py`
- **Artistas (23-24):** `app/api/endpoints/artists.py`
- **Dashboard (99-101):** `app/api/endpoints/dashboard.py`
- **Webhooks (146-147):** `app/api/endpoints/webhooks.py`
- **Scheduler (144, 149):** `app/services/scheduler.py`

## Frontend (wireframe blanco)

- **Navbar/layout/footer (1-10):** `index.html` + `navbar.js` + `main.css`
- **Explorador corporal (11-25):** `bodyExplorer.js` (SVG frontal/trasera con 15 zonas)
- **Galería (26-45):** `gallery.js` (filtros + lightbox + swipe + ordenamiento)
- **Cotizador (46-75):** `quote.js` (validación + precio en vivo + uploads)
- **Calendario (76-95):** `calendar.js` (verde/amarillo/rojo + turnos)
- **Panel admin (96-140):** `admin.html` + `admin.js` + `admin.css`

---

**Total: 150/150 ✅**
