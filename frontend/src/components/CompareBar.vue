<template>
  <Transition
    enter-active-class="transition transform duration-300 ease-out"
    enter-from-class="translate-y-full opacity-0"
    enter-to-class="translate-y-0 opacity-100"
    leave-active-class="transition transform duration-200 ease-in"
    leave-from-class="translate-y-0 opacity-100"
    leave-to-class="translate-y-full opacity-0"
  >
    <div 
      v-if="storeApp.selectedCompareIds.length > 0 && route.path !== '/compare'"
      class="fixed bottom-20 left-4 right-4 md:bottom-6 md:left-auto md:right-8 z-50 md:w-[450px]"
    >
      <div class="bg-zinc-950/95 backdrop-blur-md text-white rounded-[2rem] p-5 shadow-[0_20px_50px_rgba(0,0,0,0.3)] border border-white/10 flex flex-col gap-4">
        <div class="flex justify-between items-center">
          <div class="flex items-center gap-2">
            <Scale class="w-4 h-4 text-zinc-400 animate-spin" style="animation-duration: 8s" />
            <span class="text-[10px] font-black uppercase tracking-widest text-zinc-300">
              Comparador de Productos ({{ storeApp.selectedCompareIds.length }}/2)
            </span>
          </div>
          <button 
            @click="storeApp.clearCompare"
            class="text-zinc-500 hover:text-white text-[10px] font-black uppercase tracking-widest transition-colors hover:underline select-none cursor-pointer"
          >
            Vaciar
          </button>
        </div>

        <div class="flex gap-3">
          <template v-for="id in storeApp.selectedCompareIds" :key="id">
            <div 
              v-if="getProduct(id)" 
              class="flex-1 flex items-center gap-2.5 p-2 bg-white/5 rounded-xl border border-white/5 relative group"
            >
              <div class="w-10 h-12 bg-white/10 rounded-lg overflow-hidden shrink-0">
                <img 
                  :src="getProduct(id)?.images[0] || `https://picsum.photos/seed/${getProduct(id)?.id}/100/120`" 
                  alt="" 
                  class="w-full h-full object-cover" 
                />
              </div>
              <div class="overflow-hidden min-w-0 pr-6">
                <p class="text-[11px] font-black text-white truncate uppercase">{{ getProduct(id)?.description }}</p>
                <p class="text-[9px] font-bold text-zinc-400 uppercase tracking-wider">{{ getProduct(id)?.type }}</p>
              </div>
              <button
                @click="storeApp.removeCompareId(id)"
                class="absolute right-2 top-1/2 -translate-y-1/2 w-5 h-5 rounded-full bg-white/15 hover:bg-rose-600 hover:text-white flex items-center justify-center transition-all opacity-0 group-hover:opacity-100 md:opacity-100 cursor-pointer"
              >
                <X class="w-3 h-3" />
              </button>
            </div>
          </template>

          <div 
            v-if="storeApp.selectedCompareIds.length < 2"
            class="flex-1 border-2 border-dashed border-white/10 rounded-xl flex items-center justify-center p-2 text-zinc-500 text-center text-[10px] font-semibold h-[56px] uppercase tracking-widest"
          >
            + Elige otro
          </div>
        </div>

        <button
          @click="router.push('/compare')"
          :disabled="storeApp.selectedCompareIds.length === 0"
          class="w-full h-11 rounded-xl bg-white text-zinc-950 font-black uppercase text-[10px] tracking-widest hover:bg-zinc-200 transition-all shadow-md select-none cursor-pointer disabled:opacity-50"
        >
          Comparar {{ storeApp.selectedCompareIds.length }} Artículos
        </button>
      </div>
    </div>
  </Transition>
</template>

<script setup lang="ts">
import { useRoute, useRouter } from 'vue-router';
import { useStoreApp } from '@/stores/storeApp';
import { Scale, X } from 'lucide-vue-next';

const route = useRoute();
const router = useRouter();
const storeApp = useStoreApp();

const getProduct = (id: string) => {
  return storeApp.products.find(p => p.id === id);
};
</script>
