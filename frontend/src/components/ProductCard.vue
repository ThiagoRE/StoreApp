<template>
  <div
    @click="$emit('select', product)"
    class="group relative bg-white border border-zinc-200/80 rounded-2xl overflow-hidden cursor-pointer hover:shadow-xl hover:scale-102 transition-all duration-300 flex flex-col justify-between select-none"
  >
    <!-- Image aspect container -->
    <div class="relative aspect-[4/5] bg-zinc-100 overflow-hidden">
      <img 
        :src="product.images[0] || `https://picsum.photos/seed/${product.id}/400/500`" 
        :alt="product.description"
        class="w-full h-full object-cover group-hover:scale-108 transition-transform duration-500"
      />
      
      <!-- Dark gradient overlay -->
      <div class="absolute inset-0 bg-gradient-to-t from-black/80 via-transparent to-transparent opacity-60 group-hover:opacity-80 transition-opacity" />

      <!-- Origin Seals -->
      <div class="absolute top-2 left-2 flex flex-col gap-1 scale-75 origin-top-left z-10">
        <HechoEnColombiaSeal v-if="product.hechoEnColombia" class-name="w-8 h-8 bg-white/95 rounded-full shadow" />
        <ImportadoSeal v-if="product.importado" class-name="w-8 h-8 bg-white/95 rounded-full shadow" />
      </div>

      <!-- Top Right: Discount Badge & Wishlist Button -->
      <div class="absolute top-2 right-2 z-10 flex items-center gap-1.5">
        <span v-if="product.discount > 0" class="bg-rose-500 text-white font-black px-2 py-0.5 rounded-full text-[9px] uppercase tracking-wider shadow">
          -{{ product.discount }}%
        </span>

        <button
          v-if="showWishlist"
          @click.stop="$emit('toggle-wishlist', product.id)"
          class="w-7 h-7 rounded-full bg-white/90 backdrop-blur-md shadow flex items-center justify-center text-zinc-900 hover:bg-white hover:scale-110 active:scale-95 transition-all cursor-pointer"
          title="Favoritos"
        >
          <Heart 
            :class="[
              'w-3.5 h-3.5',
              isWishlisted ? 'fill-rose-500 text-rose-500' : 'text-zinc-650'
            ]" 
          />
        </button>
      </div>

      <!-- Category & Type Tag / Store Tag -->
      <div class="absolute bottom-2 left-2 right-2 z-10 flex items-center justify-between gap-1">
        <span class="bg-black/60 backdrop-blur-xs text-amber-300 font-extrabold px-2 py-0.5 rounded-md text-[8px] tracking-tight uppercase border border-amber-400/30 truncate">
          {{ product.category }} • {{ product.type }}
        </span>

        <span 
          v-if="showStore && (storeName || product.storeId)"
          @click.stop="$emit('select-store', product.storeId)"
          class="bg-black/60 backdrop-blur-xs text-white font-extrabold px-1.5 py-0.5 rounded-md text-[7.5px] tracking-tight uppercase border border-white/20 hover:bg-amber-400 hover:text-zinc-950 hover:border-amber-400 transition-colors cursor-pointer shrink-0 truncate max-w-[90px]"
          title="Ver tienda"
        >
          {{ storeName || product.storeId }}
        </span>
      </div>
    </div>

    <!-- Product Details -->
    <div class="p-3 space-y-1 bg-white flex-1 flex flex-col justify-between">
      <h3 class="text-xs font-black uppercase text-zinc-900 tracking-tight line-clamp-2 leading-tight group-hover:text-amber-600 transition-colors">
        {{ product.description }}
      </h3>

      <div class="flex items-baseline gap-1.5 pt-1">
        <span class="text-sm font-black text-zinc-900">
          ${{ product.discountedPrice.toLocaleString() }}
        </span>
        <span v-if="product.discount > 0" class="text-xs text-zinc-400 line-through font-medium">
          ${{ product.price.toLocaleString() }}
        </span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import HechoEnColombiaSeal from '@/components/HechoEnColombiaSeal.vue';
import ImportadoSeal from '@/components/ImportadoSeal.vue';
import { Heart } from 'lucide-vue-next';
import type { Product } from '@/types';

withDefaults(
  defineProps<{
    product: Product;
    showStore?: boolean;
    storeName?: string;
    showWishlist?: boolean;
    isWishlisted?: boolean;
  }>(),
  {
    showStore: false,
    storeName: '',
    showWishlist: false,
    isWishlisted: false,
  }
);

defineEmits<{
  (e: 'select', product: Product): void;
  (e: 'toggle-wishlist', productId: string): void;
  (e: 'select-store', storeId: string): void;
}>();
</script>
