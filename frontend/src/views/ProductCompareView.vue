<template>
  <div class="max-w-7xl mx-auto p-6 space-y-8">
    <!-- Header section with high visual contrast -->
    <div class="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 bg-zinc-950 text-white rounded-[2rem] p-8 shadow-2xl relative overflow-hidden">
      <div class="absolute right-0 top-0 w-64 h-full bg-gradient-to-l from-zinc-850 to-transparent opacity-40 pointer-events-none" />
      <div class="space-y-2 z-10">
        <div class="flex items-center gap-3">
          <div class="p-2 bg-white/10 rounded-xl">
            <Scale class="w-5 h-5 text-white animate-pulse" />
          </div>
          <span class="text-xs font-black uppercase tracking-widest text-zinc-400">Herramienta de Decisiones</span>
        </div>
        <h1 class="text-3xl sm:text-4xl font-black tracking-tighter uppercase leading-none">
          Comparador de Especificaciones
        </h1>
        <p class="text-zinc-400 text-sm font-medium">
          Analiza materiales, dimensiones, precios y valoraciones frente a frente.
        </p>
      </div>

      <div class="flex gap-3 z-10">
        <button
          v-if="storeApp.selectedCompareIds.length > 0"
          @click="storeApp.clearCompare"
          class="text-zinc-300 hover:text-white hover:bg-white/15 rounded-full font-bold uppercase tracking-widest text-xs h-11 px-6 border border-white/10 flex items-center cursor-pointer transition-colors"
        >
          <Trash2 class="w-4 h-4 mr-2" />
          Limpiar Todo
        </button>
        <button
          @click="router.back()"
          class="bg-white hover:bg-zinc-200 text-zinc-950 rounded-full font-black uppercase tracking-widest text-xs h-11 px-6 shadow-lg flex items-center cursor-pointer transition-colors"
        >
          <X class="w-4 h-4 mr-2" />
          Cerrar Comparación
        </button>
      </div>
    </div>

    <!-- Main Comparative Workspace -->
    <div class="bg-white border border-zinc-150 rounded-[2.5rem] shadow-sm overflow-hidden p-6 sm:p-8 space-y-10">
      <div class="grid grid-cols-1 md:grid-cols-3 gap-8 items-stretch pt-2">
        
        <!-- COMPARISON METRIC COLUMN HEADER / SELECTOR STICKY -->
        <div class="flex flex-col justify-between p-6 bg-zinc-50 rounded-3xl min-h-[300px] border border-zinc-100">
          <div class="space-y-4">
            <span class="bg-zinc-900 text-white uppercase tracking-widest text-[9px] font-black py-1 px-3 rounded-full inline-block">
              Espacios de Carga
            </span>
            <h3 class="text-2xl font-black text-zinc-900 leading-tight uppercase tracking-tight">
              Elige y compara productos
            </h3>
            <p class="text-zinc-500 text-xs font-medium leading-relaxed">
              Selecciona hasta 3 artículos de nuestra tienda para desglosar sus materiales ecológicos, dimensiones exactas y precios con descuento con total claridad.
            </p>
          </div>

          <!-- Quick selector dropdown -->
          <div v-if="availableToCompare.length > 0 && storeApp.selectedCompareIds.length < 3" class="space-y-2 pt-4">
            <label class="text-[10px] font-black text-zinc-400 uppercase tracking-widest block">
              Añadir artículo a la tabla
            </label>
            <div class="relative">
              <select
                @change="onSelectProductToCompare"
                v-model="selectValue"
                class="w-full h-11 px-4 pr-10 text-xs font-semibold bg-white border border-zinc-200 rounded-xl focus:outline-none focus:ring-1 focus:ring-zinc-950 text-zinc-800 appearance-none shadow-sm cursor-pointer"
              >
                <option value="" disabled>Selecciona un producto para añadir...</option>
                <option v-for="prod in availableToCompare" :key="prod.id" :value="prod.id">
                  [{{ prod.category }}] {{ prod.description }}
                </option>
              </select>
              <div class="absolute right-4 top-1/2 -translate-y-1/2 pointer-events-none text-zinc-500 font-extrabold text-sm">
                ↓
              </div>
            </div>
          </div>
        </div>

        <!-- DYNAMIC COLUMNS (up to 3 products) -->
        <div v-if="storeApp.selectedCompareIds.length === 0" class="md:col-span-2 flex flex-col items-center justify-center p-12 border-2 border-dashed border-zinc-150 rounded-3xl bg-zinc-50/50 text-center space-y-4 min-h-[300px]">
          <div class="p-4 bg-zinc-100 rounded-full animate-bounce">
            <Scale class="w-8 h-8 text-zinc-400" />
          </div>
          <h4 class="text-lg font-black uppercase text-zinc-900">Sin productos seleccionados</h4>
          <p class="text-zinc-500 text-sm max-w-sm">
            Haz clic en el selector rápido de la izquierda o regresa al catálogo y agrega productos mediante el botón "Comparar" de las tarjetas.
          </p>
        </div>

        <template v-else>
          <template v-for="index in [0, 1]" :key="index">
            <div 
              v-if="comparedProducts[index]"
              class="bg-white border border-zinc-150 rounded-3xl overflow-hidden shadow-sm hover:shadow-md transition-all flex flex-col justify-between"
            >
              <!-- Header product Card -->
              <div class="p-6 space-y-4 border-b border-zinc-100 relative bg-zinc-50/50">
                <button
                  @click="storeApp.removeCompareId(comparedProducts[index].id)"
                  class="absolute top-4 right-4 w-7 h-7 rounded-full bg-zinc-200/80 text-zinc-650 hover:bg-zinc-900 hover:text-white transition-all z-10 flex items-center justify-center cursor-pointer"
                  title="Quitar de la comparación"
                >
                  <X class="w-4 h-4" />
                </button>

                <!-- Cover Photo -->
                <div 
                  class="aspect-[4/3] w-full rounded-2xl bg-zinc-100 overflow-hidden cursor-pointer relative group border border-zinc-200/50 shadow-sm"
                  @click="onSelectProduct(comparedProducts[index])"
                >
                  <img
                    :src="comparedProducts[index].images[0] || `https://picsum.photos/seed/${comparedProducts[index].id}/600/400`"
                    :alt="comparedProducts[index].description"
                    class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
                  />

                  <div v-if="comparedProducts[index].hechoEnColombia || comparedProducts[index].importado" class="absolute top-3 left-3 z-10 flex flex-col gap-1.5">
                    <HechoEnColombiaSeal v-if="comparedProducts[index].hechoEnColombia" class-name="w-12 h-12" />
                    <ImportadoSeal v-if="comparedProducts[index].importado" class-name="w-12 h-12" />
                  </div>

                  <div class="absolute inset-0 bg-black/10 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center">
                    <span class="bg-white/95 text-zinc-900 text-[9px] font-black uppercase tracking-widest px-3 py-1.5 rounded-full shadow-lg">
                      Ver Detalles
                    </span>
                  </div>
                </div>

                <div class="space-y-1.5">
                  <div class="flex justify-between items-center">
                    <span class="text-[9px] uppercase tracking-widest font-bold text-zinc-500 border border-zinc-200 px-2 py-0.5 rounded-md">
                      {{ comparedProducts[index].category }}
                    </span>
                    <span class="text-[10px] font-bold text-zinc-400">Ref: #{{ comparedProducts[index].id }}</span>
                  </div>
                  <h4 
                    @click="onSelectProduct(comparedProducts[index])"
                    class="font-black text-lg text-zinc-900 hover:text-zinc-600 line-clamp-1 cursor-pointer transition-colors uppercase tracking-tight"
                  >
                    {{ comparedProducts[index].description }}
                  </h4>
                  <p class="text-zinc-400 font-bold uppercase tracking-widest text-[10px]">{{ comparedProducts[index].type }}</p>
                </div>
              </div>

              <!-- Detailed Spec Table Cells -->
              <div class="p-6 space-y-6 divide-y divide-zinc-100 text-sm">
                <!-- Price comparisons -->
                <div class="pt-0 space-y-1">
                  <span class="text-[10px] font-black text-zinc-400 uppercase tracking-widest">Precio Final</span>
                  <div class="flex items-baseline gap-2 flex-wrap">
                    <span class="text-2xl font-black text-zinc-900">
                      ${{ comparedProducts[index].discountedPrice.toLocaleString() }}
                    </span>
                    <template v-if="comparedProducts[index].discount > 0">
                      <span class="text-sm font-bold text-zinc-400 line-through">
                        ${{ comparedProducts[index].price.toLocaleString() }}
                      </span>
                      <span class="bg-rose-100 text-rose-700 font-black text-[9px] uppercase tracking-widest rounded-md py-0.5 px-2">
                        -{{ comparedProducts[index].discount }}% OFF
                      </span>
                    </template>
                    <span v-else class="text-[10px] font-bold text-emerald-600 bg-emerald-50 py-0.5 px-2 rounded uppercase tracking-wider">
                      Precio regular
                    </span>
                  </div>
                </div>

                <!-- Materials -->
                <div class="pt-4 space-y-1.5">
                  <span class="text-[10px] font-black text-zinc-400 uppercase tracking-widest">Materiales / Composición</span>
                  <p class="text-zinc-800 text-xs font-semibold leading-relaxed">
                    {{ getProductSpecs(comparedProducts[index]).materiales }}
                  </p>
                </div>

                <!-- Size/Measurements -->
                <div class="pt-4 space-y-1.5">
                  <span class="text-[10px] font-black text-zinc-400 uppercase tracking-widest">Medidas y Tolerancias</span>
                  <p class="text-zinc-600 text-xs font-medium leading-relaxed">
                    {{ getProductSpecs(comparedProducts[index]).medidas }}
                  </p>
                </div>

                <!-- Target / Care -->
                <div class="pt-4 space-y-1.5">
                  <span class="text-[10px] font-black text-zinc-400 uppercase tracking-widest">Público y Cuidado</span>
                  <p class="text-zinc-700 text-xs leading-relaxed font-semibold">
                    Público: <span class="font-extrabold text-zinc-900">{{ getProductSpecs(comparedProducts[index]).target }}</span>
                  </p>
                  <p class="text-zinc-500 text-[11px] leading-relaxed italic">
                    💡 {{ getProductSpecs(comparedProducts[index]).cuidado }}
                  </p>
                </div>

                <!-- Reviews -->
                <div class="pt-4 space-y-1.5">
                  <span class="text-[10px] font-black text-zinc-400 uppercase tracking-widest">Reputación y Opiniones</span>
                  <div class="flex items-center gap-2">
                    <div class="flex items-center gap-0.5">
                      <Star
                        v-for="star in [1, 2, 3, 4, 5]"
                        :key="star"
                        :class="[
                          'w-3.5 h-3.5',
                          star <= Math.round(Number(getProductRating(comparedProducts[index].id).avg))
                            ? 'text-yellow-500 fill-yellow-500'
                            : 'text-zinc-200 fill-zinc-200'
                        ]"
                      />
                    </div>
                    <span class="text-xs font-black text-zinc-900">{{ getProductRating(comparedProducts[index].id).avg }}</span>
                    <span class="text-xs font-bold text-zinc-400">•</span>
                    <span class="text-zinc-500 text-xs font-bold">({{ getProductRating(comparedProducts[index].id).count }} reseñas)</span>
                  </div>
                </div>

                <!-- Logistics -->
                <div class="pt-4 space-y-1.5">
                  <span class="text-[10px] font-black text-zinc-400 uppercase tracking-widest">Logística y Almacenaje</span>
                  <div class="flex items-center gap-2 py-0.5">
                    <span class="bg-zinc-100 text-zinc-800 font-bold text-[9px] uppercase tracking-widest rounded-md px-2 py-1">
                      {{ comparedProducts[index].warehouse }}
                    </span>
                    <span class="text-[11px] text-zinc-400 font-bold">•</span>
                    <span class="text-zinc-500 text-xs font-medium">Despacho Inmediato</span>
                  </div>
                </div>

                <!-- Size availability picker -->
                <div class="pt-4 pb-2 space-y-3">
                  <span class="text-[10px] font-black text-zinc-400 uppercase tracking-widest block">Seleccionar talla para comprar</span>
                  
                  <div v-if="getInStockSizes(comparedProducts[index]).length > 0" class="flex flex-col gap-3">
                    <div class="relative">
                      <select
                        v-model="selectedSizes[comparedProducts[index].id]"
                        class="w-full h-10 px-3 text-xs font-bold bg-zinc-50 border border-zinc-200 rounded-xl focus:outline-none focus:ring-1 focus:ring-zinc-950 text-zinc-800 cursor-pointer"
                      >
                        <option value="">Establecer Talla ({{ getInStockSizes(comparedProducts[index]).length }} disponibles)</option>
                        <option v-for="s in getInStockSizes(comparedProducts[index])" :key="s.id" :value="s.size">
                          {{ s.size }} ({{ s.stock }} unidades en stock)
                        </option>
                      </select>
                    </div>

                    <button
                      @click="handleQuickAdd(comparedProducts[index])"
                      :disabled="!selectedSizes[comparedProducts[index].id]"
                      class="w-full h-11 rounded-xl bg-zinc-950 hover:bg-zinc-900 text-white font-bold uppercase tracking-widest text-[10px] shadow-md transition-all flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50"
                    >
                      <ShoppingCart class="w-4 h-4" />
                      Llevar al Carrito
                    </button>
                  </div>

                  <div v-else class="p-3 bg-red-50 rounded-xl text-red-700 text-xs font-bold flex items-center gap-2 border border-red-100">
                    <AlertCircle class="w-4 h-4" />
                    Agotado en todos los almacenes
                  </div>
                </div>
              </div>
            </div>

            <!-- Empty Slot -->
            <div 
              v-else
              class="hidden md:flex flex-col items-center justify-center p-8 border-2 border-dashed border-zinc-200 rounded-3xl text-center space-y-4 bg-zinc-50/40 relative group hover:border-zinc-400 transition-colors"
            >
              <div class="p-3 bg-zinc-100/80 rounded-full group-hover:scale-110 transition-transform">
                <Scale class="w-6 h-6 text-zinc-300 group-hover:text-zinc-400" />
              </div>
              <div class="space-y-1">
                <span class="text-xs font-black uppercase tracking-widest text-zinc-400">Espacio Disponible</span>
                <p class="text-zinc-400 text-[11px] max-w-[200px] leading-snug">Selecciona un producto a la izquierda para compararlo de inmediato.</p>
              </div>
            </div>
          </template>
        </template>

      </div>
    </div>

    <!-- Comparison Benefits Info Card -->
    <div class="grid grid-cols-1 sm:grid-cols-3 gap-6">
      <div class="p-6 bg-indigo-50/50 border border-indigo-100 rounded-[2rem] flex items-start gap-4">
        <div class="p-3 bg-indigo-100 rounded-2xl text-indigo-700 shrink-0">
          <Sparkles class="w-5 h-5" />
        </div>
        <div class="space-y-1">
          <h4 class="font-extrabold text-indigo-950 text-sm uppercase tracking-tight">Ecológico & Social</h4>
          <p class="text-xs text-indigo-800 leading-relaxed font-semibold">Trazabilidad completa de materiales reciclados GOTS y poliuretano libre de químicos nocivos en toda la tienda.</p>
        </div>
      </div>

      <div class="p-6 bg-emerald-50/50 border border-emerald-100 rounded-[2rem] flex items-start gap-4">
        <div class="p-3 bg-emerald-100 rounded-2xl text-emerald-700 shrink-0">
          <Check class="w-5 h-5" />
        </div>
        <div class="space-y-1">
          <h4 class="font-extrabold text-emerald-950 text-sm uppercase tracking-tight">Decisión inteligente</h4>
          <p class="text-xs text-emerald-800 leading-relaxed font-semibold">Te mostramos el precio real unitario y comparativas de opiniones verificadas para que compres con total confianza.</p>
        </div>
      </div>

      <div class="p-6 bg-zinc-50 border border-zinc-150 rounded-[2rem] flex items-start gap-4">
        <div class="p-3 bg-zinc-200 text-zinc-700 shrink-0">
          <RefreshCw class="w-5 h-5 animate-spin" style="animation-duration: 6s;" />
        </div>
        <div class="space-y-1">
          <h4 class="font-extrabold text-zinc-950 text-sm uppercase tracking-tight">Compras ágiles</h4>
          <p class="text-xs text-zinc-650 leading-relaxed font-semibold">Ahorra tiempo agregando el artículo desde esta misma matriz especificando tu talla. ¡Sincronizado en tiempo real!</p>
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
import { Scale, Trash2, X, Star, ShoppingCart, AlertCircle, Sparkles, Check, RefreshCw } from 'lucide-vue-next';
import type { Product } from '@/types';

const router = useRouter();
const storeApp = useStoreApp();

const selectValue = ref('');
const selectedSizes = ref<Record<string, string>>({});

const comparedProducts = computed(() => {
  return storeApp.products.filter(p => storeApp.selectedCompareIds.includes(p.id));
});

const availableToCompare = computed(() => {
  return storeApp.products.filter(p => !storeApp.selectedCompareIds.includes(p.id));
});

const onSelectProductToCompare = (e: Event) => {
  const val = (e.target as HTMLSelectElement).value;
  if (val) {
    storeApp.addCompareId(val);
    selectValue.value = '';
  }
};

const getInStockSizes = (product: Product) => {
  return product.sizes.filter(s => s.stock > 0);
};

const getProductRating = (productId: string) => {
  const pReviews = storeApp.reviews.filter(r => r.productId === productId);
  if (pReviews.length === 0) return { avg: "0.0", count: 0 };
  const avg = (pReviews.reduce((sum, r) => sum + r.rating, 0) / pReviews.length).toFixed(1);
  return { avg, count: pReviews.length };
};

const getProductSpecs = (product: Product) => {
  const specs = product.specifications;
  let materiales = specs?.materiales;
  if (!materiales) {
    materiales = `Composición seleccionada para ${product.type} en la categoría ${product.category}`;
  }

  let medidasStr = '';
  if (specs?.measurements) {
    const list = [];
    if (specs.measurements.pecho) list.push(`Pecho: ${specs.measurements.pecho}`);
    if (specs.measurements.cintura) list.push(`Cintura: ${specs.measurements.cintura}`);
    if (specs.measurements.cadera) list.push(`Cadera: ${specs.measurements.cadera}`);
    if (specs.measurements.largoBrazo) list.push(`Largo Brazo: ${specs.measurements.largoBrazo}`);
    if (specs.measurements.largoPierna) list.push(`Largo Pierna: ${specs.measurements.largoPierna}`);
    medidasStr = list.join(' • ');
  }

  if (!medidasStr) {
    const sizesAvailable = product.sizes.map(s => s.size).join(', ');
    medidasStr = sizesAvailable ? `Tallas disponibles: ${sizesAvailable}` : 'Dimensiones estándar adaptativas';
  }

  let cuidado = specs?.cuidado;
  if (!cuidado) {
    const categoryTips = storeApp.catalogOptions.careTipsByCategory as Record<string, string>;
    cuidado = categoryTips[product.category] || categoryTips.Default || 'Manipular con cuidado y seguir pautas preventivas.';
  }

  return {
    materiales,
    medidas: medidasStr,
    cuidado,
    target: specs?.target || 'ADULTO'
  };
};

const handleQuickAdd = (product: Product) => {
  const size = selectedSizes.value[product.id] || getInStockSizes(product)[0]?.size || '';
  if (!size) return;
  storeApp.addToCart({
    product,
    size,
    quantity: 1
  });
};

const onSelectProduct = (product: Product) => {
  storeApp.selectedProduct = product;
  router.push({ name: 'product-detail', params: { id: product.id } });
};
</script>
