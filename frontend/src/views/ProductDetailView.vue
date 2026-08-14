<template>
  <div v-if="product" class="max-w-7xl mx-auto p-6">
    <button 
      @click="goBack"
      class="mb-8 gap-2 rounded-full hover:bg-zinc-100 px-4 py-2 flex items-center text-sm font-bold text-zinc-700 cursor-pointer transition-colors"
    >
      <ChevronLeft class="w-5 h-5" /> Volver al catálogo
    </button>

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-16">
      <!-- Gallery Section -->
      <div class="space-y-6">
        <div 
          class="aspect-[4/5] bg-zinc-100 rounded-[3rem] overflow-hidden shadow-2xl relative select-none"
          @mousemove="handleMouseMove"
          @mouseenter="isZooming = true"
          @mouseleave="handleMouseLeave"
        >
          <div
            :style="{
              width: '100%',
              height: '100%',
              ...zoomStyle,
              transition: isZooming 
                ? 'transform-origin 0.05s ease-out, transform 0.2s cubic-bezier(0.16, 1, 0.3, 1)' 
                : 'transform 0.4s cubic-bezier(0.16, 1, 0.3, 1)',
              cursor: 'zoom-in'
            }"
            class="w-full h-full"
          >
            <img
              :src="images[activeImage]"
              :alt="product.description"
              class="w-full h-full object-cover pointer-events-none"
            />
          </div>

          <!-- Micro-interaction Overlay Badge -->
          <div :class="['absolute bottom-6 left-1/2 -translate-x-1/2 bg-zinc-950/80 backdrop-blur-md px-4 py-2 rounded-full flex items-center gap-2 pointer-events-none transition-all duration-300 shadow-xl border border-white/15', isZooming ? 'opacity-0 scale-95' : 'opacity-100 scale-100']">
            <ZoomIn class="w-4 h-4 text-white" />
            <span class="text-[10px] font-black tracking-widest uppercase text-white">Lupa de textura activa</span>
          </div>

          <div class="absolute top-6 left-6 z-10 flex flex-col sm:flex-row gap-2.5">
            <HechoEnColombiaSeal v-if="product.hechoEnColombia" class-name="w-16 h-16 sm:w-20 sm:h-20" />
            <ImportadoSeal v-if="product.importado" class-name="w-16 h-16 sm:w-20 sm:h-20" />
          </div>
          
          <div class="absolute top-6 right-6 flex flex-col gap-3 z-10">
            <button 
              @click="storeApp.toggleWishlist(product.id)"
              class="w-10 h-10 rounded-full bg-white/80 backdrop-blur-md shadow-lg hover:bg-white transition-all flex items-center justify-center cursor-pointer"
            >
              <Heart 
                :class="[
                  'w-5 h-5 transition-colors',
                  storeApp.wishlist.includes(product.id) 
                    ? 'fill-rose-500 text-rose-500 hover:fill-rose-600' 
                    : 'text-zinc-900 hover:text-rose-500'
                ]" 
              />
            </button>
            <button 
              class="w-10 h-10 rounded-full bg-white/80 backdrop-blur-md shadow-lg hover:bg-white transition-all flex items-center justify-center cursor-pointer"
            >
              <Share2 class="w-5 h-5 text-zinc-900" />
            </button>
          </div>
        </div>

        <div class="flex gap-4 overflow-x-auto pb-2 no-scrollbar">
          <button
            v-for="(img, idx) in images"
            :key="idx"
            @click="activeImage = idx"
            :class="['flex-shrink-0 w-24 h-32 rounded-2xl overflow-hidden border-4 transition-all cursor-pointer', activeImage === idx ? 'border-zinc-900 scale-105' : 'border-transparent opacity-60 hover:opacity-100']"
          >
            <img :src="img" alt="" class="w-full h-full object-cover" />
          </button>
        </div>
      </div>

      <!-- Info Section -->
      <div class="flex flex-col space-y-10">
        <div class="space-y-4">
          <div class="flex items-center gap-3 flex-wrap">
            <span class="px-3 py-1 rounded-full border border-zinc-200 text-zinc-500 font-bold uppercase tracking-widest text-[10px]">
              {{ product.category }}
            </span>
            <span class="bg-emerald-100 text-emerald-700 rounded-full font-bold text-[10px] uppercase tracking-widest px-3 py-1">
              {{ product.warehouse.replace('Bodega ', '') }}
            </span>
            <HechoEnColombiaSeal v-if="product.hechoEnColombia" class-name="w-12 h-12" />
            <ImportadoSeal v-if="product.importado" class-name="w-12 h-12" />
          </div>

          <h1 class="text-5xl font-black tracking-tighter text-zinc-900 leading-[0.9]">
            {{ product.description }}
          </h1>
          <p class="text-zinc-400 font-medium text-lg uppercase tracking-widest">{{ product.type }}</p>
          
          <!-- Rating summary under product type info -->
          <div class="flex items-center gap-2 pt-2 flex-wrap">
            <div class="flex items-center gap-0.5">
              <Star
                v-for="star in [1, 2, 3, 4, 5]"
                :key="star"
                :class="[
                  'w-4 h-4',
                  star <= Math.round(Number(averageRating))
                    ? 'text-yellow-500 fill-yellow-500'
                    : 'text-zinc-200 fill-zinc-200'
                ]"
              />
            </div>
            <span class="text-sm font-black text-zinc-900">{{ averageRating }}</span>
            <span class="text-xs font-bold text-zinc-400">•</span>
            <a href="#reviews-section" class="text-xs font-bold text-zinc-500 hover:underline">
              {{ numReviews }} {{ numReviews === 1 ? 'valoración' : 'valoraciones' }}
            </a>
          </div>
        </div>

        <div class="space-y-2">
          <div class="flex items-baseline gap-4">
            <span class="text-5xl font-black text-zinc-900 tracking-tighter">
              ${{ product.discountedPrice.toLocaleString() }}
            </span>
            <span v-if="product.discount > 0" class="text-2xl text-zinc-300 line-through font-bold">
              ${{ product.price.toLocaleString() }}
            </span>
          </div>
          <p v-if="product.discount > 0" class="text-rose-500 font-black text-sm uppercase tracking-widest">
            Ahorras ${{ (product.price - product.discountedPrice).toLocaleString() }} ({{ product.discount }}%)
          </p>
        </div>

        <div class="space-y-6">
          <div class="space-y-4">
            <div class="flex justify-between items-center">
              <label class="text-sm font-black uppercase tracking-widest text-zinc-900">Seleccionar Talla</label>
              <button class="text-[10px] font-bold uppercase tracking-widest text-zinc-400 underline underline-offset-4 cursor-pointer">
                Guía de tallas
              </button>
            </div>
            <div class="flex flex-wrap gap-3">
              <button
                v-for="s in product.sizes"
                :key="s.id"
                :disabled="s.stock === 0"
                @click="selectedSize = s.size"
                :class="[
                  'min-w-[4rem] h-14 rounded-2xl border-2 font-bold transition-all flex flex-col items-center justify-center gap-0.5 cursor-pointer',
                  selectedSize === s.size 
                    ? 'border-zinc-900 bg-zinc-900 text-white shadow-xl scale-105' 
                    : s.stock === 0 
                      ? 'border-zinc-100 text-zinc-300 cursor-not-allowed bg-zinc-50' 
                      : 'border-zinc-200 text-zinc-900 hover:border-zinc-400'
                ]"
              >
                <span class="text-lg">{{ s.size }}</span>
                <span :class="['text-[8px] uppercase tracking-tighter', selectedSize === s.size ? 'text-zinc-400' : 'text-zinc-400']">
                  {{ s.stock > 0 ? `${s.stock} disp.` : 'Agotado' }}
                </span>
              </button>
            </div>
          </div>

          <div class="flex gap-3 sm:gap-4 pt-4">
            <div class="flex items-center bg-zinc-100 rounded-2xl p-1 h-16 shrink-0">
              <button 
                @click="quantity = Math.max(1, quantity - 1)"
                class="w-10 sm:w-12 h-full flex items-center justify-center font-black text-xl hover:bg-white rounded-xl transition-all cursor-pointer"
              >
                -
              </button>
              <span class="w-8 sm:w-10 text-center font-black text-xl">{{ quantity }}</span>
              <button 
                @click="quantity++"
                class="w-10 sm:w-12 h-full flex items-center justify-center font-black text-xl hover:bg-white rounded-xl transition-all cursor-pointer"
              >
                +
              </button>
            </div>
            <button 
              @click="handleAddToCart"
              :disabled="!selectedSize"
              class="flex-1 h-16 rounded-2xl bg-zinc-900 text-white text-base sm:text-lg font-black uppercase tracking-widest hover:bg-zinc-800 shadow-2xl transition-all gap-2.5 flex items-center justify-center cursor-pointer disabled:opacity-50"
            >
              <ShoppingCart class="w-5 h-5 sm:w-6 sm:h-6" />
              Agregar al carrito
            </button>
            <button
              @click="storeApp.toggleWishlist(product.id)"
              :title="storeApp.wishlist.includes(product.id) ? 'Quitar de Lista de Deseos' : 'Agregar a Lista de Deseos'"
              :class="[
                'w-16 h-16 rounded-2xl flex items-center justify-center border-2 transition-all cursor-pointer shadow-sm shrink-0',
                storeApp.wishlist.includes(product.id)
                  ? 'bg-rose-50 border-rose-200 text-rose-500 hover:bg-rose-100 scale-105'
                  : 'bg-white border-zinc-200 text-zinc-600 hover:border-zinc-400 hover:bg-zinc-50'
              ]"
            >
              <Heart 
                :class="[
                  'w-6 h-6 transition-all duration-300',
                  storeApp.wishlist.includes(product.id) 
                    ? 'fill-rose-500 text-rose-500 scale-110' 
                    : 'text-zinc-700'
                ]" 
              />
            </button>
          </div>
          
          <!-- Seller / Store Banner Card -->
          <div v-if="sellerStore || product.storeId" class="p-4 bg-gradient-to-r from-amber-500/10 via-zinc-50 to-white border border-amber-300 rounded-2xl space-y-2 shadow-2xs">
            <div class="flex items-center justify-between gap-3">
              <div class="flex items-center gap-3">
                <div class="w-11 h-11 rounded-full bg-zinc-900 border-2 border-amber-400 text-white flex items-center justify-center shrink-0 overflow-hidden shadow-sm">
                  <img v-if="sellerStore?.brandLogo" :src="sellerStore.brandLogo" :alt="sellerStore.brandName" class="w-full h-full object-cover" />
                  <span v-else class="text-xs font-black text-amber-300 uppercase">
                    {{ (sellerStore?.brandName || product.storeId).substring(0, 3) }}
                  </span>
                </div>
                <div>
                  <div class="flex items-center gap-2">
                    <span class="text-[9px] font-black uppercase text-amber-700 tracking-wider">Vendido por</span>
                    <span v-if="sellerStore?.isSponsored" class="text-[8px] bg-amber-100 text-amber-900 border border-amber-300 px-1.5 py-0.2 rounded-full font-black uppercase">
                      {{ sellerStore.sponsorTier || 'SPONSOR' }}
                    </span>
                  </div>
                  <h4 class="text-sm font-black text-zinc-900 uppercase tracking-tight">
                    {{ sellerStore?.brandName || product.storeId }}
                  </h4>
                  <p class="text-[10px] text-zinc-500 font-medium">
                    {{ sellerStore?.slogan || 'Taller Afiliado C2M • Colombia' }}
                  </p>
                </div>
              </div>

              <button
                @click="goToSellerStore"
                class="inline-flex items-center gap-1.5 px-3.5 py-2 bg-zinc-900 hover:bg-zinc-800 text-white rounded-xl text-[10px] font-black uppercase tracking-wider transition-all cursor-pointer shadow-sm hover:scale-105 shrink-0"
              >
                <span>Ver Tienda</span>
                <StoreIcon class="w-3.5 h-3.5 text-amber-400" />
              </button>
            </div>
          </div>

          <!-- Secondary Actions Grid: Wishlist & Spec Comparison -->
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <button
              @click="storeApp.toggleWishlist(product.id)"
              :class="[
                'w-full h-12 rounded-2xl font-bold uppercase tracking-widest text-[10px] transition-all gap-2 border shadow-sm flex items-center justify-center cursor-pointer',
                storeApp.wishlist.includes(product.id)
                  ? 'bg-rose-50 text-rose-600 border-rose-200 hover:bg-rose-100 font-black'
                  : 'bg-white hover:bg-zinc-50 text-zinc-800 border-zinc-200'
              ]"
            >
              <Heart :class="['w-4 h-4 transition-all duration-300', storeApp.wishlist.includes(product.id) ? 'fill-rose-500 text-rose-500 scale-110' : 'text-zinc-600']" />
              {{ storeApp.wishlist.includes(product.id) ? 'Guardado en Lista de Deseos' : 'Agregar a Lista de Deseos' }}
            </button>

            <button
              @click="storeApp.toggleCompare(product.id)"
              :class="[
                'w-full h-12 rounded-2xl font-bold uppercase tracking-widest text-[10px] transition-all gap-2 border shadow-sm flex items-center justify-center cursor-pointer',
                storeApp.selectedCompareIds.includes(product.id)
                  ? 'bg-zinc-950 text-white hover:bg-zinc-900 border-zinc-900'
                  : 'bg-white hover:bg-zinc-50 text-zinc-800 border-zinc-200'
              ]"
            >
              <Scale class="w-4 h-4" />
              {{ storeApp.selectedCompareIds.includes(product.id) ? 'Quitar de Comparación' : 'Comparar Especificaciones' }}
            </button>
          </div>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-3 gap-6 pt-10 border-t border-zinc-100">
          <div class="flex items-center gap-3">
            <div class="p-2 bg-zinc-50 rounded-xl">
              <Truck class="w-5 h-5 text-zinc-400" />
            </div>
            <div>
              <p class="text-[10px] font-black uppercase tracking-widest text-zinc-900">Envío Gratis</p>
              <p class="text-[10px] text-zinc-500">En compras mayores a $200k</p>
            </div>
          </div>
          <div class="flex items-center gap-3">
            <div class="p-2 bg-zinc-50 rounded-xl">
              <RotateCcw class="w-5 h-5 text-zinc-400" />
            </div>
            <div>
              <p class="text-[10px] font-black uppercase tracking-widest text-zinc-900">Devoluciones</p>
              <p class="text-[10px] text-zinc-500">30 días para cambios</p>
            </div>
          </div>
          <div class="flex items-center gap-3">
            <div class="p-2 bg-zinc-50 rounded-xl">
              <ShieldCheck class="w-5 h-5 text-zinc-400" />
            </div>
            <div>
              <p class="text-[10px] font-black uppercase tracking-widest text-zinc-900">Pago Seguro</p>
              <p class="text-[10px] text-zinc-500">Garantía de protección</p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Reviews Section -->
    <div id="reviews-section" class="mt-20 border-t border-zinc-100 pt-16 space-y-12">
      <div class="flex flex-col lg:flex-row gap-12 justify-between">
        
        <!-- Rating Summary Card -->
        <div class="w-full lg:w-1/3 bg-zinc-50 rounded-[2rem] p-8 space-y-6">
          <h3 class="text-xl font-black uppercase tracking-tight text-zinc-900">Opiniones del Producto</h3>
          
          <div class="flex items-baseline gap-4 h-fit">
            <span class="text-6xl font-black tracking-tighter text-zinc-900">{{ averageRating }}</span>
            <div>
              <div class="flex items-center gap-0.5 mb-1">
                <Star
                  v-for="star in [1, 2, 3, 4, 5]"
                  :key="star"
                  :class="[
                    'w-4 h-4',
                    star <= Math.round(Number(averageRating))
                      ? 'text-yellow-500 fill-yellow-500'
                      : 'text-zinc-200 fill-zinc-200'
                  ]"
                />
              </div>
              <p class="text-xs font-bold text-zinc-400 uppercase tracking-widest">
                {{ numReviews }} {{ numReviews === 1 ? 'Valoración' : 'Valoraciones' }}
              </p>
            </div>
          </div>

          <!-- Scale Bars -->
          <div class="space-y-2 pt-4 border-t border-zinc-200/60">
            <div v-for="ratingScale in [5, 4, 3, 2, 1]" :key="ratingScale" class="flex items-center gap-3 text-xs">
              <span class="w-3 font-bold text-zinc-500">{{ ratingScale }}</span>
              <Star class="w-3 h-3 text-yellow-500 fill-yellow-500 shrink-0" />
              <div class="flex-1 h-2 bg-zinc-200/60 rounded-full overflow-hidden">
                <div 
                  class="h-full bg-zinc-900 rounded-full" 
                  :style="{ width: `${getPercentage(ratingScale)}%` }" 
                />
              </div>
              <span class="w-8 text-right font-bold text-zinc-400">{{ Math.round(getPercentage(ratingScale)) }}%</span>
            </div>
          </div>
        </div>

        <!-- Review Submission Area -->
        <div class="flex-1 space-y-6">
          <div v-if="hasPurchased" class="bg-white border-2 border-zinc-100 rounded-[2.5rem] p-8 shadow-sm space-y-6">
            <div class="space-y-1">
              <span class="bg-emerald-100 text-emerald-800 rounded-full uppercase text-[10px] tracking-widest font-black px-3 py-1 inline-block">
                Compra Verificada
              </span>
              <h3 class="text-2xl font-black uppercase tracking-tight text-zinc-900">Deja tu Calificación</h3>
              <p class="text-sm text-zinc-500 font-medium">Comparte tu experiencia con este producto con la comunidad.</p>
            </div>

            <form @submit.prevent="handleSubmitReview" class="space-y-4">
              <!-- Interactive Star Picker -->
              <div class="space-y-1.5">
                <label class="text-xs font-bold text-zinc-500 uppercase tracking-widest block">Puntuación</label>
                <div class="flex items-center gap-1.5 h-10">
                  <button
                    v-for="star in [1, 2, 3, 4, 5]"
                    :key="star"
                    type="button"
                    @mouseenter="hoverRating = star"
                    @mouseleave="hoverRating = null"
                    @click="myRating = star"
                    class="text-zinc-200 hover:scale-110 transition-transform cursor-pointer"
                  >
                    <Star
                      :class="[
                        'w-8 h-8',
                        star <= (hoverRating ?? myRating)
                          ? 'text-yellow-500 fill-yellow-500'
                          : 'text-zinc-200'
                      ]"
                    />
                  </button>
                </div>
              </div>

              <!-- Comment Area -->
              <div class="space-y-1.5">
                <label class="text-xs font-bold text-zinc-500 uppercase tracking-widest block">Tu Opinión</label>
                <textarea
                  required
                  placeholder="Escribe aquí tu reseña sobre el producto, materiales, calidad, etc..."
                  v-model="myComment"
                  class="w-full rounded-2xl min-h-[100px] p-4 border border-zinc-200 focus:outline-none focus:ring-1 focus:ring-zinc-900 text-sm"
                />
              </div>

              <button type="submit" class="w-full sm:w-auto px-8 h-12 bg-zinc-900 text-white rounded-full font-bold uppercase tracking-widest text-xs cursor-pointer transition-colors hover:bg-zinc-800">
                Publicar Reseña
              </button>
            </form>
          </div>

          <div v-else class="bg-zinc-50 border border-dashed border-zinc-200 rounded-[2.5rem] p-8 flex flex-col items-center text-center space-y-4">
            <div class="p-4 bg-zinc-100 rounded-full">
              <AlertCircle class="w-8 h-8 text-zinc-400" />
            </div>
            <div class="space-y-1">
              <h4 class="text-lg font-black uppercase text-zinc-900 tracking-tight">Solo Compradores</h4>
              <p class="text-sm text-zinc-500 max-w-md">Para dejar una reseña debes haber adquirido previamente este producto.</p>
            </div>
            <div class="bg-white/80 p-4 rounded-2xl border border-zinc-100 text-xs font-medium text-zinc-500 max-w-sm">
              💡 <strong>¿Cómo probarlo?</strong> Agrega este artículo al carrito con el botón de arriba, ve al carrito de compras desde el menú, finaliza tu compra y podrás calificarlo de inmediato desde el historial de compras.
            </div>
          </div>
        </div>
      </div>

      <!-- Reviews List -->
      <div class="space-y-6 pt-8 border-t border-zinc-100">
        <h3 class="text-2xl font-black uppercase tracking-tight text-zinc-900">
          Reseñas de Clientes ({{ numReviews }})
        </h3>
        
        <div v-if="numReviews > 0" class="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div
            v-for="rev in productReviews"
            :key="rev.id"
            class="bg-white border border-zinc-100 rounded-3xl p-6 shadow-sm space-y-4"
          >
            <div class="flex justify-between items-start">
              <div class="flex items-center gap-3">
                <div class="w-10 h-10 bg-zinc-900 text-white text-xs font-bold rounded-full flex items-center justify-center">
                  {{ rev.customerName.split(' ').map(n => n[0]).join('').substring(0, 2).toUpperCase() }}
                </div>
                <div>
                  <h4 class="font-bold text-zinc-900 text-sm">{{ rev.customerName }}</h4>
                  <p class="text-[10px] text-zinc-400 font-medium">{{ rev.date }}</p>
                </div>
              </div>
              <div class="flex items-center gap-0.5">
                <Star
                  v-for="star in [1, 2, 3, 4, 5]"
                  :key="star"
                  :class="[
                    'w-3.5 h-3.5',
                    star <= rev.rating
                      ? 'text-yellow-500 fill-yellow-500'
                      : 'text-zinc-200'
                  ]"
                />
              </div>
            </div>
            <p class="text-zinc-650 text-sm leading-relaxed font-normal italic">
              "{{ rev.comment }}"
            </p>
          </div>
        </div>

        <div v-else class="py-12 border-2 border-dashed border-zinc-100 rounded-3xl text-center flex flex-col items-center justify-center space-y-3">
          <MessageSquare class="w-10 h-10 text-zinc-200" />
          <p class="text-zinc-400 font-medium text-sm">Este producto aún no tiene opiniones. ¡Sé el primero en calificarlo!</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useStoreApp } from '@/stores/storeApp';
import HechoEnColombiaSeal from '@/components/HechoEnColombiaSeal.vue';
import ImportadoSeal from '@/components/ImportadoSeal.vue';
import { 
  ShoppingCart, ChevronLeft, Heart, Share2, ShieldCheck, Truck, RotateCcw, 
  Star, MessageSquare, AlertCircle, ZoomIn, Scale, Store as StoreIcon
} from 'lucide-vue-next';
import type { Store } from '@/types';

const route = useRoute();
const router = useRouter();
const storeApp = useStoreApp();

const product = computed(() => {
  const id = route.params.id as string;
  return storeApp.products.find(p => p.id === id) || storeApp.selectedProduct;
});

const sellerStore = ref<Store | null>(null);

watch(product, async (newProd) => {
  if (newProd?.storeId) {
    sellerStore.value = await storeApp.getStoreById(newProd.storeId);
  }
}, { immediate: true });

const goToSellerStore = () => {
  if (product.value) {
    const storeId = sellerStore.value?.id || sellerStore.value?.brandName || product.value.storeId;
    router.push({ name: 'store-detail', params: { id: storeId } });
  }
};

const selectedSize = ref(product.value?.sizes[0]?.size || '');
const activeImage = ref(0);
const quantity = ref(1);
const myRating = ref(5);
const myComment = ref('');
const hoverRating = ref<number | null>(null);

const isZooming = ref(false);
const zoomStyle = ref<Record<string, string>>({});

const images = computed(() => {
  if (!product.value) return [];
  return product.value.images.length > 0 ? product.value.images : [
    `https://picsum.photos/seed/${product.value.id}1/800/1000`,
    `https://picsum.photos/seed/${product.value.id}2/800/1000`,
    `https://picsum.photos/seed/${product.value.id}3/800/1000`,
  ];
});

const productReviews = computed(() => {
  if (!product.value) return [];
  return storeApp.reviews.filter(r => r.productId === product.value?.id);
});

const numReviews = computed(() => productReviews.value.length);

const averageRating = computed(() => {
  if (numReviews.value === 0) return '0.0';
  const total = productReviews.value.reduce((sum, r) => sum + r.rating, 0);
  return (total / numReviews.value).toFixed(1);
});

const hasPurchased = computed(() => {
  if (!product.value) return false;
  return storeApp.hasPurchasedProduct(product.value.id);
});

const getPercentage = (scale: number) => {
  if (numReviews.value === 0) return 0;
  const count = productReviews.value.filter(r => r.rating === scale).length;
  return (count / numReviews.value) * 100;
};

const handleMouseMove = (e: MouseEvent) => {
  const rect = (e.currentTarget as HTMLElement).getBoundingClientRect();
  const x = ((e.clientX - rect.left) / rect.width) * 100;
  const y = ((e.clientY - rect.top) / rect.height) * 100;
  zoomStyle.value = {
    transformOrigin: `${x}% ${y}%`,
    transform: 'scale(2.5)'
  };
};

const handleMouseLeave = () => {
  isZooming.value = false;
  zoomStyle.value = {};
};

const goBack = () => {
  router.back();
};

const handleAddToCart = () => {
  if (!product.value || !selectedSize.value) return;
  storeApp.addToCart({
    product: product.value,
    size: selectedSize.value,
    quantity: quantity.value
  });
  router.push('/cart');
};

const handleSubmitReview = () => {
  if (myComment.value.trim() && product.value) {
    storeApp.addReview(product.value.id, myRating.value, myComment.value);
    myComment.value = '';
    myRating.value = 5;
  }
};
</script>
