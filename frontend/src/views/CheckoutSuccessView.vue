<template>
  <div class="max-w-2xl mx-auto p-6 space-y-8 text-center">
    <div class="space-y-4">
      <div class="w-24 h-24 bg-emerald-50 rounded-full flex items-center justify-center mx-auto text-emerald-500 shadow-xl border border-emerald-100">
        <CheckCircle class="w-12 h-12" />
      </div>
      <h1 class="text-4xl font-black tracking-tighter text-zinc-900 uppercase">¡Compra Completada!</h1>
      <p class="text-zinc-500 font-medium">Muchas gracias por confiar en StoreApp. Tu pedido se ha registrado con éxito.</p>
    </div>

    <div v-if="latestOrder" class="bg-zinc-50 rounded-[2rem] p-8 border border-zinc-100 space-y-6 text-left">
      <div class="flex justify-between items-center border-b border-zinc-200/60 pb-4">
        <div>
          <p class="text-[10px] font-black uppercase text-zinc-400 tracking-widest">Número de Pedido</p>
          <p class="font-bold text-zinc-900">{{ latestOrder.id }}</p>
        </div>
        <div class="text-right">
          <p class="text-[10px] font-black uppercase text-zinc-400 tracking-widest">Total Pagado</p>
          <p class="font-black text-zinc-900">${{ latestOrder.total.toLocaleString() }}</p>
        </div>
      </div>

      <div class="space-y-4">
        <h3 class="font-black text-xs uppercase tracking-widest text-zinc-400 flex items-center gap-2">
          <MessageSquareCode class="w-4 h-4 text-zinc-500" /> Valora tus productos comprados
        </h3>

        <div class="space-y-6">
          <div 
            v-for="item in latestOrder.items" 
            :key="item.productId" 
            class="p-6 bg-white border border-zinc-100 rounded-3xl shrink-0 flex flex-col md:flex-row justify-between gap-6"
          >
            <div class="flex gap-4">
              <div class="w-12 h-16 bg-zinc-100 rounded-xl overflow-hidden flex-shrink-0">
                <img :src="getItemImage(item.productId)" alt="" class="w-full h-full object-cover" />
              </div>
              <div>
                <h4 class="font-extrabold text-zinc-900 text-sm">{{ item.description }}</h4>
                <p class="text-[10px] text-zinc-400 font-medium uppercase tracking-widest">Precio: ${{ item.price.toLocaleString() }}</p>
              </div>
            </div>
            
            <div class="w-full md:w-80">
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

    <div class="flex flex-col sm:flex-row gap-4 justify-center">
      <button 
        @click="router.push('/')" 
        class="rounded-full bg-zinc-900 hover:bg-zinc-800 text-white px-8 h-12 uppercase tracking-widest font-bold text-xs cursor-pointer transition-colors"
      >
        Seguir Comprando
      </button>
      <button 
        @click="router.push('/my-purchases')" 
        class="rounded-full border border-zinc-200 hover:bg-zinc-50 px-8 h-12 uppercase tracking-widest font-bold text-xs text-zinc-600 hover:text-zinc-900 cursor-pointer transition-colors"
      >
        Ver Historial de Compras
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue';
import { useRouter } from 'vue-router';
import { useStoreApp } from '@/stores/storeApp';
import SuccessReviewRow from '@/components/SuccessReviewRow.vue';
import { CheckCircle, MessageSquareCode } from 'lucide-vue-next';

const router = useRouter();
const storeApp = useStoreApp();

const latestOrder = computed(() => storeApp.completedOrders[0]);

const isReviewed = (productId: string) => {
  return storeApp.reviews.some(r => r.productId === productId && r.customerName === (storeApp.customer?.name || 'Cliente Invitado'));
};

const getItemImage = (productId: string) => {
  const prod = storeApp.products.find(p => p.id === productId);
  return prod?.images[0] || `https://picsum.photos/seed/${productId}/100/150`;
};
</script>
