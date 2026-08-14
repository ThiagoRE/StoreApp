<template>
  <div class="max-w-4xl mx-auto p-6 space-y-8">
    <div class="flex items-center justify-between">
      <div class="space-y-1">
        <h1 class="text-4xl font-black tracking-tighter uppercase text-zinc-900">Mis Compras</h1>
        <p class="text-zinc-500 font-medium">Historial completo de tus compras y valoraciones realizadas.</p>
      </div>
      <div v-if="storeApp.customer" class="text-right hidden sm:block">
        <p class="text-xs font-extrabold text-zinc-900">{{ storeApp.customer.name }}</p>
        <p class="text-[11px] text-zinc-500">{{ storeApp.customer.email }}</p>
      </div>
    </div>

    <!-- 1. SI NO ESTÁ AUTENTICADO -->
    <div v-if="!storeApp.customer" class="py-20 text-center space-y-6 border border-zinc-200/80 rounded-[2.5rem] bg-zinc-50/50 p-8 shadow-sm">
      <div class="w-20 h-20 bg-zinc-900 text-white rounded-full flex items-center justify-center mx-auto">
        <User class="w-10 h-10" />
      </div>
      <div class="space-y-2 max-w-md mx-auto">
        <h3 class="text-2xl font-black uppercase text-zinc-900 tracking-tight">Acceso Privado</h3>
        <p class="text-xs text-zinc-500 font-medium leading-relaxed">
          Para ver el historial exclusivo de tus compras y el estado en tiempo real de tus envíos, por favor inicia sesión con tu usuario.
        </p>
      </div>
      <button 
        @click="router.push('/customer-registration')" 
        class="rounded-full bg-zinc-900 text-white px-8 py-3.5 font-bold text-xs uppercase tracking-widest hover:bg-zinc-800 cursor-pointer shadow-md transition-all inline-flex items-center gap-2"
      >
        <LogIn class="w-4 h-4" /> Iniciar Sesión / Registrarse
      </button>
    </div>

    <!-- 2. SI ESTÁ AUTENTICADO PERO NO TIENE COMPRAS -->
    <div v-else-if="filteredOrders.length === 0" class="py-20 text-center space-y-6 border border-dashed border-zinc-200 rounded-[2.5rem] bg-zinc-50">
      <div class="w-24 h-24 bg-zinc-100 rounded-full flex items-center justify-center mx-auto">
        <ShoppingBag class="w-10 h-10 text-zinc-300" />
      </div>
      <p class="text-zinc-400 font-bold uppercase tracking-widest text-xs">Aún no has realizado compras con esta cuenta</p>
      <button 
        @click="router.push('/')" 
        class="rounded-full bg-zinc-900 text-white px-8 py-3 font-bold text-xs uppercase tracking-widest hover:bg-zinc-800 cursor-pointer"
      >
        Ir al catálogo
      </button>
    </div>

    <!-- 3. LISTADO DE COMPRAS AISLADAS POR USUARIO -->
    <div v-else class="space-y-8">
      <div 
        v-for="order in filteredOrders" 
        :key="order.id" 
        class="bg-white border border-zinc-100 rounded-[2.5rem] shadow-sm overflow-hidden pb-6"
      >
        <div class="bg-zinc-50 px-8 py-5 border-b border-zinc-100 flex flex-col sm:flex-row justify-between gap-4">
          <div class="flex flex-wrap gap-x-8 gap-y-2">
            <div>
              <p class="text-[10px] font-black uppercase text-zinc-400 tracking-widest">Pedido Realizado</p>
              <p class="text-sm font-bold text-zinc-700 flex items-center gap-1.5 pt-0.5">
                <Calendar class="w-3.5 h-3.5" /> {{ order.date }}
              </p>
            </div>
            <div>
              <p class="text-[10px] font-black uppercase text-zinc-400 tracking-widest">Total</p>
              <p class="text-sm font-black text-zinc-900 pt-0.5">${{ order.total.toLocaleString() }}</p>
            </div>
            <div>
              <p class="text-[10px] font-black uppercase text-zinc-400 tracking-widest">Estado</p>
              <span class="inline-block bg-zinc-200/80 text-zinc-800 font-bold text-[10px] uppercase tracking-widest mt-0.5 px-3 py-0.5 rounded-full">
                {{ order.status }}
              </span>
            </div>
          </div>
          <div class="sm:text-right">
            <p class="text-[10px] font-black uppercase text-zinc-400 tracking-widest">Identificador</p>
            <p class="text-sm font-black text-zinc-900 pt-0.5">{{ order.id }}</p>
          </div>
        </div>

        <div class="px-8 pt-6 divide-y divide-zinc-100">
          <div 
            v-for="item in order.items" 
            :key="item.productId" 
            class="py-6 flex flex-col md:flex-row justify-between items-start gap-6 first:pt-0 last:pb-0"
          >
            <div class="flex gap-4">
              <div class="w-16 h-20 bg-zinc-100 rounded-xl overflow-hidden flex-shrink-0 border border-zinc-200/50">
                <img 
                  :src="getItemImage(item)" 
                  alt="" 
                  class="w-full h-full object-cover"
                />
              </div>
              <div class="space-y-1">
                <h4 class="font-extrabold text-zinc-900">{{ item.description }}</h4>
                <p class="text-xs text-zinc-400 font-medium uppercase tracking-widest">
                  Precio Unitario: ${{ item.price.toLocaleString() }} • Cantidad: {{ item.quantity }}
                </p>
                <button 
                  @click="viewProductDetails(item.productId)"
                  class="p-0 h-auto text-zinc-650 hover:text-zinc-900 hover:underline font-bold text-xs uppercase tracking-wider flex items-center gap-1 pt-2 cursor-pointer border-none bg-transparent"
                >
                  Ver detalles del producto <ArrowUpRight class="w-3.5 h-3.5" />
                </button>
              </div>
            </div>

            <div class="w-full md:w-80 border border-zinc-100 p-5 rounded-2xl bg-zinc-50/50">
              <SuccessReviewRow 
                :item="item"
                :is-reviewed="isReviewed(item.productId)"
                @add-review="(rating, comment) => storeApp.addReview(item.productId, rating, comment)"
              />
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { useStoreApp } from '@/stores/storeApp';
import SuccessReviewRow from '@/components/SuccessReviewRow.vue';
import { ShoppingBag, Calendar, ArrowUpRight, User, LogIn } from 'lucide-vue-next';

const router = useRouter();
const storeApp = useStoreApp();

const filteredOrders = computed(() => {
  if (!storeApp.customer?.email) return [];
  const cleanEmail = storeApp.customer.email.toLowerCase().trim();
  return storeApp.completedOrders.filter(o => {
    if (!o.customerEmail) return true;
    return o.customerEmail.toLowerCase().trim() === cleanEmail;
  });
});

onMounted(() => {
  if (storeApp.products.length === 0) {
    storeApp.fetchProducts();
  }
  if (storeApp.customer?.email) {
    storeApp.fetchCustomerOrders(storeApp.customer.email);
  }
});

const isReviewed = (productId: string) => {
  return storeApp.reviews.some(r => r.productId === productId && r.customerName === (storeApp.customer?.name || 'Cliente Registrado'));
};

const viewProductDetails = (productId: string) => {
  const prod = storeApp.products.find(p => p.id === productId);
  if (prod) {
    storeApp.selectedProduct = prod;
    router.push({ name: 'product-detail', params: { id: productId } });
  }
};

const getItemImage = (item: any) => {
  if (item.image) return item.image;
  const prod = storeApp.products.find(p => p.id === item.productId);
  return prod?.images?.[0] || `https://picsum.photos/seed/${item.productId}/150/200`;
};
</script>
