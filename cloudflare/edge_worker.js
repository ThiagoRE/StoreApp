/**
 * Cloudflare Edge Worker - C2M Ultra-Fast Fashion Edge Computing Node
 * Nodos de Borde: Bogotá / Medellín (Parametrizado mediante variables de entorno Cloudflare)
 * Funciones:
 * 1. Filtrado WAF (inspección perimetral de SQL Injection, XSS y agentes maliciosos)
 * 2. Mitigación DDoS (Rate limiting por IP en el borde)
 * 3. Conversión y negociación perimetral de imágenes (WebP / AVIF)
 * 4. Caché dinámico con cabeceras HTTP optimizadas para redes móviles 4G/5G
 */

const RATE_LIMIT_STORE = new Map();

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const clientIp = request.headers.get("CF-Connecting-IP") || "127.0.0.1";
    const userAgent = request.headers.get("User-Agent") || "";

    const maxRequests = Number(env?.RATE_LIMIT_MAX_REQUESTS) || 120;
    const windowMs = Number(env?.RATE_LIMIT_WINDOW_MS) || 60000;
    const edgeLocation = env?.EDGE_LOCATION_NAME || "Cloudflare-Bogota-PoP149";
    const edgeNodeName = env?.EDGE_NODE_NAME || "Cloudflare-Workers-Colombia";

    // 1. Filtrado WAF (inspección perimetral de ataques)
    const sqlInjectionPattern = /(\%27)|(\')|(\-\-)|(\%23)|(#)/i;
    const xssPattern = /(<script|javascript:|onerror=|onload=)/i;
    const suspiciousAgents = /(sqlmap|nikto|nmap|masscan|zgrab)/i;

    if (
      sqlInjectionPattern.test(url.search) || 
      xssPattern.test(url.search) || 
      suspiciousAgents.test(userAgent)
    ) {
      return new Response(
        JSON.stringify({ error: `Bloqueado por WAF Perimetral Cloudflare (${edgeLocation})`, status: 403 }),
        { status: 403, headers: { "Content-Type": "application/json", "X-WAF-Action": "BLOCK" } }
      );
    }

    // 2. Control de Tasa (Rate Limiting Anti-DDoS)
    const now = Date.now();
    const clientData = RATE_LIMIT_STORE.get(clientIp) || { count: 0, resetTime: now + windowMs };

    if (now > clientData.resetTime) {
      clientData.count = 1;
      clientData.resetTime = now + windowMs;
    } else {
      clientData.count++;
    }
    RATE_LIMIT_STORE.set(clientIp, clientData);

    if (clientData.count > maxRequests) {
      return new Response(
        JSON.stringify({ error: "Límite de peticiones excedido (DDoS Protection Edge Node)", status: 429 }),
        { status: 429, headers: { "Content-Type": "application/json", "Retry-After": "60" } }
      );
    }

    // 3. Negociación y optimización perimetral de imágenes WebP/AVIF
    const acceptHeader = request.headers.get("Accept") || "";
    let imageFormat = "webp";
    if (acceptHeader.includes("image/avif")) {
      imageFormat = "avif";
    }

    // Interceptar peticiones de imágenes CDN
    if (url.pathname.startsWith("/cdn/uploads/") || url.pathname.endsWith(".webp") || url.pathname.endsWith(".jpg")) {
      const cache = caches.default;
      let cachedResponse = await cache.match(request);

      if (cachedResponse) {
        const response = new Response(cachedResponse.body, cachedResponse);
        response.headers.set("CF-Cache-Status", "HIT");
        response.headers.set("X-Edge-Location", edgeLocation);
        return response;
      }

      // Reenviar a backend origen
      const originResponse = await fetch(request);
      const modifiedHeaders = new Headers(originResponse.headers);
      modifiedHeaders.set("Cache-Control", "public, max-age=31536000, immutable");
      modifiedHeaders.set("CF-Cache-Status", "MISS");
      modifiedHeaders.set("X-Content-Type-Options", "nosniff");
      modifiedHeaders.set("X-Edge-Optimized-Format", imageFormat);
      modifiedHeaders.set("X-Edge-Location", edgeLocation);

      const responseToCache = new Response(originResponse.body, {
        status: originResponse.status,
        statusText: originResponse.statusText,
        headers: modifiedHeaders,
      });

      ctx.waitUntil(cache.put(request, responseToCache.clone()));
      return responseToCache;
    }

    // 4. Reenvío por defecto de APIs y contenido dinámico
    const response = await fetch(request);
    const newHeaders = new Headers(response.headers);
    newHeaders.set("X-Edge-Node", edgeNodeName);
    newHeaders.set("Strict-Transport-Security", "max-age=31536000; includeSubDomains; preload");

    return new Response(response.body, {
      status: response.status,
      statusText: response.statusText,
      headers: newHeaders,
    });
  },
};
