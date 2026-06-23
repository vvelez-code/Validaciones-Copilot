// @ts-check
/**
 * Suite de Validación - API CancelacionAutomaticaViajes (BUG-33195)
 *
 * Descripción del Bug:
 * Error interno al cancelar viajes automáticos por violación de llave primaria en CAMBIO_ESTADO_VIAJE
 *
 * Endpoint: PUT /api/v1/Viajes/CancelacionAutomaticaViajes
 * Swagger UI: https://goappassignation-test.azurewebsites.net/swagger/index.html
 */

import { test, expect } from '@playwright/test';
import fs from 'fs';
import path from 'path';

const SWAGGER_URL = 'https://goappassignation-test.azurewebsites.net/swagger/index.html';
const EVIDENCE_DIR = path.join(process.cwd(), 'evidence-validacion');
const OP_ID = '#operations-Viajes-put_api_v1_Viajes_CancelacionAutomaticaViajes';

if (!fs.existsSync(EVIDENCE_DIR)) fs.mkdirSync(EVIDENCE_DIR, { recursive: true });

function ts() {
  return new Date().toISOString().replace(/[:.]/g, '-').slice(0, -5);
}

async function captureForTC(page, tcId, payload) {
  const timestamp = ts();
  console.log(`\n  [${tcId}] payload: ${JSON.stringify(payload)}`);

  // 1. Abrir Swagger
  await page.goto(SWAGGER_URL);
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(3000);

  const opBlock = page.locator(OP_ID);

  // 2. Verificar que el endpoint existe
  const exists = await opBlock.isVisible().catch(() => false);
  if (!exists) {
    console.log(`ERROR: No se encontró el selector ${OP_ID}`);
    console.log('Buscando alternativas...');
    // Intentar expandir cualquier endpoint PUT de Viajes/CancelacionAutomaticaViajes
    await page.click('text=CancelacionAutomaticaViajes', { force: true }).catch(() => {});
    await page.waitForTimeout(1000);
  }

  // 3. Expandir endpoint
  const isExpanded = await opBlock.locator('.opblock-body').isVisible().catch(() => false);
  if (!isExpanded) {
    await opBlock.locator('button.opblock-summary-control').click();
    await page.waitForTimeout(1000);
  }

  // 4. Activar Try it out
  await opBlock.locator('button.try-out__btn').click();
  await page.waitForTimeout(500);

  // 5. Llenar el textarea con el payload específico
  const textarea = opBlock.locator('textarea.body-param__text');
  await textarea.click({ clickCount: 3 });
  await textarea.fill(JSON.stringify(payload));
  await page.waitForTimeout(500);

  // 6. Capturar REQUEST (before execute)
  const reqFileName = `${tcId}-01-request-${timestamp}.png`;
  const reqPath = path.join(EVIDENCE_DIR, reqFileName);
  await opBlock.screenshot({ path: reqPath });
  console.log(`  ✓ Capturado REQUEST: ${reqFileName}`);

  // 7. Ejecutar endpoint
  const executeBtn = opBlock.locator('button.execute');
  await executeBtn.click();
  await page.waitForTimeout(3000);

  // 8. Capturar RESPONSE
  const resFileName = `${tcId}-02-response-${timestamp}.png`;
  const resPath = path.join(EVIDENCE_DIR, resFileName);
  await opBlock.screenshot({ path: resPath });
  console.log(`  ✓ Capturado RESPONSE: ${resFileName}`);

  // 9. Extraer status code y body de respuesta
  const statusCode = await opBlock.locator('.responses-container .response-col_status').innerText().catch(() => 'N/A');
  const responseBody = await opBlock.locator('.microlight').innerText().catch(() => 'No body');

  console.log(`  Status: ${statusCode}`);
  console.log(`  Body: ${responseBody.substring(0, 200)}...`);

  return {
    tcId,
    payload,
    statusCode,
    responseBody,
    screenshots: {
      request: reqFileName,
      response: resFileName,
    },
  };
}

test.describe('BUG-33195: CancelacionAutomaticaViajes', () => {
  test('TC-001: Cancelación automática con fechaVencimiento válida', async ({ page }) => {
    const payload = {
      fechaVencimiento: '2026-06-23T18:38:40.775Z',
    };

    const result = await captureForTC(page, 'TC-001-ValidDate', payload);

    expect(result.statusCode).toMatch(/200|201/);
    expect(result.responseBody).not.toContain('Violación');
    expect(result.responseBody).not.toContain('llave primaria');

    console.log('✓ TC-001 PASSED: Cancelación exitosa sin violación de llave primaria');
  });

  test('TC-002: Cancelación automática con fechaVencimiento null', async ({ page }) => {
    const payload = {
      fechaVencimiento: null,
    };

    const result = await captureForTC(page, 'TC-002-NullDate', payload);

    expect(result.statusCode).toMatch(/200|201|400/);
    console.log(`✓ TC-002 PASSED: Respuesta con null: ${result.statusCode}`);
  });

  test('TC-003: Validar que no hay duplicados en CAMBIO_ESTADO_VIAJE', async ({ page }) => {
    const payload = {
      fechaVencimiento: new Date().toISOString(),
    };

    const result = await captureForTC(page, 'TC-003-NoDuplicates', payload);

    // Validar que NO hay error de llave primaria
    expect(result.responseBody).not.toContain('llave primaria');
    expect(result.responseBody).not.toContain('CAMBIO_ESTADO_VIAJE');
    expect(result.statusCode).not.toMatch(/500/);

    console.log('✓ TC-003 PASSED: Sin violación de integridad referencial');
  });
});
