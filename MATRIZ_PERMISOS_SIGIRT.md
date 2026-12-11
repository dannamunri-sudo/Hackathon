# Matriz de Permisos — SIGIRT
**Sistema de Gestión de Inventarios y Recursos de Formación · SENA**
Versión 1.0 · Diciembre 2026

---

## 1. Roles del sistema

| Rol | Descripción |
|---|---|
| **Administrador** | Control total. Único rol que puede eliminar elementos y gestionar usuarios. |
| **Encargado Inventario** | Gestiona el stock: registra ingresos, edita elementos y consulta historial. |
| **Encargado Acopio** | Opera préstamos y devoluciones desde el centro de acopio. |
| **Instructor** | Consulta el inventario y registra salidas para actividades de formación. |

---

## 2. Acceso a secciones del dashboard

| Sección | Administrador | Enc. Inventario | Enc. Acopio | Instructor |
|---|:---:|:---:|:---:|:---:|
| Dashboard (inicio) | ✅ | ✅ | ✅ | ✅ |
| Inventario (consulta) | ✅ | ✅ | ❌ | ✅ |
| Ingresos | ✅ | ✅ | ❌ | ❌ |
| Salidas | ✅ | ✅ | ❌ | ✅ |
| Préstamos | ✅ | ❌ | ✅ | ❌ |
| Devoluciones | ✅ | ❌ | ✅ | ❌ |
| Historial | ✅ | ✅ | ✅ | ✅ |
| Reportes | ✅ | ❌ | ❌ | ❌ |
| Usuarios | ✅ | ❌ | ❌ | ❌ |

---

## 3. Permisos sobre inventario (elementos)

| Acción | Administrador | Enc. Inventario | Enc. Acopio | Instructor |
|---|:---:|:---:|:---:|:---:|
| Ver listado de elementos | ✅ | ✅ | ❌ | ✅ |
| Ver detalle de un elemento | ✅ | ✅ | ❌ | ✅ |
| Crear elemento nuevo | ✅ | ✅ | ❌ | ❌ |
| Editar elemento (nombre, categoría, estado, ubicación, ID serie, ID dispositivo) | ✅ | ✅ | ❌ | ❌ |
| Editar ID de equipo | ✅ *(único)* | ❌ | ❌ | ❌ |
| Eliminar elemento | ✅ *(único)* | ❌ | ❌ | ❌ |

---

## 4. Permisos sobre movimientos

| Acción | Administrador | Enc. Inventario | Enc. Acopio | Instructor |
|---|:---:|:---:|:---:|:---:|
| Consultar historial de movimientos | ✅ | ✅ | ✅ | ✅ |
| Registrar ingreso (nueva unidad) | ✅ | ✅ | ❌ | ❌ |
| Registrar salida (baja de unidad) | ✅ | ✅ | ❌ | ✅ |
| Registrar préstamo | ✅ | ❌ | ✅ | ❌ |
| Registrar devolución | ✅ | ❌ | ✅ | ❌ |

---

## 5. Permisos sobre préstamos

| Acción | Administrador | Enc. Inventario | Enc. Acopio | Instructor |
|---|:---:|:---:|:---:|:---:|
| Ver préstamos pendientes | ✅ | ❌ | ✅ | ❌ |
| Crear préstamo | ✅ | ❌ | ✅ | ❌ |
| Registrar devolución | ✅ | ❌ | ✅ | ❌ |

---

## 6. Permisos sobre usuarios

| Acción | Administrador | Enc. Inventario | Enc. Acopio | Instructor |
|---|:---:|:---:|:---:|:---:|
| Ver listado de usuarios | ✅ | ❌ | ❌ | ❌ |
| Crear usuario | ✅ | ❌ | ❌ | ❌ |
| Editar usuario (nombre, usuario, rol) | ✅ | ❌ | ❌ | ❌ |
| Activar / desactivar usuario | ✅ | ❌ | ❌ | ❌ |

---

## 7. Permisos sobre reportes

| Acción | Administrador | Enc. Inventario | Enc. Acopio | Instructor |
|---|:---:|:---:|:---:|:---:|
| Generar reporte de existencias | ✅ | ❌ | ❌ | ❌ |
| Generar reporte de movimientos | ✅ | ❌ | ❌ | ❌ |
| Generar reporte de consumos | ✅ | ❌ | ❌ | ❌ |
| Generar reporte de préstamos | ✅ | ❌ | ❌ | ❌ |
| Descargar CSV | ✅ | ❌ | ❌ | ❌ |

---

## 8. Permisos sobre autenticación

| Acción | Todos los roles |
|---|:---:|
| Iniciar sesión (`POST /api/auth/login`) | ✅ |
| Cerrar sesión (`POST /api/auth/logout`) | ✅ |
| Consultar perfil propio (`GET /api/auth/me`) | ✅ |
| Cambiar contraseña propia | ❌ *(pendiente de implementar)* |

---

## 9. Matriz de endpoints API

| Endpoint | Método | Administrador | Enc. Inventario | Enc. Acopio | Instructor | Sin sesión |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| `/api/auth/login` | POST | ✅ | ✅ | ✅ | ✅ | ✅ |
| `/api/auth/logout` | POST | ✅ | ✅ | ✅ | ✅ | ✅ |
| `/api/auth/me` | GET | ✅ | ✅ | ✅ | ✅ | 🔒 401 |
| `/api/elementos` | GET | ✅ | ✅ | ✅ | ✅ | 🔒 401 |
| `/api/elementos/:id` | GET | ✅ | ✅ | ✅ | ✅ | 🔒 401 |
| `/api/elementos` | POST | ✅ | ✅ | 🚫 403 | 🚫 403 | 🔒 401 |
| `/api/elementos/:id` | PUT | ✅ | ✅ | 🚫 403 | 🚫 403 | 🔒 401 |
| `/api/elementos/:id` | DELETE | ✅ | 🚫 403 | 🚫 403 | 🚫 403 | 🔒 401 |
| `/api/ingresos` | POST | ✅ | ✅ | 🚫 403 | 🚫 403 | 🔒 401 |
| `/api/salidas` | POST | ✅ | ✅ | 🚫 403 | ✅ | 🔒 401 |
| `/api/movimientos` | GET | ✅ | ✅ | ✅ | ✅ | 🔒 401 |
| `/api/prestamos` | GET | ✅ | ✅ | ✅ | ✅ | 🔒 401 |
| `/api/prestamos` | POST | ✅ | 🚫 403 | ✅ | 🚫 403 | 🔒 401 |
| `/api/devoluciones` | POST | ✅ | 🚫 403 | ✅ | 🚫 403 | 🔒 401 |
| `/api/usuarios` | GET | ✅ | 🚫 403 | 🚫 403 | 🚫 403 | 🔒 401 |
| `/api/usuarios` | POST | ✅ | 🚫 403 | 🚫 403 | 🚫 403 | 🔒 401 |
| `/api/usuarios/:id` | PUT | ✅ | 🚫 403 | 🚫 403 | 🚫 403 | 🔒 401 |

**Leyenda:** ✅ Permitido · 🚫 Denegado (HTTP 403) · 🔒 Sin autenticación (HTTP 401)

---

## 10. Reglas especiales de negocio

| Regla | Detalle |
|---|---|
| Bloqueo por intentos fallidos | Tras 5 intentos de login fallidos, la cuenta se bloquea 15 minutos. |
| Token JWT | Expira a las 8 horas. El cliente debe renovar la sesión volviendo a hacer login. |
| ID de equipo | Solo el Administrador puede modificar el `id_equipo` de un elemento existente. |
| Estado del elemento en préstamo | Al prestarse, el elemento pasa a `Prestado` y no puede prestarse ni darse de baja hasta su devolución. |
| Devolución con novedad | Si el estado de devolución es `Dañado`, el elemento pasa a `Mantenimiento`. Si es `Pérdida`, pasa a `Dado de baja`. |
| Eliminación de elementos | Solo el Administrador puede eliminar. No se puede eliminar un elemento con préstamo pendiente (control de integridad a implementar con FK en BD). |
| Contraseñas | Se almacenan hasheadas con bcrypt (Werkzeug). Nunca en texto plano en BD ni en logs. |

---

*Documento generado a partir del código fuente de SIGIRT v1.0.*
*Archivos de referencia: `app/models/usuario.py`, `app/api/decorators.py`, `app/api/elemento_routes.py`, `app/api/movimiento_routes.py`.*
