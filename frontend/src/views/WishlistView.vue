<template>
  <div class="max-w-5xl mx-auto p-6 space-y-8">
    <!-- Header -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div class="space-y-1">
        <button 
          @click="router.push('/')"
          class="flex items-center gap-1 text-xs font-black uppercase tracking-widest text-zinc-400 hover:text-zinc-950 transition-colors mb-2 focus:outline-none cursor-pointer"
        >
          <ArrowLeft class="w-3.5 h-3.5" /> Volver al catálogo
        </button>
        <div class="flex items-center gap-3">
          <h1 class="text-4xl font-black tracking-tighter uppercase flex items-center gap-2">
            Mi Lista de Deseos
          </h1>
          <span class="bg-red-500 text-white font-extrabold px-3 py-1 rounded-full text-xs">
            {{ wishlistProducts.length }} {{ wishlistProducts.length === 1 ? 'ARTÍCULO' : 'ARTÍCULOS' }}
          </span>
        </div>
        <p class="text-zinc-500 text-sm">Guarda los artículos que más te gustan y pásalos al carrito cuando estés listo.</p>
      </div>
    </div>

    <div v-if="wishlistProducts.length === 0" class="py-24 text-center space-y-6 bg-zinc-50 border border-zinc-100 rounded-[2.5rem] p-8 shadow-sm">
      <div class="w-20 h-20 bg-red-50 text-red-500 rounded-full flex items-center justify-center mx-auto shadow-md border border-red-100">
        <Heart class="w-8 h-8" />
      </div>
      <div class="space-y-2 max-w-sm mx-auto">
        <p class="text-zinc-900 font-extrabold text-xl uppercase tracking-tight">Tu lista está vacía</p>
        <p class="text-zinc-500 text-sm">No has agregado ningún artículo a tu lista de deseos todavía. ¡Explora el catálogo y guarda tus favoritos!</p>
      </div>
      <button 
        @click="router.push('/')" 
        class="rounded-full bg-zinc-900 text-white px-8 py-4 font-black uppercase text-xs tracking-widest hover:bg-zinc-800 transition-all shadow-md cursor-pointer"
      >
        Explorar Catálogo
      </button>
    </div>

    <div v-else class="grid grid-cols-1 md:grid-cols-2 gap-8">
      <div
        v-for="product in wishlistProducts"
        :key="product.id"
        class="bg-white border border-zinc-100 rounded-3xl p-5 shadow-sm hover:shadow-xl transition-all duration-300 flex flex-col sm:flex-row gap-6 relative group"
      >
        <!-- Photo area -->
        <div 
          @click="onSelectProduct(product)"
          class="w-full sm:w-32 aspect-[3/4] bg-zinc-50 rounded-2xl overflow-hidden flex-shrink-0 cursor-pointer relative"
        >
          <img 
            :src="product.images[0] || `https://picsum.photos/seed/${product.id}/300/400`" 
            :alt="product.description" 
            class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
          />
          <div v-if="product.discount > 0" class="absolute top-2 left-2 z-10">
            <span class="bg-rose-500 text-white font-black px-2 py-0.5 rounded-full text-[10px] shadow-sm">
              -{{ product.discount }}%
            </span>
          </div>
          <div class="absolute bottom-2 left-2 z-10 flex gap-1">
            <HechoEnColombiaSeal v-if="product.hechoEnColombia" class-name="w-8 h-8 bg-white/90 backdrop-blur-md rounded-full shadow-md" />
            <ImportadoSeal v-if="product.importado" class-name="w-8 h-8 bg-white/90 backdrop-blur-md rounded-full shadow-md" />
          </div>
        </div>

        <!-- Details area -->
        <div class="flex-1 flex flex-col justify-between space-y-4">
          <div class="space-y-1">
            <div class="flex justify-between items-start gap-2">
              <span class="text-[10px] font-black uppercase tracking-widest text-zinc-400">
                {{ product.type }} • {{ product.category }}
              </span>
              <button 
                @click="storeApp.toggleWishlist(product.id)"
                class="text-zinc-300 hover:text-red-500 hover:bg-red-50 rounded-full w-8 h-8 flex items-center justify-center cursor-pointer transition-colors"
                title="Eliminar de la lista"
              >
                <Trash2 class="w-4 h-4" />
              </button>
            </div>

            <h3 
              @click="onSelectProduct(product)"
              class="font-bold text-base text-zinc-900 group-hover:text-zinc-600 transition-colors cursor-pointer leading-tight"
            >
              {{ product.description }}
            </h3>

            <!-- Pricing -->
            <div class="flex items-center gap-2 pt-1">
              <span class="font-black text-lg text-zinc-950">
                ${{ product.discountedPrice.toLocaleString() }}
              </span>
              <span v-if="product.discount > 0" class="text-xs text-zinc-400 line-through">
                ${{ product.price.toLocaleString() }}
              </span>
            </div>
          </div>

          <!-- Size Selector -->
          <div v-if="product.sizes && product.sizes.length > 0" class="space-y-1.5">
            <label class="text-[10px] font-black uppercase tracking-widest text-zinc-400 block">
              Selecciona tu Talla
            </label>
            <div class="flex flex-wrap gap-1.5">
              <button
                v-for="s in product.sizes"
                :key="s.id"
                @click="selectedSizes[product.id] = s.size"
                :disabled="s.stock === 0"
                :class="[
                  'px-3 py-1 text-xs rounded-lg font-bold border transition-all cursor-pointer',
                  s.stock === 0
                    ? 'bg-zinc-50 text-zinc-300 border-zinc-150 line-through cursor-not-allowed'
                    : (selectedSizes[product.id] || product.sizes[0]?.size) === s.size
                      ? 'bg-zinc-900 border-zinc-900 text-white shadow-sm'
                      : 'bg-white border-zinc-200 text-zinc-700 hover:border-zinc-300 hover:bg-zinc-50'
                ]"
              >
                {{ s.size }}
              </button>
            </div>
            <p v-if="selectedSizes[product.id] || product.sizes[0]?.size" class="text-[10px] text-zinc-400 flex items-center gap-1">
              <span v-if="getSizeStock(product, selectedSizes[product.id] || product.sizes[0]?.size) === 0" class="text-red-500 font-bold">
                Agotado
              </span>
              <span v-else-if="getSizeStock(product, selectedSizes[product.id] || product.sizes[0]?.size) < 5" class="text-amber-600 font-bold">
                ¡Sólo quedan {{ getSizeStock(product, selectedSizes[product.id] || product.sizes[0]?.size) }} disponibles!
              </span>
              <span v-else>
                Disponibilidad: {{ getSizeStock(product, selectedSizes[product.id] || product.sizes[0]?.size) }} unidades
              </span>
            </p>
          </div>

          <!-- Move to Cart button -->
          <div class="pt-2">
            <button
              @click="handleMoveToCart(product)"
              :disabled="getSizeStock(product, selectedSizes[product.id] || product.sizes[0]?.size) === 0 && product.sizes.length > 0"
              class="w-full rounded-xl bg-zinc-900 hover:bg-zinc-800 text-white font-black text-[10px] tracking-widest uppercase py-2.5 h-9 gap-2 transition-all shadow-sm flex items-center justify-center cursor-pointer disabled:opacity-50"
            >
              <ShoppingCart class="w-3.5 h-3.5" />
              Mover al Carrito
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue';
import { useRouter } from 'vue-router';
import { useStoreApp } from '@/stores/storeApp';
import HechoEnColombiaSeal from '@/components/HechoEnColombiaSeal.vue';
import ImportadoSeal from '@/components/ImportadoSeal.vue';
import { Heart, Trash2, ShoppingCart, ArrowLeft } from 'lucide-vue-next';
import type { Product } from '@/types';

const router = useRouter();
const storeApp = useStoreApp();

const selectedSizes = ref<Record<string, string>>({});

const wishlistProducts = computed(() => {
  return storeApp.products.filter(p => storeApp.wishlist.includes(p.id));
});

const getSizeStock = (product: Product, size: string) => {
  return product.sizes.find(s => s.size === size)?.stock || 0;
};

const handleMoveToCart = (product: Product) => {
  const size = selectedSizes.value[product.id] || (product.sizes[0]?.size || 'U');
  storeApp.addToCart({
    product,
    size,
    quantity: 1
  });
  storeApp.toggleWishlist(product.id);
};

const onSelectProduct = (product: Product) => {
  storeApp.selectedProduct = product;
  router.push({ name: 'product-detail', params: { id: product.id } });
};
</script>
