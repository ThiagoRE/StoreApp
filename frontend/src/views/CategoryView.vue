<template>
  <div class="max-w-4xl mx-auto p-4 sm:p-6 space-y-5">
    <!-- Top Header: Filter buttons (Todos, Ofertas, Novedades) -->
    <div class="flex items-center justify-center gap-3 w-full">
      <div class="flex gap-1 p-1 bg-zinc-100 rounded-full border border-zinc-200/80 shadow-2xs">
        <button 
          @click="setFilter('all')"
          :class="[
            'rounded-full h-8 px-3 text-[10.5px] font-black uppercase tracking-wider transition-all cursor-pointer',
            filter === 'all' ? 'bg-zinc-900 text-white shadow-xs' : 'text-zinc-600 hover:text-zinc-900'
          ]"
        >
          Todos
        </button>
        <button 
          @click="setFilter('offers')"
          :class="[
            'rounded-full h-8 px-3 text-[10.5px] font-black uppercase tracking-wider gap-1.5 flex items-center transition-all cursor-pointer',
            filter === 'offers' ? 'bg-zinc-900 text-white shadow-xs' : 'text-zinc-600 hover:text-zinc-900'
          ]"
        >
          <Zap class="w-3 h-3 text-amber-500 fill-amber-400" /> Ofertas
        </button>
        <button 
          @click="setFilter('new')"
          :class="[
            'rounded-full h-8 px-3 text-[10.5px] font-black uppercase tracking-wider gap-1.5 flex items-center transition-all cursor-pointer',
            filter === 'new' ? 'bg-zinc-900 text-white shadow-xs' : 'text-zinc-600 hover:text-zinc-900'
          ]"
        >
          <Star class="w-3 h-3 text-sky-500 fill-sky-400" /> Novedades
        </button>
      </div>
    </div>

    <!-- Unified Search Bar for Product AND Store -->
    <div class="relative w-full">
      <Search class="absolute left-3.5 top-3.5 w-4 h-4 text-zinc-400" />
      <input 
        placeholder="Buscar producto o tienda..." 
        class="w-full pl-10 pr-24 h-11 rounded-full border border-zinc-200 bg-zinc-50 focus:bg-white focus:outline-none focus:ring-1 focus:ring-zinc-900 transition-all text-xs font-medium"
        v-model="search"
      />
      <div class="absolute right-2 top-1.5 flex gap-1">
        <input 
          type="file" 
          accept="image/*" 
          class="hidden" 
          ref="cameraInputRef"
          capture="environment"
          @change="handleVisualSearch"
        />
        <input 
          type="file" 
          accept="image/*" 
          class="hidden" 
          ref="fileInputRef"
          @change="handleVisualSearch"
        />
        <button 
          type="button" 
          class="h-8 w-8 rounded-full flex items-center justify-center text-zinc-400 hover:text-zinc-900 cursor-pointer"
          @click="cameraInputRef?.click()"
          :disabled="isAnalyzing"
          title="Búsqueda con cámara"
        >
          <Loader2 v-if="isAnalyzing" class="w-4 h-4 animate-spin" />
          <Camera v-else class="w-4 h-4" />
        </button>
        <button 
          type="button" 
          class="h-8 w-8 rounded-full flex items-center justify-center text-zinc-400 hover:text-zinc-900 cursor-pointer"
          @click="fileInputRef?.click()"
          :disabled="isAnalyzing"
          title="Búsqueda con imagen"
        >
          <ImageIcon class="w-4 h-4" />
        </button>
      </div>
    </div>

    <!-- Subcategory icons scrollable row -->
    <div v-if="subcategories.length > 0" class="space-y-2 bg-zinc-50 p-3 rounded-2xl border border-zinc-100">
      <div class="flex items-center justify-between px-1">
        <span class="text-[10px] font-black uppercase tracking-widest text-zinc-400">
          Filtrar por Subcategoría
        </span>
        <button 
          v-if="selectedSubcategory"
          @click="selectedSubcategory = null"
          class="text-[10px] text-zinc-500 hover:text-zinc-900 px-2 h-6 rounded-full bg-white hover:bg-zinc-100 transition-all font-bold cursor-pointer"
        >
          Limpiar
        </button>
      </div>
      <div class="w-full overflow-x-auto py-1 no-scrollbar">
        <div class="flex gap-2 min-w-max px-0.5">
          <!-- "Todas" option -->
          <button
            @click="selectedSubcategory = null"
            :class="[
              'flex items-center gap-2 px-3.5 py-1.5 rounded-2xl border transition-all duration-300 cursor-pointer select-none text-left',
              !selectedSubcategory 
                ? 'bg-zinc-900 border-zinc-900 text-white shadow-sm' 
                : 'bg-white border-zinc-200/80 hover:border-zinc-350 text-zinc-800'
            ]"
          >
            <div :class="['w-5 h-5 rounded-full flex items-center justify-center text-[10px]', !selectedSubcategory ? 'bg-zinc-800 text-white' : 'bg-zinc-100 text-zinc-500']">
              ✨
            </div>
            <span class="text-[11px] font-extrabold uppercase tracking-tight">Todas</span>
          </button>

          <!-- Dynamic subcategory list -->
          <button
            v-for="sub in subcategories"
            :key="sub"
            @click="selectedSubcategory = selectedSubcategory === sub ? null : sub"
            :class="[
              'flex items-center gap-2 px-3.5 py-1.5 rounded-2xl border transition-all duration-300 cursor-pointer select-none text-left',
              selectedSubcategory === sub 
                ? 'bg-zinc-900 border-zinc-900 text-white shadow-sm scale-102' 
                : 'bg-white border-zinc-200/80 hover:border-zinc-350 text-zinc-800 hover:scale-102'
            ]"
          >
            <div :class="['w-5 h-5 rounded-full flex items-center justify-center', selectedSubcategory === sub ? 'bg-zinc-800 text-white' : 'bg-zinc-100 text-zinc-500']">
              <component :is="getSubcategoryIcon(sub)" class="w-3 h-3" stroke-width="2.5" />
            </div>
            <span class="text-[11px] font-extrabold uppercase tracking-tight">{{ sub }}</span>
          </button>
        </div>
      </div>
    </div>

    <!-- Grid of products using standard ProductCard -->
    <div v-if="displayedProducts.length > 0" class="w-full py-2">
      <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
        <ProductCard
          v-for="product in displayedProducts"
          :key="product.id"
          :product="product"
          :show-store="true"
          :show-wishlist="true"
          :is-wishlisted="storeApp.wishlist.includes(product.id)"
          @select="onSelectProduct"
          @toggle-wishlist="storeApp.toggleWishlist"
          @select-store="(storeId) => router.push({ name: 'store-detail', params: { id: storeId } })"
        />
      </div>
    </div>

    <!-- Infinite Scroll Loading Trigger -->
    <div 
      v-if="displayedCount < filteredProducts.length"
      class="w-full text-center py-4 flex items-center justify-center gap-2 text-zinc-500 text-xs font-bold cursor-pointer"
      @click="loadMoreProducts"
    >
      <Loader2 class="w-4 h-4 animate-spin text-indigo-500" />
      <span>Cargar más productos ({{ filteredProducts.length - displayedCount }} restantes)...</span>
    </div>

    <div v-else-if="displayedProducts.length === 0" class="py-16 text-center space-y-4">
      <div class="w-16 h-16 bg-zinc-100 rounded-full flex items-center justify-center mx-auto">
        <Search class="w-7 h-7 text-zinc-300" />
      </div>
      <h3 class="text-base font-bold text-zinc-900">No encontramos resultados</h3>
      <p class="text-xs text-zinc-500">Intenta con otros términos de búsqueda o filtros.</p>
      <button 
        @click="clearFilters" 
        class="rounded-full text-xs h-9 px-4 border border-zinc-300 hover:bg-zinc-50 font-bold cursor-pointer"
      >
        Limpiar filtros
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useStoreApp } from '@/stores/storeApp';
import ProductCard from '@/components/ProductCard.vue';
import HechoEnColombiaSeal from '@/components/HechoEnColombiaSeal.vue';
import ImportadoSeal from '@/components/ImportadoSeal.vue';
import { GoogleGenAI } from "@google/genai";
import { 
  Search, Zap, Star, Camera, Image as ImageIcon, Loader2, Heart,
  Shirt, Footprints, Sparkles, Lamp, Utensils, Headphones, Smartphone, Dumbbell, Tag
} from 'lucide-vue-next';
import type { Category, Product } from '@/types';

const route = useRoute();
const router = useRouter();
const storeApp = useStoreApp();

const search = ref(storeApp.searchQuery || '');

watch(() => storeApp.searchQuery, (newVal) => {
  if (search.value !== newVal) {
    search.value = newVal;
  }
});

watch(search, (newVal) => {
  storeApp.searchQuery = newVal;
});

const filter = ref<'all' | 'offers' | 'new'>('all');
const selectedSubcategory = ref<string | null>(null);
const isAnalyzing = ref(false);

const cameraInputRef = ref<HTMLInputElement | null>(null);
const fileInputRef = ref<HTMLInputElement | null>(null);

const currentCategory = computed<string>(() => {
  const cat = route.params.category as string;
  if (!cat || cat === 'all' || cat === 'Todos') return 'all';
  return cat;
});

const setFilter = (f: 'all' | 'offers' | 'new') => {
  filter.value = f;
  selectedSubcategory.value = null;
  if (f === 'offers') {
    router.push({ name: 'category', params: { category: 'all' }, query: { filter: 'offers' } });
  } else if (f === 'new') {
    router.push({ name: 'category', params: { category: 'all' }, query: { filter: 'new' } });
  } else {
    router.push({ name: 'category', params: { category: currentCategory.value === 'all' ? 'all' : currentCategory.value }, query: { filter: 'all' } });
  }
};

onMounted(() => {
  if (route.query.filter && ['all', 'offers', 'new'].includes(route.query.filter as string)) {
    filter.value = route.query.filter as 'all' | 'offers' | 'new';
  }
  storeApp.fetchProducts();
});

watch(
  [() => route.params.category, () => route.query.filter],
  ([newCat, newFilter]) => {
    if (newFilter && ['all', 'offers', 'new'].includes(newFilter as string)) {
      filter.value = newFilter as 'all' | 'offers' | 'new';
    }
    storeApp.fetchProducts();
  }
);

const getSubcategoryIcon = (type: string) => {
  const t = type.toLowerCase();
  if (t.includes('camiseta') || t.includes('camisa') || t.includes('polo') || t.includes('t-shirt')) return Shirt;
  if (t.includes('chaqueta') || t.includes('abrigo') || t.includes('saco') || t.includes('vestido') || t.includes('ropa') || t.includes('jeans') || t.includes('pantalon') || t.includes('pantalón')) return Shirt;
  if (t.includes('calzado') || t.includes('zapato') || t.includes('tenis') || t.includes('zapatillas') || t.includes('bota') || t.includes('footwear')) return Footprints;
  if (t.includes('skin care') || t.includes('cuidado') || t.includes('crema') || t.includes('serum') || t.includes('facial') || t.includes('maquillaje') || t.includes('belleza')) return Sparkles;
  if (t.includes('decoración') || t.includes('decoracion') || t.includes('lampara') || t.includes('lámpara') || t.includes('hogar')) return Lamp;
  if (t.includes('cocina') || t.includes('sartén') || t.includes('olla') || t.includes('cubiertos') || t.includes('plato')) return Utensils;
  if (t.includes('audio') || t.includes('audífonos') || t.includes('parlante') || t.includes('headphone') || t.includes('sound')) return Headphones;
  if (t.includes('tecnología') || t.includes('celular') || t.includes('computador') || t.includes('pantalla') || t.includes('tv')) return Smartphone;
  if (t.includes('deporte') || t.includes('entrenamiento') || t.includes('fitness') || t.includes('mancuerna')) return Dumbbell;
  return Tag;
};

const subcategories = computed(() => {
  const prods = currentCategory.value === 'all'
    ? storeApp.products
    : storeApp.products.filter(p => p.category === currentCategory.value);
  return Array.from(new Set(prods.map(p => p.type)));
});

const filteredProducts = computed(() => {
  return storeApp.products.filter(p => {
    const searchLower = search.value.toLowerCase().trim();

    const isOfferQuery = searchLower && ['oferta', 'ofertas', 'descuento', 'descuentos', 'rebaja', 'rebajas', 'promo', 'promocion', 'promociones', 'sale', 'off'].some(k => searchLower.includes(k));
    const isNewQuery = searchLower && ['nuevo', 'nuevos', 'novedad', 'novedades', 'new', 'estreno'].some(k => searchLower.includes(k));

    const matchesSearch = !searchLower || 
                         (isOfferQuery && (p.discount > 0 || p.isOffer)) ||
                         (isNewQuery && (p.isNew || p.warehouse === 'Bodega Preventa')) ||
                         p.description.toLowerCase().includes(searchLower) || 
                         p.type.toLowerCase().includes(searchLower) ||
                         p.storeId.toLowerCase().includes(searchLower) ||
                         p.category.toLowerCase().includes(searchLower);

    const matchesFilter = filter.value === 'all' || 
                         (filter.value === 'offers' && (p.discount > 0 || p.isOffer)) ||
                         (filter.value === 'new' && (p.isNew || p.warehouse === 'Bodega Preventa'));

    const matchesSubcategory = !selectedSubcategory.value || p.type === selectedSubcategory.value;
    const matchesCategory = currentCategory.value === 'all' || p.category === currentCategory.value;

    return matchesSearch && matchesFilter && matchesSubcategory && matchesCategory;
  });
});

const displayedCount = ref(12);

const displayedProducts = computed(() => filteredProducts.value.slice(0, displayedCount.value));

const loadMoreProducts = () => {
  if (displayedCount.value < filteredProducts.value.length) {
    displayedCount.value += 12;
  }
};


const clearFilters = () => {
  search.value = '';
  filter.value = 'all';
  selectedSubcategory.value = null;
};

const handleVisualSearch = async (e: Event) => {
  const target = e.target as HTMLInputElement;
  const file = target.files?.[0];
  if (!file) return;

  isAnalyzing.value = true;
  try {
    const reader = new FileReader();
    reader.onloadend = async () => {
      try {
        const base64Data = (reader.result as string).split(',')[1];
        const ai = new GoogleGenAI({ apiKey: (import.meta as any).env?.VITE_GEMINI_API_KEY || '' });
        const response = await ai.models.generateContent({
          model: "gemini-3-flash-preview",
          contents: {
            parts: [
              { inlineData: { data: base64Data, mimeType: file.type } },
              { text: "Describe este producto en 2 o 3 palabras clave para un buscador de tienda. Solo responde con las palabras clave." }
            ]
          }
        });
        const keywords = response.text?.trim();
        if (keywords) {
          search.value = keywords;
        }
      } catch (err) {
        console.error("AI Error:", err);
      } finally {
        isAnalyzing.value = false;
      }
    };
    reader.readAsDataURL(file);
  } catch (error) {
    console.error("File Error:", error);
    isAnalyzing.value = false;
  }
};

const onSelectProduct = (product: Product) => {
  storeApp.selectedProduct = product;
  router.push({ name: 'product-detail', params: { id: product.id } });
};
</script>
