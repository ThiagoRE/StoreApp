<template>
  <div class="md:hidden">
    <!-- Bottom Tab Bar -->
    <nav class="fixed bottom-0 left-0 right-0 z-40 bg-white/95 backdrop-blur-md border-t border-zinc-200/80 shadow-2xl px-2 py-1.5 pb-[max(0.5rem,env(safe-area-inset-bottom))] flex items-center justify-around">
      
      <!-- Tab 1: Inicio -->
      <button 
        @click="navigate('/')"
        :class="[
          'flex flex-col items-center justify-center py-1 px-3 rounded-2xl transition-all duration-200 cursor-pointer relative',
          isActive('/') ? 'text-zinc-950 font-black scale-105' : 'text-zinc-400 hover:text-zinc-600 font-medium'
        ]"
      >
        <Home :class="['w-5 h-5 transition-transform', isActive('/') ? 'stroke-[2.5px] -translate-y-0.5' : 'stroke-[1.75px]']" />
        <span class="text-[10px] tracking-tight mt-0.5">Inicio</span>
        <span v-if="isActive('/')" class="absolute -bottom-1 w-1.5 h-1.5 bg-zinc-900 rounded-full"></span>
      </button>

      <!-- Tab 2: Categorías / Explorar -->
      <button 
        @click="navigate('/category')"
        :class="[
          'flex flex-col items-center justify-center py-1 px-3 rounded-2xl transition-all duration-200 cursor-pointer relative',
          isActive('/category') ? 'text-zinc-950 font-black scale-105' : 'text-zinc-400 hover:text-zinc-600 font-medium'
        ]"
      >
        <Grid :class="['w-5 h-5 transition-transform', isActive('/category') ? 'stroke-[2.5px] -translate-y-0.5' : 'stroke-[1.75px]']" />
        <span class="text-[10px] tracking-tight mt-0.5">Categorías</span>
        <span v-if="isActive('/category')" class="absolute -bottom-1 w-1.5 h-1.5 bg-zinc-900 rounded-full"></span>
      </button>

      <!-- Tab 3: Lista de Deseos -->
      <button 
        @click="navigate('/wishlist')"
        :class="[
          'flex flex-col items-center justify-center py-1 px-3 rounded-2xl transition-all duration-200 cursor-pointer relative',
          isActive('/wishlist') ? 'text-rose-600 font-black scale-105' : 'text-zinc-400 hover:text-zinc-600 font-medium'
        ]"
      >
        <div class="relative">
          <Heart :class="[
            'w-5 h-5 transition-transform', 
            isActive('/wishlist') ? 'fill-rose-500 text-rose-500 stroke-[2.5px] -translate-y-0.5' : 'stroke-[1.75px]',
            storeApp.wishlistCount > 0 ? 'text-rose-500' : ''
          ]" />
          <span 
            v-if="storeApp.wishlistCount > 0"
            class="absolute -top-1.5 -right-2 bg-rose-500 text-white text-[9px] font-black w-4 h-4 rounded-full flex items-center justify-center shadow-xs border border-white"
          >
            {{ storeApp.wishlistCount > 9 ? '9+' : storeApp.wishlistCount }}
          </span>
        </div>
        <span class="text-[10px] tracking-tight mt-0.5">Deseos</span>
        <span v-if="isActive('/wishlist')" class="absolute -bottom-1 w-1.5 h-1.5 bg-rose-500 rounded-full"></span>
      </button>

      <!-- Tab 4: Carrito de Compras -->
      <button 
        @click="navigate('/cart')"
        :class="[
          'flex flex-col items-center justify-center py-1 px-3 rounded-2xl transition-all duration-200 cursor-pointer relative',
          isActive('/cart') ? 'text-zinc-950 font-black scale-105' : 'text-zinc-400 hover:text-zinc-600 font-medium'
        ]"
      >
        <div class="relative">
          <ShoppingCart :class="['w-5 h-5 transition-transform', isActive('/cart') ? 'stroke-[2.5px] -translate-y-0.5 text-zinc-950' : 'stroke-[1.75px]']" />
          <span 
            v-if="storeApp.cartCount > 0"
            class="absolute -top-1.5 -right-2 bg-zinc-950 text-white text-[9px] font-black w-4 h-4 rounded-full flex items-center justify-center shadow-xs border border-white"
          >
            {{ storeApp.cartCount > 9 ? '9+' : storeApp.cartCount }}
          </span>
        </div>
        <span class="text-[10px] tracking-tight mt-0.5">Carrito</span>
        <span v-if="isActive('/cart')" class="absolute -bottom-1 w-1.5 h-1.5 bg-zinc-900 rounded-full"></span>
      </button>

      <!-- Tab 5: Mi Cuenta / Menú Vendedor -->
      <button 
        @click="toggleAccountMenu"
        :class="[
          'flex flex-col items-center justify-center py-1 px-3 rounded-2xl transition-all duration-200 cursor-pointer relative',
          isAccountActive ? 'text-zinc-950 font-black scale-105' : 'text-zinc-400 hover:text-zinc-600 font-medium'
        ]"
      >
        <div class="relative">
          <UserCheck v-if="storeApp.customer || storeApp.store" class="w-5 h-5 text-emerald-600 stroke-[2.2px] -translate-y-0.5" />
          <User v-else :class="['w-5 h-5 transition-transform', isAccountActive ? 'stroke-[2.5px] -translate-y-0.5' : 'stroke-[1.75px]']" />
        </div>
        <span class="text-[10px] tracking-tight mt-0.5">
          {{ storeApp.store ? 'Tienda' : storeApp.customer ? 'Perfil' : 'Cuenta' }}
        </span>
        <span v-if="isAccountActive" class="absolute -bottom-1 w-1.5 h-1.5 bg-emerald-600 rounded-full"></span>
      </button>

    </nav>

    <!-- Drawer Modal para Opciones de Cuenta / Vendedor en Móvil -->
    <Transition
      enter-active-class="transition duration-300 ease-out"
      enter-from-class="opacity-0 translate-y-full"
      enter-to-class="opacity-100 translate-y-0"
      leave-active-class="transition duration-200 ease-in"
      leave-from-class="opacity-100 translate-y-0"
      leave-to-class="opacity-0 translate-y-full"
    >
      <div 
        v-if="isAccountSheetOpen" 
        class="fixed inset-0 z-50 bg-black/50 backdrop-blur-xs flex flex-col justify-end"
        @click.self="isAccountSheetOpen = false"
      >
        <div class="bg-white rounded-t-3xl p-6 shadow-2xl space-y-4 max-h-[85vh] overflow-y-auto pb-[max(2rem,env(safe-area-inset-bottom))]">
          <div class="w-12 h-1.5 bg-zinc-200 rounded-full mx-auto mb-2"></div>
          
          <div class="flex justify-between items-center pb-2 border-b border-zinc-100">
            <div>
              <h3 class="text-lg font-black text-zinc-900">
                {{ storeApp.store ? storeApp.store.brandName : storeApp.customer ? storeApp.customer.name : 'Mi Perfil & Servicios' }}
              </h3>
              <p class="text-xs text-zinc-500">
                {{ storeApp.store ? 'Gestión de Tienda Vendedor' : storeApp.customer ? storeApp.customer.email : 'Accede a tus pedidos y configuración' }}
              </p>
            </div>
            <button @click="isAccountSheetOpen = false" class="p-2 rounded-full text-zinc-400 hover:bg-zinc-100 cursor-pointer">
              <X class="w-5 h-5" />
            </button>
          </div>

          <!-- Opciones Comunes de Cliente -->
          <div class="space-y-2">
            <button 
              @click="navigateSheet('/customer-registration')" 
              class="w-full h-12 flex items-center justify-between px-4 bg-zinc-50 hover:bg-zinc-100 rounded-2xl text-sm font-semibold text-zinc-800 transition-colors cursor-pointer"
            >
              <span class="flex items-center gap-3"><User class="w-5 h-5 text-zinc-600" /> Perfil de Cliente</span>
              <span class="text-xs font-bold text-zinc-400">Ver</span>
            </button>

            <button 
              @click="navigateSheet('/my-purchases')" 
              class="w-full h-12 flex items-center justify-between px-4 bg-zinc-50 hover:bg-zinc-100 rounded-2xl text-sm font-semibold text-zinc-800 transition-colors cursor-pointer"
            >
              <span class="flex items-center gap-3"><ShoppingBag class="w-5 h-5 text-zinc-600" /> Mis Compras / Pedidos</span>
              <span class="text-xs font-bold text-zinc-400">Historial</span>
            </button>

            <button 
              @click="navigateSheet('/compare')" 
              class="w-full h-12 flex items-center justify-between px-4 bg-zinc-50 hover:bg-zinc-100 rounded-2xl text-sm font-semibold text-zinc-800 transition-colors cursor-pointer"
            >
              <span class="flex items-center gap-3"><Scale class="w-5 h-5 text-zinc-600" /> Comparador de Productos</span>
              <span v-if="storeApp.compareCount > 0" class="px-2 py-0.5 text-xs font-black bg-zinc-900 text-white rounded-full">
                {{ storeApp.compareCount }}
              </span>
            </button>
          </div>

          <!-- Sección Exclusiva Vendedor -->
          <div class="pt-2">
            <div class="text-xs font-black uppercase tracking-wider text-emerald-800 bg-emerald-50 px-3 py-1.5 rounded-lg mb-2 inline-block">
              Panel Vendedor / Tienda
            </div>

            <div v-if="storeApp.store" class="space-y-2">
              <button 
                @click="navigateSheet('/ai-trends')" 
                class="w-full h-12 flex items-center gap-3 px-4 bg-emerald-50/50 hover:bg-emerald-50 rounded-2xl text-sm font-bold text-emerald-900 border border-emerald-100 cursor-pointer"
              >
                <Sparkles class="w-5 h-5 text-indigo-600" /> Tendencias IA & Protección IP
              </button>

              <button 
                @click="navigateSheet('/analytics')" 
                class="w-full h-12 flex items-center gap-3 px-4 bg-emerald-50/50 hover:bg-emerald-50 rounded-2xl text-sm font-semibold text-emerald-900 border border-emerald-100 cursor-pointer"
              >
                <BarChart3 class="w-5 h-5 text-emerald-600" /> Analítica y Ventas
              </button>

              <button 
                @click="navigateSheet('/logistics')" 
                class="w-full h-12 flex items-center gap-3 px-4 bg-emerald-50/50 hover:bg-emerald-50 rounded-2xl text-sm font-semibold text-emerald-900 border border-emerald-100 cursor-pointer"
              >
                <Truck class="w-5 h-5 text-emerald-600" /> Logística y Envíos
              </button>

              <button 
                @click="navigateSheet('/inventory')" 
                class="w-full h-12 flex items-center gap-3 px-4 bg-emerald-50/50 hover:bg-emerald-50 rounded-2xl text-sm font-semibold text-emerald-900 border border-emerald-100 cursor-pointer"
              >
                <Package class="w-5 h-5 text-emerald-600" /> Inventario de Productos
              </button>

              <button 
                @click="navigateSheet('/product-create')" 
                class="w-full h-12 flex items-center gap-3 px-4 bg-zinc-900 text-white hover:bg-zinc-800 rounded-2xl text-sm font-bold shadow-md cursor-pointer"
              >
                <Plus class="w-5 h-5" /> Publicar Nuevo Producto
              </button>

              <button 
                @click="handleLogoutStore" 
                class="w-full h-12 flex items-center gap-3 px-4 bg-rose-50 text-rose-600 hover:bg-rose-100 rounded-2xl text-sm font-semibold transition-colors mt-2 cursor-pointer"
              >
                <LogOut class="w-5 h-5" /> Cerrar Sesión de Tienda
              </button>
            </div>

            <div v-else class="space-y-2">
              <button 
                @click="navigateSheet('/store-login')" 
                class="w-full h-12 flex items-center justify-between px-4 bg-emerald-600 text-white hover:bg-emerald-700 rounded-2xl text-sm font-bold shadow-sm cursor-pointer"
              >
                <span class="flex items-center gap-3"><StoreIcon class="w-5 h-5" /> Acceso Vendedor</span>
                <span class="text-xs font-semibold underline">Iniciar Sesión</span>
              </button>

              <button 
                @click="navigateSheet('/store-registration')" 
                class="w-full h-12 flex items-center justify-between px-4 bg-zinc-100 hover:bg-zinc-200 text-zinc-900 rounded-2xl text-sm font-semibold cursor-pointer"
              >
                <span class="flex items-center gap-3"><StoreIcon class="w-5 h-5" /> Crear mi Tienda</span>
                <span class="text-xs font-bold text-zinc-500">Registrar</span>
              </button>
            </div>
          </div>

        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useStoreApp } from '@/stores/storeApp';
import { 
  Home, Grid, Heart, ShoppingCart, User, UserCheck, 
  ShoppingBag, Scale, Sparkles, BarChart3, Truck, Package, 
  Plus, Store as StoreIcon, LogOut, X 
} from 'lucide-vue-next';

const route = useRoute();
const router = useRouter();
const storeApp = useStoreApp();

const isAccountSheetOpen = ref(false);

const isActive = (path: string) => {
  if (path === '/') return route.path === '/';
  return route.path.startsWith(path);
};

const isAccountActive = computed(() => {
  return [
    '/customer-registration', '/store-login', '/store-registration', 
    '/analytics', '/logistics', '/inventory', '/product-create', '/ai-trends'
  ].some(p => route.path.startsWith(p));
});

const navigate = (path: string) => {
  isAccountSheetOpen.value = false;
  router.push(path);
};

const toggleAccountMenu = () => {
  isAccountSheetOpen.value = !isAccountSheetOpen.value;
};

const navigateSheet = (path: string) => {
  isAccountSheetOpen.value = false;
  router.push(path);
};

const handleLogoutStore = () => {
  isAccountSheetOpen.value = false;
  storeApp.logoutStore();
  router.push('/');
};
</script>
