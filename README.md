# Validación de Bug #33195 - CancelacionAutomaticaViajes

## 📋 Descripción

Suite de pruebas automatizada para validar el bug #33195 en GoApp:
- **Error**: Error interno al cancelar viajes automáticos por violación de llave primaria en CAMBIO_ESTADO_VIAJE
- **Endpoint**: `POST /api/v1/Viajes/CancelacionAutomaticaViajes`
- **API**: https://goappassignation-test.azurewebsites.net/swagger/index.html

## 🎯 Test Cases

| ID    | Descripción |
|-------|-------------|
| TC-001 | Cancelación automática con `fechaVencimiento` válida |
| TC-002 | Cancelación automática con `fechaVencimiento` null |
| TC-003 | Validar sin duplicados en tabla CAMBIO_ESTADO_VIAJE |

## 📂 Estructura

```
BugCancelarViajes/
├── FLUJO-VALIDACION.md          ← Especificación completa
├── qa-validate.py                ← Script ejecutable principal
├── package.json                  ← Dependencias Node.js
├── playwright.config.js          ← Configuración de Playwright
├── env                           ← Variables de entorno
├── playwright-tests/
│   └── bug-33195-cancelaviajes.spec.js
├── evidence-validacion/          ← Capturas de pantalla
├── test-results/                 ← Resultados JSON
├── playwright-report/            ← Reporte HTML
└── README.md                     ← Este archivo
```

## 🚀 Instalación

```bash
cd BugCancelarViajes
npm install
```

## 🧪 Ejecución

### Ejecutar todos los tests (opción recomendada)
```bash
python qa-validate.py
```

### Ejecutar solo Playwright
```bash
npm run validar
```

### Ver reporte HTML
```bash
npm run test:report
```

### Modo debug
```bash
npm run test:debug
```

## 📊 Flujo de Trabajo

1. **Accede a Swagger UI** → Navega al endpoint en el navegador
2. **Expande `/api/v1/Viajes/CancelacionAutomaticaViajes`** → Click en el endpoint
3. **Activa "Try it out"** → Habilita la sección de pruebas
4. **Rellena el payload:**
   ```json
   {
     "fechaVencimiento": "2026-06-23T18:38:40.775Z"
   }
   ```
   o `null`
5. **Ejecuta** → Captura Request y Response
6. **Valida:**
   - Status: 200/201 (sin 500)
   - Body: Sin "violación de llave primaria"
   - Base de datos: Sin duplicados

## ✅ Validaciones

✓ No debe haber violación de llave primaria  
✓ No debe haber duplicados en CAMBIO_ESTADO_VIAJE  
✓ Debe retornar 200 o 201  
✓ Debe procesar correctamente con null  

## 📸 Evidencias

Las capturas de pantalla se guardan automáticamente en `evidence-validacion/`:
- `TC-XXX-01-request-TIMESTAMP.png` → Request en Swagger
- `TC-XXX-02-response-TIMESTAMP.png` → Response capturada

## 📋 Resultados

Los resultados de las pruebas aparecen en:
- Consola (resumen rápido)
- `test-results/results.json` (datos detallados)
- `playwright-report/index.html` (reporte interactivo)

## 🔧 Configuración de Entorno

El archivo `env` contiene:
```
SWAGGER_URL=https://goappassignation-test.azurewebsites.net/swagger/index.html
API_BASE_URL=https://goappassignation-test.azurewebsites.net
ENDPOINT=/api/v1/Viajes/CancelacionAutomaticaViajes
BUG_ID=33195
PROJECT=GoApp
ORGANIZATION=navisafit
```

## 🐛 Notas sobre el Bug

- **Endpoint**: Sin autenticación requerida (`[AllowAnonymous]`)
- **Problema**: Violación de llave primaria al cancelar múltiples viajes
- **Tabla afectada**: CAMBIO_ESTADO_VIAJE
- **Síntoma**: Error 500 en lugar de 200/201

## 📞 Soporte

Para más detalles, consulta:
- [FLUJO-VALIDACION.md](FLUJO-VALIDACION.md) - Especificación completa
- [Swagger UI](https://goappassignation-test.azurewebsites.net/swagger/index.html) - Documentación API
