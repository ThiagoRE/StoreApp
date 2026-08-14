<template>
  <div class="min-h-screen bg-zinc-50/50 pb-12">
    <!-- Header Banner Section -->
    <div class="bg-gradient-to-b from-zinc-900 via-zinc-900 to-zinc-950 text-white pt-6 pb-10 px-4 shadow-md relative overflow-hidden">
      <!-- Ambient background blur elements -->
      <div class="absolute -top-24 -right-24 w-96 h-96 bg-amber-500/10 rounded-full blur-3xl pointer-events-none" />
      <div class="absolute -bottom-24 -left-24 w-96 h-96 bg-indigo-500/10 rounded-full blur-3xl pointer-events-none" />

      <div class="max-w-7xl mx-auto space-y-6 relative z-10">
        <!-- Back Navigation Button -->
        <button 
          @click="goBack"
          class="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-white/10 hover:bg-white/20 text-white text-xs font-bold uppercase tracking-wider backdrop-blur-md border border-white/10 transition-all cursor-pointer shadow-sm"
        >
          <ChevronLeft class="w-4 h-4" />
          <span>Volver al Inicio</span>
        </button>

        <!-- Store Profile Card -->
        <div v-if="loadingStore" class="animate-pulse space-y-4 py-8">
          <div class="h-20 bg-white/10 rounded-2xl w-full max-w-2xl" />
        </div>

        <div v-else-if="currentStore" class="flex flex-col md:flex-row items-start md:items-center justify-between gap-6 bg-white/5 border border-white/10 rounded-3xl p-6 sm:p-8 backdrop-blur-md shadow-2xl">
          <div class="flex flex-col sm:flex-row items-start sm:items-center gap-5">
            <!-- Brand Logo / Avatar -->
            <div class="relative shrink-0">
              <div :class="['w-20 h-20 sm:w-24 sm:h-24 rounded-full p-1 shadow-xl relative overflow-hidden', getTierRingClass(currentStore.sponsorTier)]">
                <div class="w-full h-full rounded-full bg-zinc-950 text-white flex items-center justify-center overflow-hidden border border-zinc-700">
                  <img v-if="currentStore.brandLogo" :src="currentStore.brandLogo" :alt="currentStore.brandName" class="w-full h-full object-cover" />
                  <span v-else class="text-2xl font-black text-amber-300 uppercase">
                    {{ currentStore.brandName.substring(0, 3) }}
                  </span>
                </div>
              </div>
              <div v-if="currentStore.isSponsored" class="absolute -top-1 -right-1 bg-amber-400 text-zinc-950 rounded-full p-1 shadow border border-white" title="Tienda Patrocinada Oficial">
                <Crown class="w-3.5 h-3.5" />
              </div>
            </div>

            <!-- Main Store Information -->
            <div class="space-y-2">
              <div class="flex items-center gap-2.5 flex-wrap">
                <h1 class="text-2xl sm:text-3xl font-black tracking-tight text-white uppercase">
                  {{ currentStore.brandName }}
                </h1>
                <span :class="['text-[9px] font-black uppercase px-2.5 py-1 rounded-full border tracking-wider shadow-sm', getTierBadgeClass(currentStore.sponsorTier)]">
                  TIENDA PATROCINADA {{ currentStore.sponsorTier || 'OFICIAL' }}
                </span>
              </div>

              <p class="text-zinc-300 text-sm italic font-medium">
                "{{ currentStore.slogan || 'Taller Afiliado C2M Colombia' }}"
              </p>

              <!-- Tags / Location / Rating -->
              <div class="flex items-center gap-4 text-xs text-zinc-300 font-bold flex-wrap pt-1">
                <span class="flex items-center gap-1.5 bg-white/10 px-3 py-1 rounded-full border border-white/10">
                  <MapPin class="w-3.5 h-3.5 text-amber-400" />
                  {{ currentStore.direccion }}, {{ currentStore.city || 'Medellín' }} ({{ currentStore.department || 'Antioquia' }})
                </span>

                <span class="flex items-center gap-1 bg-amber-500/20 text-amber-300 px-3 py-1 rounded-full border border-amber-400/30">
                  <Star class="w-3.5 h-3.5 text-amber-400 fill-amber-400" />
                  {{ currentStore.qualityScore || 4.9 }} / 5.0
                </span>

                <span class="flex items-center gap-1 bg-emerald-500/20 text-emerald-300 px-3 py-1 rounded-full border border-emerald-400/30">
                  <ShieldCheck class="w-3.5 h-3.5 text-emerald-400" />
                  ESG {{ currentStore.esgScore || 95.0 }}%
                </span>
              </div>
            </div>
          </div>

          <!-- Quick Store Info Badges -->
          <div class="w-full md:w-auto flex flex-row md:flex-col gap-2.5 pt-4 md:pt-0 border-t md:border-t-0 border-white/10 text-xs shrink-0">
            <div class="flex-1 md:flex-none p-3 bg-white/10 rounded-2xl border border-white/10 backdrop-blur-xs flex items-center gap-3">
              <Building2 class="w-5 h-5 text-indigo-400 shrink-0" />
              <div>
                <span class="text-[9px] uppercase tracking-widest text-zinc-400 block font-bold">Razón Social</span>
                <span class="font-black text-white truncate max-w-[180px] block">{{ currentStore.razonSocial }}</span>
              </div>
            </div>

            <div class="flex-1 md:flex-none p-3 bg-white/10 rounded-2xl border border-white/10 backdrop-blur-xs flex items-center gap-3">
              <Phone class="w-5 h-5 text-emerald-400 shrink-0" />
              <div>
                <span class="text-[9px] uppercase tracking-widest text-zinc-400 block font-bold">Contacto Directo</span>
                <span class="font-black text-white">{{ currentStore.telefono }}</span>
              </div>
            </div>

            <button 
              v-if="isCurrentStoreOwner"
              @click="router.push('/store-profile')"
              class="w-full p-3 bg-indigo-600 hover:bg-indigo-500 text-white rounded-2xl border border-indigo-400 font-bold text-xs flex items-center justify-center gap-2 transition-all cursor-pointer shadow-lg"
            >
              <Settings class="w-4 h-4 text-indigo-200" />
              Editar Mi Perfil de Tienda
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Main Content Container -->
    <div class="max-w-7xl mx-auto px-4 mt-6 space-y-6">
      <!-- Store Stats Strip -->
      <div class="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <div class="bg-white border border-zinc-200/80 rounded-2xl p-3.5 shadow-2xs flex items-center gap-3">
          <div class="p-2.5 bg-indigo-50 text-indigo-600 rounded-xl">
            <ShoppingBag class="w-5 h-5" />
          </div>
          <div>
            <span class="text-xs text-zinc-400 font-bold uppercase tracking-wider block">Productos</span>
            <span class="text-base font-black text-zinc-900">{{ storeProducts.length }} Disponibles</span>
          </div>
        </div>

        <div class="bg-white border border-zinc-200/80 rounded-2xl p-3.5 shadow-2xs flex items-center gap-3">
          <div class="p-2.5 bg-amber-50 text-amber-600 rounded-xl">
            <Award class="w-5 h-5" />
          </div>
          <div>
            <span class="text-xs text-zinc-400 font-bold uppercase tracking-wider block">Calidad C2M</span>
            <span class="text-base font-black text-zinc-900">Verificada</span>
          </div>
        </div>

        <div class="bg-white border border-zinc-200/80 rounded-2xl p-3.5 shadow-2xs flex items-center gap-3">
          <div class="p-2.5 bg-emerald-50 text-emerald-600 rounded-xl">
            <Truck class="w-5 h-5" />
          </div>
          <div>
            <span class="text-xs text-zinc-400 font-bold uppercase tracking-wider block">Despacho</span>
            <span class="text-base font-black text-zinc-900">Directo de Fábrica</span>
          </div>
        </div>

        <div class="bg-white border border-zinc-200/80 rounded-2xl p-3.5 shadow-2xs flex items-center gap-3">
          <div class="p-2.5 bg-rose-50 text-rose-600 rounded-xl">
            <Mail class="w-5 h-5" />
          </div>
          <div>
            <span class="text-xs text-zinc-400 font-bold uppercase tracking-wider block">NIT</span>
            <span class="text-xs font-black text-zinc-800 truncate block max-w-[110px]">{{ currentStore?.nit || 'Registrado' }}</span>
          </div>
        </div>
      </div>

      <!-- Controls & Filters Header -->
      <div class="bg-white border border-zinc-200/80 rounded-3xl p-5 shadow-sm space-y-4">
        <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <!-- Title & Search Bar -->
          <div class="flex-1 space-y-1">
            <h2 class="text-lg font-black text-zinc-900 uppercase tracking-tight flex items-center gap-2">
              <StoreIcon class="w-5 h-5 text-amber-500" />
              Catálogo Oficial de la Tienda
            </h2>
            <p class="text-xs text-zinc-500">Explora todos los artículos ofrecidos por {{ currentStore?.brandName }}</p>
          </div>

          <div class="flex items-center gap-3 flex-wrap sm:flex-nowrap">
            <!-- Search input within store -->
            <div class="relative flex-1 sm:w-64">
              <Search class="w-4 h-4 text-zinc-400 absolute left-3 top-1/2 -translate-y-1/2" />
              <input 
                v-model="searchQuery"
                type="text"
                placeholder="Buscar en esta tienda..."
                class="w-full bg-zinc-50 border border-zinc-200 rounded-full pl-9 pr-4 py-1.5 text-xs font-bold text-zinc-800 focus:outline-none focus:border-zinc-900 transition-colors"
              />
              <button v-if="searchQuery" @click="searchQuery = ''" class="absolute right-3 top-1/2 -translate-y-1/2 text-zinc-400 hover:text-zinc-700">
                <X class="w-3.5 h-3.5" />
              </button>
            </div>

            <!-- Sort option dropdown -->
            <div class="flex items-center gap-1.5">
              <ArrowUpDown class="w-3.5 h-3.5 text-zinc-500 shrink-0" />
              <select 
                v-model="sortOption"
                class="text-xs font-bold bg-zinc-50 border border-zinc-200 rounded-full px-3 py-1.5 text-zinc-800 focus:outline-none focus:border-zinc-900 cursor-pointer shadow-2xs"
              >
                <option value="default">Recomendados</option>
                <option value="price_asc">Precio: Menor a Mayor</option>
                <option value="price_desc">Precio: Mayor a Menor</option>
                <option value="date_desc">Novedades</option>
              </select>
            </div>
          </div>
        </div>

        <!-- Category Tabs Filter -->
        <div class="pt-2 border-t border-zinc-100 flex items-center gap-2 overflow-x-auto no-scrollbar py-1">
          <button
            @click="selectedCategory = 'TODAS'"
            :class="[
              'px-4 py-1.5 rounded-full text-xs font-black uppercase tracking-wider transition-all cursor-pointer whitespace-nowrap border shrink-0',
              selectedCategory === 'TODAS'
                ? 'bg-zinc-900 text-white border-zinc-900 shadow-sm'
                : 'bg-zinc-50 text-zinc-600 border-zinc-200 hover:bg-zinc-100'
            ]"
          >
            Todas las Categorías
          </button>
          <button
            v-for="cat in availableCategories"
            :key="cat"
            @click="selectedCategory = cat"
            :class="[
              'px-4 py-1.5 rounded-full text-xs font-black uppercase tracking-wider transition-all cursor-pointer whitespace-nowrap border shrink-0',
              selectedCategory === cat
                ? 'bg-zinc-900 text-white border-zinc-900 shadow-sm'
                : 'bg-zinc-50 text-zinc-600 border-zinc-200 hover:bg-zinc-100'
            ]"
          >
            {{ cat }}
          </button>
        </div>

        <!-- Subcategories Filter Chips -->
        <div v-if="availableSubcategories.length > 0" class="flex items-center gap-1.5 overflow-x-auto no-scrollbar py-1">
          <span class="text-[10px] font-black uppercase text-zinc-400 tracking-wider shrink-0 mr-1 flex items-center gap-1">
            <Filter class="w-3 h-3" /> Subcategorías:
          </span>
          <button
            @click="selectedSubcategory = ''"
            :class="[
              'px-3 py-0.5 rounded-full text-[9px] font-black uppercase transition-all cursor-pointer whitespace-nowrap border',
              selectedSubcategory === '' ? 'bg-amber-500 text-white border-amber-500 shadow-2xs' : 'bg-white text-zinc-600 border-zinc-200 hover:bg-zinc-50'
            ]"
          >
            Todas
          </button>
          <button
            v-for="subcat in availableSubcategories"
            :key="subcat"
            @click="selectedSubcategory = selectedSubcategory === subcat ? '' : subcat"
            :class="[
              'px-3 py-0.5 rounded-full text-[9px] font-black uppercase transition-all cursor-pointer whitespace-nowrap border',
              selectedSubcategory === subcat ? 'bg-amber-500 text-white border-amber-500 shadow-2xs' : 'bg-white text-zinc-600 border-zinc-200 hover:bg-zinc-50'
            ]"
          >
            {{ subcat }}
          </button>
        </div>
      </div>

      <!-- Products Grid Section -->
      <div v-if="filteredStoreProducts.length > 0" class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
        <ProductCard
          v-for="product in filteredStoreProducts"
          :key="product.id"
          :product="product"
          :show-wishlist="true"
          :is-wishlisted="storeApp.wishlist.includes(product.id)"
          @select="onSelectProduct"
          @toggle-wishlist="storeApp.toggleWishlist"
        />
      </div>

      <!-- Empty State -->
      <div v-else class="bg-white border border-dashed border-zinc-300 rounded-3xl p-12 text-center space-y-4">
        <div class="w-16 h-16 bg-zinc-100 rounded-full flex items-center justify-center mx-auto text-zinc-400">
          <Search class="w-8 h-8" />
        </div>
        <div class="space-y-1">
          <h3 class="text-base font-black text-zinc-900 uppercase">Sin resultados en esta tienda</h3>
          <p class="text-xs text-zinc-500 max-w-sm mx-auto">No se encontraron productos en {{ currentStore?.brandName }} para los filtros o la búsqueda seleccionada.</p>
        </div>
        <button 
          @click="clearFilters"
          class="px-5 py-2 bg-zinc-900 hover:bg-zinc-800 text-white rounded-full text-xs font-black uppercase tracking-wider transition-all cursor-pointer shadow-sm"
        >
          Limpiar Filtros
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useStoreApp } from '@/stores/storeApp';
import ProductCard from '@/components/ProductCard.vue';
import HechoEnColombiaSeal from '@/components/HechoEnColombiaSeal.vue';
import ImportadoSeal from '@/components/ImportadoSeal.vue';
import { 
  ChevronLeft, Crown, MapPin, Star, ShieldCheck, Building2, Phone, 
  ShoppingBag, Award, Truck, Mail, Store as StoreIcon, Search, X, ArrowUpDown, Filter, Settings 
} from 'lucide-vue-next';
import type { Category, Product, Store } from '@/types';

const route = useRoute();
const router = useRouter();
const storeApp = useStoreApp();

const currentStore = ref<Store | null>(null);
const loadingStore = ref(true);

const isCurrentStoreOwner = computed(() => {
  if (!storeApp.store || !currentStore.value) return false;
  const loggedStore = storeApp.store;
  const activeStore = currentStore.value;
  return (
    (loggedStore.id && activeStore.id && loggedStore.id === activeStore.id) ||
    (loggedStore.nit && activeStore.nit && loggedStore.nit === activeStore.nit) ||
    (loggedStore.email && activeStore.email && loggedStore.email.toLowerCase() === activeStore.email.toLowerCase()) ||
    (loggedStore.brandName && activeStore.brandName && loggedStore.brandName.toLowerCase() === activeStore.brandName.toLowerCase())
  );
});

const selectedCategory = ref<string>('TODAS');
const selectedSubcategory = ref<string>('');
const searchQuery = ref<string>('');
const sortOption = ref<string>('default');

const goBack = () => {
  router.push('/');
};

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
    case 'DIAMOND': return 'bg-cyan-500/20 text-cyan-200 border-cyan-400/40';
    case 'GOLD': return 'bg-amber-500/20 text-amber-200 border-amber-400/40';
    case 'SILVER': return 'bg-zinc-500/20 text-zinc-200 border-zinc-400/40';
    case 'BRONZE': return 'bg-orange-500/20 text-orange-200 border-orange-400/40';
    default: return 'bg-white/10 text-white border-white/20';
  }
};

// All products belonging to this specific store
const storeProducts = computed(() => {
  if (!currentStore.value) return [];
  const sName = currentStore.value.brandName.toLowerCase();
  const sNit = currentStore.value.nit;
  const sId = currentStore.value.id;

  return storeApp.products.filter(p => {
    const pStoreId = (p.storeId || '').toLowerCase();
    return pStoreId === (sId || '').toLowerCase() ||
      pStoreId === sNit.toLowerCase() ||
      pStoreId.includes(sName) ||
      sName.includes(pStoreId);
  });
});

// Unique available categories for this store's products
const availableCategories = computed<Category[]>(() => {
  const set = new Set(storeProducts.value.map(p => p.category));
  return Array.from(set) as Category[];
});

// Unique available subcategories (product types) based on current category selection
const availableSubcategories = computed(() => {
  let prods = storeProducts.value;
  if (selectedCategory.value !== 'TODAS') {
    prods = prods.filter(p => p.category === selectedCategory.value);
  }
  const set = new Set(prods.map(p => p.type).filter(Boolean));
  return Array.from(set);
});

// Filtered and sorted products
const filteredStoreProducts = computed(() => {
  let result = [...storeProducts.value];

  // 1. Filter by category
  if (selectedCategory.value !== 'TODAS') {
    result = result.filter(p => p.category === selectedCategory.value);
  }

  // 2. Filter by subcategory
  if (selectedSubcategory.value) {
    result = result.filter(p => p.type === selectedSubcategory.value);
  }

  // 3. Filter by search query
  const query = searchQuery.value.toLowerCase().trim();
  if (query) {
    result = result.filter(p => 
      p.description.toLowerCase().includes(query) ||
      p.type.toLowerCase().includes(query) ||
      p.category.toLowerCase().includes(query)
    );
  }

  // 4. Sort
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

const clearFilters = () => {
  selectedCategory.value = 'TODAS';
  selectedSubcategory.value = '';
  searchQuery.value = '';
  sortOption.value = 'default';
};

const onSelectProduct = (product: Product) => {
  storeApp.selectedProduct = product;
  router.push({ name: 'product-detail', params: { id: product.id } });
};

onMounted(async () => {
  loadingStore.value = true;
  await storeApp.fetchProducts();
  const storeIdParam = route.params.id as string;
  currentStore.value = await storeApp.getStoreById(storeIdParam);
  loadingStore.value = false;
});
</script>
