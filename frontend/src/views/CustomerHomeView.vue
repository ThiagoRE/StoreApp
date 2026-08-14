<template>
  <div class="min-h-[80vh] flex flex-col items-center px-4 pt-1 pb-6 space-y-[0.3cm]">
    <!-- Carrusel de imágenes (8cm x 3.5cm) -->
    <div 
      class="relative rounded-2xl overflow-hidden shadow-md group border border-zinc-200/80 bg-zinc-900 select-none max-w-full"
      style="width: 8cm; height: 3.5cm;"
    >
      <TransitionGroup name="fade">
        <div
          v-for="(slide, index) in carouselSlides"
          :key="slide.id"
          v-show="index === currentSlide"
          class="absolute inset-0 z-10"
        >
          <img 
            :src="slide.image" 
            :alt="slide.title"
            class="w-full h-full object-cover"
          />
          <div class="absolute inset-0 bg-gradient-to-t from-black/80 via-black/30 to-transparent" />
          <div class="absolute bottom-2 left-3 right-3 text-white flex flex-col justify-end">
            <span class="bg-rose-500 text-white text-[8px] font-black uppercase px-1.5 py-0.5 rounded-full w-fit mb-0.5">
              {{ slide.tag }}
            </span>
            <h4 class="text-xs font-black tracking-tight uppercase leading-tight drop-shadow-sm">
              {{ slide.title }}
            </h4>
            <p class="text-[9px] text-zinc-200 font-medium tracking-tight">
              {{ slide.subtitle }}
            </p>
          </div>
        </div>
      </TransitionGroup>

      <!-- Controles del carrusel -->
      <button 
        @click="prevSlide"
        class="absolute left-1.5 top-1/2 -translate-y-1/2 z-20 w-5 h-5 rounded-full bg-black/40 hover:bg-black/70 text-white flex items-center justify-center backdrop-blur-xs transition-all opacity-0 group-hover:opacity-100 cursor-pointer"
        aria-label="Anterior"
      >
        <ChevronLeft class="w-3 h-3" />
      </button>
      <button 
        @click="nextSlide"
        class="absolute right-1.5 top-1/2 -translate-y-1/2 z-20 w-5 h-5 rounded-full bg-black/40 hover:bg-black/70 text-white flex items-center justify-center backdrop-blur-xs transition-all opacity-0 group-hover:opacity-100 cursor-pointer"
        aria-label="Siguiente"
      >
        <ChevronRight class="w-3 h-3" />
      </button>

      <!-- Indicadores -->
      <div class="absolute top-2 right-2 z-20 flex gap-1">
        <button
          v-for="(_, idx) in carouselSlides"
          :key="idx"
          @click="currentSlide = idx"
          :class="['w-1.5 h-1.5 rounded-full transition-all cursor-pointer', idx === currentSlide ? 'bg-white w-3' : 'bg-white/50']"
          :aria-label="`Ir a diapositiva ${idx + 1}`"
        />
      </div>
    </div>

    <!-- Category Icons directly below image carousel -->
    <div class="w-full max-w-4xl overflow-x-auto py-0.5 no-scrollbar">
      <div class="flex items-center gap-1.5 sm:gap-2 px-2.5 py-1.5 bg-zinc-50 border border-zinc-100 rounded-xl shadow-2xs min-w-max justify-start md:justify-center">
        <button
          v-for="action in mainActions"
          :key="action.id"
          @click="onSelectCategory(action.id)"
          class="flex items-center gap-1.5 px-2 py-1 rounded-full bg-white border border-zinc-200/80 hover:border-zinc-300 hover:bg-zinc-50 hover:scale-105 active:scale-95 transition-all cursor-pointer shadow-2xs select-none"
        >
          <div :class="['w-4 h-4 rounded-full flex items-center justify-center text-white', action.color]">
            <component :is="action.icon" class="w-2.5 h-2.5" stroke-width="2" />
          </div>
          <span class="text-[9px] font-black uppercase tracking-tight text-zinc-850">
            {{ action.label }}
          </span>
        </button>
      </div>
    </div>

    <!-- Sponsored Stores Showcase (Tiendas Patrocinadas con Pago Activo) -->
    <div class="w-full max-w-4xl space-y-2 text-center flex flex-col items-center">
      <button 
        @click="showBrands = !showBrands"
        class="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-full bg-gradient-to-r from-amber-500/10 via-amber-400/20 to-amber-500/10 hover:from-amber-500/20 hover:to-amber-500/20 text-amber-950 transition-all text-[10px] font-black uppercase tracking-widest cursor-pointer select-none border border-amber-300/80 shadow-xs"
        :title="showBrands ? 'Ocultar tiendas patrocinadas' : 'Mostrar tiendas patrocinadas'"
      >
        <Crown class="w-3.5 h-3.5 text-amber-600 animate-pulse" />
        <span>TIENDAS OFICIALES PATROCINADAS</span>
        <ChevronUp v-if="showBrands" class="w-3.5 h-3.5 text-amber-700" />
        <ChevronDown v-else class="w-3.5 h-3.5 text-amber-700" />
      </button>

      <Transition
        enter-active-class="transition duration-300 ease-out"
        enter-from-class="opacity-0 max-h-0"
        enter-to-class="opacity-100 max-h-48"
        leave-active-class="transition duration-200 ease-in"
        leave-from-class="opacity-100 max-h-48"
        leave-to-class="opacity-0 max-h-0"
      >
        <div v-if="showBrands" class="w-full overflow-hidden">
          <div class="w-full overflow-x-auto py-1 no-scrollbar">
            <div class="flex items-center gap-4 sm:gap-6 justify-start md:justify-center min-w-max px-4 py-1.5">
              <div 
                v-for="store in sponsoredStores"
                :key="store.id || store.brandName"
                @click="onSelectStore(store)"
                class="flex flex-col items-center gap-1 group cursor-pointer select-none relative p-1.5 rounded-2xl transition-all duration-300 hover:scale-105"
              >
                <!-- Outer ring with tier color -->
                <div :class="[
                  'w-14 h-14 rounded-full flex items-center justify-center p-0.5 shadow-sm transition-all duration-300 group-hover:shadow-md relative',
                  getTierRingClass(store.sponsorTier)
                ]">
                  <div class="w-full h-full rounded-full bg-zinc-900 text-white flex items-center justify-center overflow-hidden border border-zinc-700">
                    <img v-if="store.brandLogo" :src="store.brandLogo" :alt="store.brandName" class="w-full h-full object-cover" />
                    <span v-else class="text-xs font-black tracking-tighter text-amber-300 uppercase">
                      {{ store.brandName.substring(0, 3) }}
                    </span>
                  </div>
                  <!-- Tier Badge Indicator -->
                  <div class="absolute -top-1 -right-1 bg-amber-400 text-zinc-950 rounded-full p-0.5 shadow border border-white">
                    <Crown class="w-2.5 h-2.5" />
                  </div>
                </div>

                <span class="text-[9px] font-black text-zinc-900 uppercase tracking-tight line-clamp-1 max-w-[90px]">
                  {{ store.brandName }}
                </span>
                <span :class="['text-[7.5px] font-extrabold uppercase px-1.5 py-0.2 rounded-full border', getTierBadgeClass(store.sponsorTier)]">
                  {{ store.sponsorTier || 'SPONSOR' }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </Transition>
    </div>

    <!-- Store Products Controls (Ordenamiento por Precio/Fecha y Filtros por Subcategoría) -->
    <div class="w-full max-w-md bg-zinc-50 border border-zinc-200/80 rounded-2xl p-2.5 space-y-2">
      <div class="flex items-center justify-between gap-2">
        <div class="flex items-center gap-1.5 text-zinc-800 text-[10px] font-black uppercase tracking-wider">
          <Filter class="w-3.5 h-3.5 text-zinc-600" />
          <span>Filtros y Orden</span>
        </div>

        <!-- Order dropdown -->
        <div class="flex items-center gap-1">
          <ArrowUpDown class="w-3 h-3 text-zinc-500" />
          <select 
            v-model="sortOption"
            class="text-[9.5px] font-bold bg-white border border-zinc-300 rounded-lg px-2 py-1 text-zinc-800 focus:outline-none focus:border-zinc-900 cursor-pointer shadow-2xs"
          >
            <option value="default">Recomendados</option>
            <option value="price_asc">Precio: Menor a Mayor</option>
            <option value="price_desc">Precio: Mayor a Menor</option>
            <option value="date_desc">Más Recientes (Novedades)</option>
          </select>
        </div>
      </div>

      <!-- Subcategory / Product Type Chips -->
      <div v-if="availableSubcategories.length > 0" class="flex items-center gap-1 overflow-x-auto py-0.5 no-scrollbar">
        <button
          @click="selectedSubcategory = ''"
          :class="[
            'px-2.5 py-0.5 rounded-full text-[8.5px] font-black uppercase transition-all cursor-pointer whitespace-nowrap border',
            selectedSubcategory === '' ? 'bg-zinc-900 text-white border-zinc-900 shadow-2xs' : 'bg-white text-zinc-600 border-zinc-200 hover:bg-zinc-100'
          ]"
        >
          Todas las Subcategorías
        </button>
        <button
          v-for="subcat in availableSubcategories"
          :key="subcat"
          @click="selectedSubcategory = selectedSubcategory === subcat ? '' : subcat"
          :class="[
            'px-2.5 py-0.5 rounded-full text-[8.5px] font-black uppercase transition-all cursor-pointer whitespace-nowrap border',
            selectedSubcategory === subcat ? 'bg-zinc-900 text-white border-zinc-900 shadow-2xs' : 'bg-white text-zinc-600 border-zinc-200 hover:bg-zinc-100'
          ]"
        >
          {{ subcat }}
        </button>
      </div>
    </div>

    <!-- TENDENCIAS Header -->
    <div class="text-center space-y-0.5">
      <h1 class="text-xs sm:text-sm font-black tracking-wider text-zinc-900 uppercase">
        CATÁLOGO DE PRODUCTOS
      </h1>
      <p class="text-zinc-500 text-[8px] sm:text-[9px] font-medium max-w-xs mx-auto">
        Explora productos de nuestras tiendas oficiales patrocinadas.
      </p>
    </div>

    <!-- Grid of products using standard ProductCard -->
    <div v-if="filteredProducts.length > 0" class="w-full max-w-4xl py-2">
      <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
        <ProductCard
          v-for="product in filteredProducts"
          :key="product.id"
          :product="product"
          :show-store="true"
          :store-name="getStoreShortName(product.storeId)"
          :show-wishlist="true"
          :is-wishlisted="storeApp.wishlist.includes(product.id)"
          @select="onSelectProduct"
          @toggle-wishlist="storeApp.toggleWishlist"
          @select-store="onSelectStoreId"
        />
      </div>
    </div>
    
    <div v-else class="text-center py-8 text-zinc-400 text-sm space-y-2">
      <p>No encontramos resultados para tu selección.</p>
      <button 
        @click="clearFilters" 
        class="rounded-full text-xs h-8 px-4 border border-zinc-300 hover:bg-zinc-50 cursor-pointer font-bold"
      >
        Limpiar Filtros
      </button>
    </div>

    <!-- Promo banner -->
    <div class="pt-6 w-full max-w-4xl">
      <div class="bg-zinc-50 border border-zinc-150 rounded-3xl p-6 flex flex-col md:flex-row items-center justify-between gap-4 overflow-hidden relative">
        <div class="relative z-10 space-y-1">
          <h3 class="text-xl font-black text-zinc-900 uppercase tracking-tight">
            {{ storeApp.activePromotion?.title || 'Ofertas de Temporada' }}
          </h3>
          <p class="text-zinc-500 text-sm">
            {{ storeApp.activePromotion?.description || 'Hasta 50% de descuento en artículos seleccionados de Hogar y Ropa.' }}
          </p>
        </div>
        <button 
          @click="onGoToOffers"
          class="z-10 px-5 py-2 bg-zinc-900 text-white text-xs font-black uppercase tracking-widest rounded-full shadow-sm hover:bg-zinc-800 transition-all cursor-pointer"
        >
          {{ storeApp.activePromotion?.buttonText || 'Ver Ofertas' }}
        </button>
        <div class="absolute right-0 top-0 w-64 h-full bg-gradient-to-l from-emerald-50/50 to-transparent opacity-50" />
        <Sparkles class="w-16 h-16 text-emerald-200 absolute right-8 top-1/2 -translate-y-1/2 opacity-60" />
      </div>
    </div>

  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { useRouter } from 'vue-router';
import { useStoreApp } from '@/stores/storeApp';
import ProductCard from '@/components/ProductCard.vue';
import HechoEnColombiaSeal from '@/components/HechoEnColombiaSeal.vue';
import ImportadoSeal from '@/components/ImportadoSeal.vue';
import { 
  Shirt, Home as HomeIcon, Sparkles, ShoppingCart, Trophy, Cpu, 
  ChevronLeft, ChevronRight, ChevronDown, ChevronUp, Filter, ArrowUpDown, Crown
} from 'lucide-vue-next';
import type { Category, Product, Store } from '@/types';

const router = useRouter();
const storeApp = useStoreApp();

const currentSlide = ref(0);
const showBrands = ref(true);
const sortOption = ref<string>('default');
const selectedSubcategory = ref<string>('');
let timer: any = null;

const categoriesList = computed<Category[]>(() => {
  const set = new Set(storeApp.products.map(p => p.category));
  return Array.from(set).length > 0 
    ? Array.from(set) as Category[] 
    : ['Ropa', 'Hogar', 'Cuidado Personal', 'Deportes', 'Tecnología'];
});

const getCategoryColor = (cat: string) => {
  switch (cat) {
    case 'Ropa': return 'bg-indigo-500';
    case 'Hogar': return 'bg-emerald-500';
    case 'Cuidado Personal': return 'bg-rose-500';
    case 'Deportes': return 'bg-orange-500';
    case 'Tecnología': return 'bg-blue-500';
    default: return 'bg-zinc-800';
  }
};

const getCategoryIcon = (cat: string) => {
  switch (cat) {
    case 'Ropa': return Shirt;
    case 'Hogar': return HomeIcon;
    case 'Cuidado Personal': return Sparkles;
    case 'Deportes': return Trophy;
    case 'Tecnología': return Cpu;
    default: return ShoppingCart;
  }
};

const mainActions = computed(() => {
  const actions: Array<{ id: string; label: string; icon: any; color: string }> = categoriesList.value.map(cat => ({
    id: cat,
    label: cat,
    icon: getCategoryIcon(cat),
    color: getCategoryColor(cat)
  }));
  actions.push({ id: 'Compras', label: 'Compras', icon: ShoppingCart, color: 'bg-zinc-900' });
  return actions;
});

const carouselSlides = computed(() => {
  if (storeApp.carouselSlides.length > 0) {
    return storeApp.carouselSlides.map((slide, idx) => ({
      id: slide.id || String(idx),
      title: slide.title,
      subtitle: slide.subtitle,
      image: slide.image,
      tag: slide.tag
    }));
  }
  if (storeApp.products.length > 0) {
    return storeApp.products.slice(0, 3).map(prod => ({
      id: prod.id,
      title: prod.description.toUpperCase(),
      subtitle: `${prod.category} • ${prod.type}`,
      image: prod.images[0] || `https://picsum.photos/seed/${prod.id}/800/500`,
      tag: prod.discount > 0 ? `${prod.discount}% OFF` : 'DESTACADO'
    }));
  }
  return [];
});

const sponsoredStores = computed(() => {
  if (storeApp.sponsoredStores.length > 0) {
    return storeApp.sponsoredStores;
  }
  return storeApp.workshops.filter(w => w.isSponsored || (w as any).is_sponsored);
});

const getTierRingClass = (tier?: string) => {
  switch (tier) {
    case 'DIAMOND': return 'bg-gradient-to-tr from-cyan-400 via-amber-300 to-indigo-500 shadow-amber-200';
    case 'GOLD': return 'bg-gradient-to-tr from-amber-400 via-yellow-200 to-amber-600 shadow-amber-100';
    case 'SILVER': return 'bg-gradient-to-tr from-slate-300 via-zinc-100 to-slate-400';
    case 'BRONZE': return 'bg-gradient-to-tr from-amber-700 via-orange-400 to-amber-800';
    default: return 'bg-zinc-300';
  }
};

const getTierBadgeClass = (tier?: string) => {
  switch (tier) {
    case 'DIAMOND': return 'bg-cyan-50 text-cyan-900 border-cyan-300';
    case 'GOLD': return 'bg-amber-100 text-amber-900 border-amber-400';
    case 'SILVER': return 'bg-zinc-100 text-zinc-900 border-zinc-300';
    case 'BRONZE': return 'bg-orange-50 text-orange-900 border-orange-300';
    default: return 'bg-zinc-100 text-zinc-700 border-zinc-200';
  }
};

const getStoreShortName = (storeId: string) => {
  if (!storeId) return 'C2M';
  return storeId.replace('Taller ', '').replace('Confecciones ', '').replace('Creaciones ', '').substring(0, 12);
};

const availableSubcategories = computed(() => {
  const set = new Set(storeApp.products.map(p => p.type).filter(Boolean));
  return Array.from(set);
});

const onSelectStore = (store: Store) => {
  const storeId = store.id || store.brandName;
  router.push({ name: 'store-detail', params: { id: storeId } });
};

const onSelectStoreId = (storeId: string) => {
  router.push({ name: 'store-detail', params: { id: storeId } });
};

const clearFilters = () => {
  storeApp.searchQuery = '';
  selectedSubcategory.value = '';
  sortOption.value = 'default';
};

const filteredProducts = computed(() => {
  let result = [...storeApp.products];

  // 1. Filter by search query
  const query = storeApp.searchQuery.toLowerCase().trim();
  if (query) {
    const isOfferQuery = ['oferta', 'ofertas', 'descuento', 'descuentos', 'rebaja', 'rebajas', 'promo', 'promocion', 'promociones', 'sale', 'off'].some(k => query.includes(k));
    const isNewQuery = ['nuevo', 'nuevos', 'novedad', 'novedades', 'new', 'estreno'].some(k => query.includes(k));

    result = result.filter(p => {
      if (isOfferQuery && (p.discount > 0 || p.isOffer)) return true;
      if (isNewQuery && (p.isNew || p.warehouse === 'Bodega Preventa')) return true;
      return p.description.toLowerCase().includes(query) ||
        p.type.toLowerCase().includes(query) ||
        p.category.toLowerCase().includes(query) ||
        p.storeId.toLowerCase().includes(query);
    });
  }

  // 2. Filter by subcategory
  if (selectedSubcategory.value) {
    result = result.filter(p => p.type === selectedSubcategory.value);
  }

  // 3. Sort products
  if (sortOption.value === 'price_asc') {
    result.sort((a, b) => a.discountedPrice - b.discountedPrice);
  } else if (sortOption.value === 'price_desc') {
    result.sort((a, b) => b.discountedPrice - a.discountedPrice);
  } else if (sortOption.value === 'date_desc') {
    result.sort((a, b) => {
      const dateA = (a as any).created_at ? new Date((a as any).created_at).getTime() : 0;
      const dateB = (b as any).created_at ? new Date((b as any).created_at).getTime() : 0;
      return dateB - dateA;
    });
  }

  return result;
});

onMounted(() => {
  storeApp.fetchCarouselSlides();
  storeApp.fetchActivePromotions();
  storeApp.fetchProducts();
  storeApp.fetchWorkshops();
  storeApp.fetchSiteConfigAndOptions();
  timer = setInterval(() => {
    if (carouselSlides.value.length > 0) {
      currentSlide.value = (currentSlide.value + 1) % carouselSlides.value.length;
    }
  }, 3500);
});

onUnmounted(() => {
  if (timer) clearInterval(timer);
});

const nextSlide = () => {
  if (carouselSlides.value.length > 0) {
    currentSlide.value = (currentSlide.value + 1) % carouselSlides.value.length;
  }
};

const prevSlide = () => {
  if (carouselSlides.value.length > 0) {
    currentSlide.value = (currentSlide.value - 1 + carouselSlides.value.length) % carouselSlides.value.length;
  }
};

const onSelectCategory = (cat: string) => {
  if (cat === 'Compras') {
    router.push('/cart');
  } else {
    storeApp.selectedCategory = cat as Category;
    router.push({ name: 'category', params: { category: cat } });
  }
};

const onGoToOffers = () => {
  storeApp.selectedCategory = null as any;
  router.push({ name: 'category', params: { category: 'all' }, query: { filter: 'offers' } });
};

const onSelectProduct = (product: Product) => {
  storeApp.selectedProduct = product;
  router.push({ name: 'product-detail', params: { id: product.id } });
};
</script>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.5s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
