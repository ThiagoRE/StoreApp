<template>
  <nav class="sticky top-0 z-50 bg-white/95 backdrop-blur-md border-b border-zinc-100 px-3 sm:px-4 py-1.5 min-h-[44px] flex items-center shadow-xs">
    <div class="max-w-7xl w-full mx-auto flex items-center justify-between gap-2">
      <!-- Left Logo / Home Button -->
      <button 
        @click="goHome"
        class="rounded-full h-8 w-8 p-0 flex items-center justify-center text-zinc-900 bg-zinc-100 hover:bg-zinc-200 shrink-0 cursor-pointer transition-colors shadow-2xs"
        title="Inicio"
      >
        <Home class="w-4 h-4 text-zinc-800" />
      </button>

      <!-- Center Search Bar -->
      <div class="relative flex-1 max-w-xs sm:max-w-md mx-1">
        <Search class="absolute left-2.5 top-2 w-3.5 h-3.5 text-zinc-400" />
        <input 
          placeholder="Buscar producto o tienda..." 
          class="w-full pl-8 pr-16 h-8 rounded-full border border-zinc-200 bg-zinc-50 focus:bg-white focus:outline-none focus:ring-1 focus:ring-zinc-900 transition-all text-[11px] font-medium shadow-2xs"
          v-model="storeApp.searchQuery"
          @input="onSearchInput"
        />
        <div class="absolute right-1 top-1 flex gap-0.5">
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
            class="h-6 w-6 rounded-full flex items-center justify-center text-zinc-400 hover:text-zinc-900 cursor-pointer transition-colors"
            @click="cameraInputRef?.click()"
            :disabled="storeApp.isAnalyzing"
            title="Búsqueda con cámara"
          >
            <Loader2 v-if="storeApp.isAnalyzing" class="w-3.5 h-3.5 animate-spin text-zinc-700" />
            <Camera v-else class="w-3.5 h-3.5" />
          </button>
          <button 
            type="button" 
            class="h-6 w-6 rounded-full flex items-center justify-center text-zinc-400 hover:text-zinc-900 cursor-pointer transition-colors"
            @click="fileInputRef?.click()"
            :disabled="storeApp.isAnalyzing"
            title="Búsqueda con imagen"
          >
            <ImageIcon class="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      <!-- Right Desktop Actions (Shown on >= md) -->
      <div class="hidden md:flex items-center gap-2 shrink-0">
        <button 
          class="rounded-full border border-zinc-200 text-[10px] font-black uppercase tracking-widest gap-2 bg-white hover:bg-zinc-50 h-9 px-4 shadow-xs flex items-center cursor-pointer transition-all"
          @click="router.push('/my-purchases')"
        >
          <ShoppingBag class="w-3.5 h-3.5 text-zinc-650" />
          Mis Compras
        </button>

        <button 
          :class="[
            'rounded-full text-[10px] font-black uppercase tracking-widest gap-2 h-9 px-4 shadow-xs transition-all flex items-center cursor-pointer',
            storeApp.compareCount > 0 
              ? 'border border-zinc-950 bg-zinc-50 hover:bg-zinc-100 text-zinc-950 ring-1 ring-zinc-900' 
              : 'border border-zinc-200 bg-white hover:bg-zinc-50 text-zinc-650'
          ]"
          @click="router.push('/compare')"
        >
          <Scale class="w-3.5 h-3.5" />
          Comparar {{ storeApp.compareCount > 0 ? `(${storeApp.compareCount})` : '' }}
        </button>

        <button 
          :class="[
            'rounded-full text-[10px] font-black uppercase tracking-widest gap-2 h-9 px-4 shadow-xs transition-all flex items-center cursor-pointer',
            route.path === '/wishlist' 
              ? 'border border-rose-500 bg-rose-50 text-rose-600 font-extrabold ring-1 ring-rose-500' 
              : 'border border-zinc-200 bg-white hover:bg-zinc-50 text-zinc-650'
          ]"
          @click="router.push('/wishlist')"
        >
          <Heart :class="['w-3.5 h-3.5', storeApp.wishlistCount > 0 ? 'fill-rose-500 text-rose-500' : '']" />
          Mi Lista {{ storeApp.wishlistCount > 0 ? `(${storeApp.wishlistCount})` : '' }}
        </button>

        <button 
          :class="[
            'rounded-full relative h-9 w-9 border border-zinc-200 text-zinc-700 flex items-center justify-center cursor-pointer transition-all hover:bg-zinc-50 shadow-xs',
            route.path === '/cart' ? 'border-zinc-900 bg-zinc-900 text-white' : ''
          ]"
          @click="router.push('/cart')"
          title="Carrito de Compras"
        >
          <ShoppingCart class="w-4 h-4" />
          <span 
            v-if="storeApp.cartCount > 0"
            class="absolute -top-1 -right-1 w-4 h-4 bg-zinc-900 text-white text-[9px] font-bold rounded-full flex items-center justify-center border border-white"
          >
            {{ storeApp.cartCount }}
          </span>
        </button>

        <button 
          :class="[
            'rounded-full border h-9 px-3 flex items-center gap-1.5 shadow-xs cursor-pointer transition-all text-[10px] font-extrabold uppercase',
            storeApp.customer 
              ? 'border-emerald-500 bg-emerald-50 text-emerald-800 ring-1 ring-emerald-500' 
              : 'border-zinc-200 bg-white hover:bg-zinc-50 text-zinc-700'
          ]"
          @click="router.push('/customer-registration')"
          :title="storeApp.customer ? `Sesión Activa: ${storeApp.customer.name}` : 'Iniciar Sesión / Registrarse'"
        >
          <UserCheck v-if="storeApp.customer" class="w-3.5 h-3.5 text-emerald-600" />
          <User v-else class="w-3.5 h-3.5" />
          <span class="max-w-[80px] truncate hidden lg:inline">{{ storeApp.customer ? storeApp.customer.name.split(' ')[0] : 'Perfil' }}</span>
        </button>

        <div v-if="storeApp.store" class="flex items-center gap-1.5 border-l border-zinc-200 pl-2.5">
          <button 
            @click="router.push('/store-profile')"
            class="px-2.5 py-1 bg-zinc-800 hover:bg-zinc-700 text-white rounded-lg text-xs font-bold transition-all flex items-center gap-1.5 cursor-pointer shadow-xs border border-zinc-700"
            title="Editar Perfil de Mi Tienda"
          >
            <Settings class="w-3.5 h-3.5 text-indigo-400" />
            <span class="max-w-[120px] truncate">{{ storeApp.store.brandName }}</span>
          </button>
          <button 
            class="rounded-full border border-zinc-200 w-8 h-8 flex items-center justify-center shadow-xs hover:bg-zinc-50 cursor-pointer transition-all"
            @click="router.push('/ai-trends')"
            title="Tendencias IA & Protección IP"
          >
            <Sparkles class="w-3.5 h-3.5 text-indigo-600" />
          </button>
          <button 
            class="rounded-full border border-zinc-200 w-8 h-8 flex items-center justify-center shadow-xs hover:bg-zinc-50 cursor-pointer transition-all"
            @click="router.push('/analytics')"
            title="Analítica"
          >
            <BarChart3 class="w-3.5 h-3.5" />
          </button>
          <button 
            class="rounded-full border border-zinc-200 w-8 h-8 flex items-center justify-center shadow-xs hover:bg-zinc-50 cursor-pointer transition-all"
            @click="router.push('/logistics')"
            title="Logística"
          >
            <Truck class="w-3.5 h-3.5" />
          </button>
          <button 
            class="rounded-full border border-zinc-200 w-8 h-8 flex items-center justify-center shadow-xs hover:bg-zinc-50 cursor-pointer transition-all"
            @click="router.push('/product-create')"
            title="Crear Producto"
          >
            <Plus class="w-3.5 h-3.5" />
          </button>
          <button 
            class="rounded-full border border-rose-200 bg-rose-50 hover:bg-rose-100 text-rose-600 w-8 h-8 flex items-center justify-center shadow-xs cursor-pointer transition-all"
            @click="storeApp.logoutStore(); router.push('/')"
            title="Cerrar Sesión Tienda"
          >
            <LogOut class="w-3.5 h-3.5" />
          </button>
        </div>
      </div>
    </div>
  </nav>

  <!-- Mobile Drawer Overlay / Menu -->
  <Transition
    enter-active-class="transition duration-300 ease-out"
    enter-from-class="opacity-0"
    enter-to-class="opacity-100"
    leave-active-class="transition duration-200 ease-in"
    leave-from-class="opacity-100"
    leave-to-class="opacity-0"
  >
    <div 
      v-if="isMobileMenuOpen" 
      class="fixed inset-0 z-50 bg-black/60 backdrop-blur-xs flex justify-end"
      @click.self="isMobileMenuOpen = false"
    >
      <div class="w-80 h-full bg-zinc-900 text-white flex flex-col shadow-2xl">
        <div class="p-8 border-b border-white/10 flex justify-between items-center">
          <h2 class="text-3xl font-black tracking-tighter uppercase">Menú</h2>
          <button @click="isMobileMenuOpen = false" class="text-zinc-400 hover:text-white">
            <X class="w-6 h-6" />
          </button>
        </div>
        <div class="flex-1 p-4 space-y-2 overflow-y-auto">
          <button 
            @click="navigateMobile('/')" 
            class="w-full justify-start h-14 text-lg font-bold gap-4 hover:bg-white/10 text-white flex items-center px-4 rounded-xl cursor-pointer"
          >
            <Home class="w-6 h-6" /> Inicio
          </button>
          <button 
            @click="navigateMobile('/customer-registration')" 
            class="w-full justify-start h-14 text-lg font-bold gap-4 hover:bg-white/10 text-white flex items-center px-4 rounded-xl cursor-pointer"
          >
            <User class="w-6 h-6" /> Perfil Cliente
          </button>
          <button 
            @click="navigateMobile('/my-purchases')" 
            class="w-full justify-start h-14 text-lg font-bold gap-4 hover:bg-white/10 text-white flex items-center px-4 rounded-xl cursor-pointer"
          >
            <ShoppingBag class="w-6 h-6" /> Mis Compras
          </button>
          <button 
            @click="navigateMobile('/wishlist')" 
            class="w-full justify-start h-14 text-lg font-bold gap-4 hover:bg-white/10 text-white flex items-center px-4 rounded-xl cursor-pointer"
          >
            <Heart class="w-6 h-6" /> Mi Lista de Deseos {{ storeApp.wishlistCount > 0 ? `(${storeApp.wishlistCount})` : '' }}
          </button>
          <button 
            @click="navigateMobile('/compare')" 
            class="w-full justify-start h-14 text-lg font-bold gap-4 hover:bg-white/10 text-white flex items-center px-4 rounded-xl cursor-pointer"
          >
            <Scale class="w-6 h-6" /> Comparador {{ storeApp.compareCount > 0 ? `(${storeApp.compareCount})` : '' }}
          </button>
          <div class="h-px bg-white/10 my-4" />
          <button 
            v-if="!storeApp.store"
            @click="navigateMobile('/store-login')" 
            class="w-full justify-start h-14 text-lg font-bold gap-4 hover:bg-white/10 text-emerald-400 flex items-center px-4 rounded-xl cursor-pointer"
          >
            <StoreIcon class="w-6 h-6" /> Acceso Tienda (Login)
          </button>
          <button 
            @click="navigateMobile('/store-registration')" 
            class="w-full justify-start h-14 text-lg font-bold gap-4 hover:bg-white/10 text-white flex items-center px-4 rounded-xl cursor-pointer"
          >
            <StoreIcon class="w-6 h-6" /> Registro Tienda
          </button>
          <div v-if="storeApp.store" class="space-y-2">
            <button 
              @click="navigateMobile('/store-profile')" 
              class="w-full justify-start h-14 text-lg font-bold gap-4 hover:bg-white/10 text-indigo-400 flex items-center px-4 rounded-xl cursor-pointer"
            >
              <Settings class="w-6 h-6" /> Editar Perfil Tienda
            </button>
            <button 
              @click="navigateMobile('/analytics')" 
              class="w-full justify-start h-14 text-lg font-bold gap-4 hover:bg-white/10 text-white flex items-center px-4 rounded-xl cursor-pointer"
            >
              <BarChart3 class="w-6 h-6" /> Analítica
            </button>
            <button 
              @click="navigateMobile('/logistics')" 
              class="w-full justify-start h-14 text-lg font-bold gap-4 hover:bg-white/10 text-white flex items-center px-4 rounded-xl cursor-pointer"
            >
              <Truck class="w-6 h-6" /> Logística
            </button>
            <button 
              @click="navigateMobile('/inventory')" 
              class="w-full justify-start h-14 text-lg font-bold gap-4 hover:bg-white/10 text-white flex items-center px-4 rounded-xl cursor-pointer"
            >
              <Package class="w-6 h-6" /> Inventario
            </button>
            <button 
              @click="navigateMobile('/product-create')" 
              class="w-full justify-start h-14 text-lg font-bold gap-4 hover:bg-white/10 text-white flex items-center px-4 rounded-xl cursor-pointer"
            >
              <Plus class="w-6 h-6" /> Crear Producto
            </button>
            <button 
              @click="handleStoreLogoutMobile" 
              class="w-full justify-start h-14 text-lg font-bold gap-4 hover:bg-rose-500/20 text-rose-400 flex items-center px-4 rounded-xl cursor-pointer"
            >
              <LogOut class="w-6 h-6" /> Cerrar Sesión Tienda
            </button>
          </div>
        </div>
      </div>
    </div>
  </Transition>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useStoreApp } from '@/stores/storeApp';
import { 
  Home, Search, Camera, Image as ImageIcon, Loader2, Heart, ShoppingCart, 
  Menu, ShoppingBag, Scale, User, UserCheck, Store as StoreIcon, BarChart3, Truck, Package, Plus, X, Sparkles, LogOut, Settings 
} from 'lucide-vue-next';

const route = useRoute();
const router = useRouter();
const storeApp = useStoreApp();

const cameraInputRef = ref<HTMLInputElement | null>(null);
const fileInputRef = ref<HTMLInputElement | null>(null);
const isMobileMenuOpen = ref(false);

const goHome = () => {
  router.push('/');
};

const onSearchInput = () => {
  if (route.path !== '/' && !route.path.startsWith('/category')) {
    router.push('/');
  }
};

const handleVisualSearch = async (e: Event) => {
  const target = e.target as HTMLInputElement;
  const file = target.files?.[0];
  if (!file) return;
  await storeApp.performVisualSearch(file);
  if (route.path !== '/') {
    router.push('/');
  }
};

const navigateMobile = (path: string) => {
  isMobileMenuOpen.value = false;
  router.push(path);
};

const handleStoreLogoutMobile = () => {
  isMobileMenuOpen.value = false;
  storeApp.logoutStore();
  router.push('/');
};
</script>
