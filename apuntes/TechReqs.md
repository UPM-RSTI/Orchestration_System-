# T5.6 — Gaps pendientes de **Diseño/Implementación** en Frontend# T5.6 — Gaps pendientes de **Diseño/Implementación 🟥 **Pendiente (diseño e implementación)**
> - 🟧 **Pendiente (solo diseño / definición AC)**  
> - 🟨 **Implementado parcialmente (falta integrar backend / cubrir estados)**  
> - 🟦 **En observación (depende de backend/arquitectura)**

---

## 1) Gaps explícitos del documento

### 1.1. Resultados / Dashboards de simulación
- 🟨 **Integración real con backend en dashboards de resultados**: Actualmente los resultados visualizados están mockeados; falta cablear a APIs reales y cubrir estados *loading/empty/error* en las vistas de métricas y outcomes.

### 1.2. Exportación y reporting
- 🟥 **Vista de reporte (post‑export)**: “Falta mostrar report”. Diseñar e implementar un **Report Viewer** (descarga, previsualización, paginación, filtro, compartir) y los **controles de exportación** (formatos, progreso, errores).

### 1.3. Mitigaciones / COAs / Playbooks
- 🟥 **Sección de contramedidas**: “Dejar hueco para mostrar contramedidas” tras la ejecución/simulación, con lista priorizada, explicación y enlaces a acciones.
- 🟥 **Lista de *Course of Action* (CoA) y ubicación en UI**: “¿Dónde? Debajo de contramedidas”. Diseñar la sección bajo el panel de contramedidas con ranking, criterios y trade‑offs.
- 🟥 **Visualización de playbooks de mitigación** vinculados a vulnerabilidades explotadas (cruce TTPs↔playbooks): definir tabla/tarjetas, filtros y deep‑link desde resultados/amenazas.

### 1.4. Escalabilidad / Resiliencia (indicadores de UI)
- 🟧 **Indicadores de escalado horizontal (UX + AC)**: Falta criterio de aceptación en 023_TR_2.2; definir **qué** y **dónde** mostrar (p. ej., badge de carga, throughput, colas, degradación de UI).
- 🟧 **Indicadores de operación en degradado/ataque**: Falta criterio de aceptación en 025_TR_2.2; definir iconografía, banner de “degradado”, componentes no disponibles y recomendaciones de operador.

### 1.5. Logging / Trazabilidad / AAR
- 🟦 **Vistas adicionales de logging según madure el backend**: Se contempla ampliar vistas de After‑Action Review (AAR) cuando el backend esté disponible. Mantener diseño extensible (filtros, replay, correlación).

### 1.6. Continuidad / Recuperación
- 🟦 **Reanudación tras fallo y persistencia**: Preparar UI para **recovery/resume** (restituir estado de simulación, avisos de consistencia), condicionado a persistencia de BBDD.

### 1.7. Calidad/validación de datos (data quality)
- 🟥 **Indicadores de validación y calidad de datos**: El frontend debe mostrar el **estado de validación**; diseñar badges/labels por entidad, resumen de errores por pantalla y panel de detalles (esquemas/reglas incumplidas).

### 1.8. Importación y edición de entidades/CoA
- 🟥 **UI para CoA importados con campos editables**: listado/tabla editable, control de versiones, validación inline y envío de cambios sin reimportar.

> **Nota**: En trazabilidad de resultados se indica que la parte de Front ya está implementada; queda a la espera del backend.

---

## 2) Backlog de tareas FrontEnd (propuestas)

> Ordenado por prioridad (P0: crítico, P1: alto, P2: medio). Cada item incluye entregables de diseño (DX) y desarrollo (DEV).

### P0 (críticos para valor de usuario)
- **Report Viewer + exportación**  
  - DX: arquitectura de navegación (modal/página), estados (generando/listo/error), plantillas de reporte, accesibilidad.  
  - DEV: endpoints de export + stream/descarga, previsualización (PDF/HTML), toasts, auditoría de export.
- **Contramedidas**  
  - DX: lista priorizada con racional, filtros y “add to plan”.  
  - DEV: componente de lista, sort, paginación, deep‑link a entidades afectadas.
- **COA debajo de contramedidas**  
  - DX: layout maestro‑detalle bajo contramedidas; comparar y seleccionar COA.  
  - DEV: render ranking/trade‑offs, selección múltiple, persistencia.
- **Integración real de dashboards**  
  - DX: estados de carga/empty/error + tooltips explicativos.  
  - DEV: wiring a APIs, normalización de series, caching y reintentos.

### P1 (alto)
- **Validación y calidad de datos**  
  - DX: sistema de “badges” (OK, warning, error), panel de validación, accesos directos desde tablas/grafos.  
  - DEV: store de estados por entidad, agregados por pantalla, enlaces a reglas.
- **Playbooks de mitigación**  
  - DX: vista de playbooks recomendados por vulnerabilidad (tabla/tarjetas), pasos y prerequisitos.  
  - DEV: integración con servicio de knowledge, enlaces desde TTPs.
- **CoA importados editables**  
  - DX: tabla editable, validación inline, estados de sincronización.  
  - DEV: patch parcial, control de conflictos, auditoría.

### P2 (medio)
- **Indicadores de escalabilidad**  
  - DX: definir AC + diseño de indicadores (carga, latencia percibida, colas).  
  - DEV: HUD no intrusivo + métricas en “Pipeline Execution”.
- **Indicadores de operación degradada**  
  - DX: definir AC + banners, bloqueos suaves, fallback de componentes.  
  - DEV: feature flags y toggles de degradado.
- **AAR/Logs — extensiones**  
  - DX: plantillas de vistas avanzadas (correlación, replay, timeline).  
  - DEV: buscador, filtros compuestos, export logs.
- **Reanudación post‑fallo**  
  - DX: notificación y comparativa de estados.  
  - DEV: restauración de contexto de simulación y consistencia visual.

---

## 3) Cambios sugeridos en la IA de la información (navegación/UX)
- **Zona de resultados** con pestañas: *Métricas*, *Contramedidas*, *COA*, *Playbooks*, *Reporte*; flujo natural post‑simulación.  
- **Badges de validación** visibles en: grafos CKT, tablas de entidades y formularios.  
- **HUD de estado de sistema** en la cabecera: carga/latencia/escalado y modo degradado.

---

## 4) Dependencias y riesgos
- **Backend real de simulación/analytics**: condiciona dashboards, contramedidas, COAs y playbooks (hoy algunos datos son mock).  
- **Persistencia y trazabilidad**: la UI debe soportar *resume* y enlaces de trazabilidad ya contemplados.  
- **Criterios de aceptación faltantes** (023/025): bloquear diseño hasta acordar métricas/umbrales/estados.

---

## 5) Checklist de entrega por item (Definition of Done)
- [ ] **Report Viewer + export** operativo con previsualización, descarga, errores gestionados y pruebas de accesibilidad.  
- [ ] **Contramedidas**: lista priorizada con filtros, deep‑link a entidades y explicación de priorización.  
- [ ] **COA**: sección debajo de contramedidas con ranking y comparación básica.  
- [ ] **Dashboards** conectados a backend real con estados vacíos/errores y tests de integración.  
- [ ] **Badges de validación** por entidad y panel de detalle de errores/reglas.  
- [ ] **Playbooks**: vista recomendada por vulnerabilidad/TTPs, con pasos y prerequisitos.  
- [ ] **Indicadores de escalado** (AC definidos) visibles en Pipeline/estado de sistema.  
- [ ] **Modo degradado** (AC definidos) con banner y bloqueos suaves.  
- [ ] **Logs/AAR**: vista extensible para correlación y replay (según backend).  
- [ ] **Edición de CoA importados** con validación inline y control de conflictos.

---

## 6) Decisiones pendientes para cerrar diseño
1. **Criterios de aceptación concretos** para 023_TR_2.2 (indicadores de escalabilidad) y 025_TR_2.2 (resiliencia en UI).  
2. **Formatos de export/report** soportados (PDF/HTML/CSV) y alcance del Report Viewer.  
3. **Modelo de priorización** de contramedidas/COA (qué métricas se exponen al usuario).  
4. **Persistencia de estado de simulación** para *resume* y qué elementos restaurar visualmente.

---

## 7) Anexo — Requisitos del documento que originan los gaps
- 007_FR_2.2: Resultados mockeados.  
- 011_FR_2.2: Falta mostrar report.  
- 019_FR_2.2: Dejar hueco para mostrar contramedidas.  
- 020_FR_2.2: Ubicar COAs debajo de contramedidas.  
- 023_TR_2.2: Criterios de aceptación pendientes.  
- 025_TR_2.2: Criterios de aceptación pendientes.  
- 027_NFR_2.2: Posibles vistas adicionales de logs según backend.  
- 029_NFR_2.2: Reanudación condicionada a persistencia.  
- 030_TR_2.2: El Front debe indicar estado de validación/calidad de datos.  
- 032_TR_2.2 / 020_FR_3.1: La UI debe mostrar CoA importados con campos editables.
**Fecha:** 24/03/2026  
**Ámbito:** Solo items del FrontEnd derivados del documento `T5.6 Front Requirements.xlsx`.