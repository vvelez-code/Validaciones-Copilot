# FLUJO DE VALIDACIÓN FUNCIONAL — BUG-33195 / CancelacionAutomaticaViajes

## Contexto

| Campo         | Valor |
|---------------|-------|
| Bug ID        | #33195 |
| Descripción   | Error interno al cancelar viajes automáticos por violación de llave primaria en CAMBIO_ESTADO_VIAJE |
| Endpoint      | `POST /api/v1/Viajes/CancelacionAutomaticaViajes` |
| Endpoint      | `PUT /api/v1/Viajes/CancelacionAutomaticaViajes` |
| Auth requerida| No — `[AllowAnonymous]` |
| Swagger UI    | https://goappassignation-test.azurewebsites.net/swagger/index.html |
| Organización  | navisafit |
| Proyecto      | GoApp |

---

## Test Cases del Plan

| ID        | Descripción | Observación |
|-----------|-------------|------------|
| TC-001    | Cancelación automática con fechaVencimiento válida | Validar que no haya violación de llave primaria |
| TC-002    | Cancelación automática con fechaVencimiento null | Debe procesar correctamente |
| TC-003    | Validar estado actualizado en tabla CAMBIO_ESTADO_VIAJE | Verificar que no haya duplicados |

---

## Estructura del Proyecto

```
validacion/
├── qa-validate.py              ← Script principal (único punto de entrada)
├── env                         ← Configuración: URLs, credenciales
├── playwright.config.js        ← Configuración de Playwright
├── package.json                ← Dependencias Node.js
├── playwright-tests/
│   └── bug-33195-cancelaviajes.spec.js  ← Suite de tests Playwright
├── evidence-validacion/        ← Screenshots capturados por Playwright
├── playwright-report/          ← Reporte HTML de Playwright
└── test-results/               ← Resultados de pruebas
```

---

## Estructura del Endpoint

### Request
```json
{
  "fechaVencimiento": "2026-06-23T18:38:40.775Z"
}
```

### Respuesta Esperada (Exitosa)
```
Status: 200 OK
Body: { "message": "Viajes cancelados automáticamente exitosamente" }
```

### Respuesta de Error (BUG)
```
Status: 500 Internal Server Error
Body: { "error": "Violación de llave primaria en CAMBIO_ESTADO_VIAJE" }
```

---

## Validación del Bug

### Punto Crítico
- **Problema**: La tabla CAMBIO_ESTADO_VIAJE tiene registros duplicados en la llave primaria al cancelar múltiples viajes automáticamente
- **Síntoma**: Error 500 con violación de restricción de integridad
- **Validación**: Capturar la respuesta del API y verificar que no ocurra el error

---

## Pasos de Ejecución

1. **Acceder a Swagger UI**
2. **Expandir endpoint `/api/v1/Viajes/CancelacionAutomaticaViajes`**
3. **Llenar payload con `fechaVencimiento`** (o null)
4. **Capturar Request y Response**
5. **Validar Status Code**
6. **Registrar evidencia en Screenshots**

---

## Notas

- El endpoint no requiere autenticación (AllowAnonymous)
- Se capturan evidencias desde Swagger UI (similar a forgotPassword)
- Los datos de prueba pueden ser null o una fecha válida ISO 8601
