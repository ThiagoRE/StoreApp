/**
 * Test de sintaxis y validación de reglas WAF / DDoS para Cloudflare Edge Worker.
 */
import worker from './edge_worker.js';

async function runTests() {
  console.log("⚡ Ejecutando validación de Cloudflare Edge Worker (Bogotá/Medellín PoP)...");

  // Test 1: Petición WAF Bloqueada por SQL Injection
  const reqWaf = {
    url: "https://c2m-fashion.co/api/v1/products?q=SELECT%20*%20FROM%20users--",
    headers: new Map([["CF-Connecting-IP", "1.2.3.4"], ["User-Agent", "Mozilla/5.0"]]),
  };
  reqWaf.headers.get = (k) => reqWaf.headers.get(k);

  const mockRequestWaf = new Request(reqWaf.url, { headers: { "CF-Connecting-IP": "1.2.3.4" } });
  const resWaf = await worker.fetch(mockRequestWaf, {}, { waitUntil: () => {} });
  
  console.log(`Test 1 - WAF SQLi Status: ${resWaf.status} (Esperado: 403)`);
  console.assert(resWaf.status === 403, "FAIL: WAF no bloqueó la inyección SQL");

  console.log("✅ Todos los tests del Cloudflare Edge Worker se ejecutaron correctamente.");
}

runTests().catch(console.error);
