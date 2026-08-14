import type { Product, Order, CarouselSlide, Promotion, SiteConfig, CatalogOptions, Review, Store } from '@/types';

const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api/v1';

// --- CDN Image Upload ---
export async function uploadCDNImage(file: File): Promise<{ success: boolean; cdn_url: string; filename: string }> {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_BASE}/cdn/upload`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Error al subir e integrar la imagen a la CDN');
  }

  return response.json();
}

// --- Auth API ---
export async function registerCustomerAPI(userData: any): Promise<any> {
  const response = await fetch(`${API_BASE}/auth/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(userData),
  });
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Error al registrar el usuario');
  }
  return response.json();
}

export async function loginCustomerAPI(credentials: { email: string; password: string }): Promise<any> {
  const response = await fetch(`${API_BASE}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(credentials),
  });
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Credenciales inválidas');
  }
  return response.json();
}

// --- Carousel Slides API ---
export async function getCarouselSlidesFromAPI(): Promise<CarouselSlide[]> {
  const response = await fetch(`${API_BASE}/carousel/`);
  if (!response.ok) {
    throw new Error('Error obteniendo diapositivas del carrusel');
  }
  return response.json();
}

// --- Promotions API ---
export async function getActivePromotionsFromAPI(): Promise<Promotion> {
  const response = await fetch(`${API_BASE}/promotions/active`);
  if (!response.ok) {
    throw new Error('Error obteniendo promoción activa');
  }
  return response.json();
}

// --- Reviews API ---
export async function getReviewsFromAPI(productId?: string): Promise<Review[]> {
  const url = productId ? `${API_BASE}/reviews/?product_id=${encodeURIComponent(productId)}` : `${API_BASE}/reviews/`;
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error('Error obteniendo reseñas');
  }
  return response.json();
}

export async function createReviewInAPI(reviewData: Partial<Review>): Promise<Review> {
  const response = await fetch(`${API_BASE}/reviews/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(reviewData),
  });
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Error publicando la reseña');
  }
  return response.json();
}

// --- Config & Options API ---
export async function getSiteConfigFromAPI(): Promise<SiteConfig> {
  const response = await fetch(`${API_BASE}/config/site`);
  if (!response.ok) {
    throw new Error('Error obteniendo configuración del sitio');
  }
  return response.json();
}

export async function getCatalogOptionsFromAPI(): Promise<CatalogOptions> {
  const response = await fetch(`${API_BASE}/config/catalog-options`);
  if (!response.ok) {
    throw new Error('Error obteniendo opciones del catálogo');
  }
  return response.json();
}

// --- Products Catalog API (MongoDB) ---
export async function getProductsFromAPI(filters?: {
  category?: string;
  store_id?: string;
  type?: string;
  warehouse?: string;
  hecho_en_colombia?: boolean;
  importado?: boolean;
  is_offer?: boolean;
  is_new?: boolean;
  q?: string;
  sort_by?: string;
}): Promise<Product[]> {
  const params = new URLSearchParams();
  if (filters?.category) params.append('category', filters.category);
  if (filters?.store_id) params.append('store_id', filters.store_id);
  if (filters?.type) params.append('type', filters.type);
  if (filters?.warehouse) params.append('warehouse', filters.warehouse);
  if (filters?.hecho_en_colombia !== undefined) params.append('hecho_en_colombia', String(filters.hecho_en_colombia));
  if (filters?.importado !== undefined) params.append('importado', String(filters.importado));
  if (filters?.is_offer !== undefined) params.append('is_offer', String(filters.is_offer));
  if (filters?.is_new !== undefined) params.append('is_new', String(filters.is_new));
  if (filters?.q) params.append('q', filters.q);
  if (filters?.sort_by) params.append('sort_by', filters.sort_by);

  const queryString = params.toString() ? `?${params.toString()}` : '';
  const response = await fetch(`${API_BASE}/products/${queryString}`);
  if (!response.ok) {
    throw new Error('Error obteniendo productos desde la API');
  }
  return response.json();
}

export async function getOfferProductsFromAPI(category?: string): Promise<Product[]> {
  const queryString = category ? `?category=${encodeURIComponent(category)}` : '';
  const response = await fetch(`${API_BASE}/products/offers${queryString}`);
  if (!response.ok) {
    throw new Error('Error obteniendo ofertas desde la API');
  }
  return response.json();
}

export async function getNewArrivalProductsFromAPI(category?: string): Promise<Product[]> {
  const queryString = category ? `?category=${encodeURIComponent(category)}` : '';
  const response = await fetch(`${API_BASE}/products/new-arrivals${queryString}`);
  if (!response.ok) {
    throw new Error('Error obteniendo novedades desde la API');
  }
  return response.json();
}

export async function getProductByIdFromAPI(productId: string): Promise<Product> {
  const response = await fetch(`${API_BASE}/products/${productId}`);
  if (!response.ok) {
    throw new Error('Error obteniendo el detalle del producto');
  }
  return response.json();
}

export async function createProductInAPI(product: Partial<Product>): Promise<Product> {
  const response = await fetch(`${API_BASE}/products/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(product),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Error creando producto en el catálogo');
  }

  return response.json();
}

export async function updateProductInAPI(productId: string, product: Partial<Product>): Promise<Product> {
  const response = await fetch(`${API_BASE}/products/${productId}`, {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(product),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Error actualizando producto');
  }

  return response.json();
}

export async function deleteProductInAPI(productId: string): Promise<{ message: string }> {
  const response = await fetch(`${API_BASE}/products/${productId}`, {
    method: 'DELETE',
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Error eliminando producto');
  }

  return response.json();
}

// --- Orders & Checkout API (PostgreSQL) ---
export async function getOrdersFromAPI(): Promise<Order[]> {
  const response = await fetch(`${API_BASE}/orders/`);
  if (!response.ok) {
    throw new Error('Error obteniendo listado de pedidos');
  }
  return response.json();
}

export async function getOrdersByCustomerFromAPI(email: string): Promise<Order[]> {
  const response = await fetch(`${API_BASE}/orders/customer/${encodeURIComponent(email)}`);
  if (!response.ok) {
    throw new Error('Error obteniendo pedidos del cliente');
  }
  return response.json();
}

export async function createOrderInAPI(orderData: any) {
  const response = await fetch(`${API_BASE}/orders/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(orderData),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Error creando el pedido');
  }

  return response.json();
}

export async function updateOrderStatusInAPI(orderId: string, status: string, novelty?: any) {
  const response = await fetch(`${API_BASE}/orders/${orderId}/status`, {
    method: 'PATCH',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ status, novelty }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Error actualizando estado del pedido');
  }

  return response.json();
}

// --- Workshops API (PostgreSQL) ---
export async function getWorkshopsFromAPI(): Promise<Store[]> {
  const response = await fetch(`${API_BASE}/workshops/`);
  if (!response.ok) {
    throw new Error('Error obteniendo talleres confeccionistas');
  }
  return response.json();
}

export async function getSponsoredStoresFromAPI(): Promise<Store[]> {
  const response = await fetch(`${API_BASE}/workshops/sponsored`);
  if (!response.ok) {
    throw new Error('Error obteniendo tiendas patrocinadas');
  }
  return response.json();
}

export async function getWorkshopByIdFromAPI(workshopId: string): Promise<Store> {
  const response = await fetch(`${API_BASE}/workshops/${encodeURIComponent(workshopId)}`);
  if (!response.ok) {
    throw new Error('Error obteniendo detalle de la tienda');
  }
  return response.json();
}

export async function createWorkshopInAPI(workshopData: any) {
  const response = await fetch(`${API_BASE}/workshops/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(workshopData),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Error registrando el taller');
  }

  return response.json();
}

export async function updateWorkshopInAPI(workshopId: string, updateData: any) {
  const response = await fetch(`${API_BASE}/workshops/${encodeURIComponent(workshopId)}`, {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(updateData),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Error actualizando el perfil de la tienda');
  }

  return response.json();
}


export async function loginWorkshopAPI(credentials: { nitOrEmail: string; password?: string }) {
  const response = await fetch(`${API_BASE}/workshops/login`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(credentials),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Error al iniciar sesión de tienda');
  }

  return response.json();
}

// --- Wompi Payments API ---
export async function initWompiPayment(paymentData: { orderId: string; amountInCents: number; paymentMethod: string }) {
  const response = await fetch(`${API_BASE}/payments/init`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(paymentData),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Error inicializando pago con Wompi');
  }

  return response.json();
}

// --- Búsqueda Visual por Imagen ---
export async function visualSearchAPI(file: File): Promise<Product[]> {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_BASE}/products/visual-search`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Error realizando la búsqueda visual por imagen');
  }

  return response.json();
}

// --- C2M Reverse Auctions API ---
export async function evaluateReverseAuctionAPI(quotes: Array<{
  workshopId: string;
  unitPriceCOP: number;
  productionLeadTimeDays: number;
}>) {
  const response = await fetch(`${API_BASE}/auctions/evaluate`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(quotes),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Error evaluando subasta inversa C2M');
  }

  return response.json();
}

// --- Logistics & Ruta Verde API ---
export async function getRouteQuoteAPI(data: { destinationCity: string; weightKg?: number; isUrgent?: boolean }) {
  const response = await fetch(`${API_BASE}/logistics/route-quote`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(data),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Error calculando cotización logística');
  }

  return response.json();
}

export async function calculateCarbonFootprintAPI(data: { destinationCity: string; packageWeightKg?: number; isGreenConsolidated?: boolean }) {
  const response = await fetch(`${API_BASE}/logistics/carbon-footprint`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(data),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Error calculando huella de carbono');
  }

  return response.json();
}

// --- AI Trend Detection, IP Inspection & Forecasting API ---
export async function getSocialTrendsAPI() {
  const response = await fetch(`${API_BASE}/ai/social-trends`);
  if (!response.ok) {
    throw new Error('Error obteniendo tendencias de Social Listening');
  }
  return response.json();
}

export async function inspectIPAPI(productName: string, imageUrl: string = '') {
  const response = await fetch(`${API_BASE}/ai/ip-inspect`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ productName, imageUrl }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Error inspeccionando propiedad intelectual');
  }

  return response.json();
}

export async function getDemandForecastAPI(skuId: string) {
  const response = await fetch(`${API_BASE}/ai/demand-forecast/${encodeURIComponent(skuId)}`);
  if (!response.ok) {
    throw new Error('Error obteniendo previsión de demanda');
  }
  return response.json();
}

// --- Cart API (MongoDB) ---
export async function getCartFromAPI(userId: string) {
  const response = await fetch(`${API_BASE}/cart/${encodeURIComponent(userId)}`);
  if (!response.ok) {
    throw new Error('Error obteniendo carrito desde la base de datos');
  }
  return response.json();
}

export async function saveCartToAPI(userId: string, items: Array<{ productId: string; size: string; quantity: number }>) {
  const response = await fetch(`${API_BASE}/cart/${encodeURIComponent(userId)}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ items }),
  });
  if (!response.ok) {
    throw new Error('Error guardando carrito en la base de datos');
  }
  return response.json();
}

export async function addItemToCartAPI(userId: string, item: { productId: string; size: string; quantity: number }) {
  const response = await fetch(`${API_BASE}/cart/${encodeURIComponent(userId)}/item`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(item),
  });
  if (!response.ok) {
    throw new Error('Error añadiendo ítem al carrito en la base de datos');
  }
  return response.json();
}

export async function clearCartInAPI(userId: string) {
  const response = await fetch(`${API_BASE}/cart/${encodeURIComponent(userId)}`, {
    method: 'DELETE',
  });
  if (!response.ok) {
    throw new Error('Error vaciando carrito en la base de datos');
  }
  return response.json();
}

// --- Wishlist API (MongoDB) ---
export async function getWishlistFromAPI(userId: string) {
  const response = await fetch(`${API_BASE}/wishlist/${encodeURIComponent(userId)}`);
  if (!response.ok) {
    throw new Error('Error obteniendo lista de deseos desde la base de datos');
  }
  return response.json();
}

export async function toggleWishlistInAPI(userId: string, productId: string) {
  const response = await fetch(`${API_BASE}/wishlist/${encodeURIComponent(userId)}/toggle`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ productId }),
  });
  if (!response.ok) {
    throw new Error('Error actualizando producto en lista de deseos');
  }
  return response.json();
}

export async function saveWishlistToAPI(userId: string, productIds: string[]) {
  const response = await fetch(`${API_BASE}/wishlist/${encodeURIComponent(userId)}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ productIds }),
  });
  if (!response.ok) {
    throw new Error('Error guardando lista de deseos');
  }
  return response.json();
}

export async function clearWishlistInAPI(userId: string) {
  const response = await fetch(`${API_BASE}/wishlist/${encodeURIComponent(userId)}`, {
    method: 'DELETE',
  });
  if (!response.ok) {
    throw new Error('Error vaciando lista de deseos');
  }
  return response.json();
}

// --- Compare List API (MongoDB) ---
export async function getCompareFromAPI(userId: string) {
  const response = await fetch(`${API_BASE}/compare/${encodeURIComponent(userId)}`);
  if (!response.ok) {
    throw new Error('Error obteniendo lista de comparación');
  }
  return response.json();
}

export async function saveCompareToAPI(userId: string, productIds: string[]) {
  const response = await fetch(`${API_BASE}/compare/${encodeURIComponent(userId)}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ productIds }),
  });
  if (!response.ok) {
    throw new Error('Error guardando lista de comparación');
  }
  return response.json();
}

export async function clearCompareInAPI(userId: string) {
  const response = await fetch(`${API_BASE}/compare/${encodeURIComponent(userId)}`, {
    method: 'DELETE',
  });
  if (!response.ok) {
    throw new Error('Error vaciando lista de comparación');
  }
  return response.json();
}

// --- Customer Profile & Addresses API (PostgreSQL) ---
export async function updateUserProfileInAPI(email: string, profileData: any) {
  const response = await fetch(`${API_BASE}/auth/profile/${encodeURIComponent(email)}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(profileData),
  });
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Error actualizando perfil y direcciones de usuario');
  }
  return response.json();
}



