<template>
  <div v-if="selectedWarehouse" class="max-w-6xl mx-auto p-6 space-y-8">
    <div class="flex items-center justify-between">
      <div class="flex items-center gap-4">
        <button 
          @click="selectedWarehouse = null"
          class="w-10 h-10 rounded-full hover:bg-zinc-100 flex items-center justify-center cursor-pointer transition-colors"
        >
          <ChevronLeft class="w-6 h-6 text-zinc-800" />
        </button>
        <div>
          <h1 class="text-3xl font-bold tracking-tight text-zinc-900">{{ selectedWarehouse }}</h1>
          <p class="text-zinc-500">{{ getProductsInWarehouse(selectedWarehouse).length }} productos en inventario</p>
        </div>
      </div>
      <div :class="['p-3 rounded-xl bg-opacity-10 text-zinc-900', getWarehouseInfo(selectedWarehouse)?.color]">
        <component :is="getWarehouseInfo(selectedWarehouse)?.icon" class="w-6 h-6" />
      </div>
    </div>

    <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-6">
      <div
        v-for="product in getProductsInWarehouse(selectedWarehouse)"
        :key="product.id"
        class="group relative bg-white border border-zinc-100 rounded-2xl overflow-hidden shadow-sm hover:shadow-md transition-all"
      >
        <div class="aspect-[3/4] bg-zinc-50 relative">
          <img 
            :src="product.images[0] || `https://picsum.photos/seed/${product.id}/400/600`" 
            :alt="product.description"
            class="w-full h-full object-cover"
          />
          <div class="absolute top-2 right-2">
            <button class="h-8 w-8 rounded-full bg-white/80 backdrop-blur-sm shadow-sm flex items-center justify-center text-zinc-700 hover:bg-white cursor-pointer">
              <MoreVertical class="w-4 h-4" />
            </button>
          </div>
        </div>
        <div class="p-3 space-y-1">
          <p class="text-[10px] uppercase font-bold text-zinc-400 tracking-wider">{{ product.type }}</p>
          <p class="text-sm font-bold text-zinc-900 truncate">{{ product.description }}</p>
          <div class="flex justify-between items-center pt-1">
            <p class="text-xs font-black">${{ product.discountedPrice.toLocaleString() }}</p>
            <span class="text-[10px] h-5 px-1.5 bg-zinc-100 text-zinc-700 font-bold rounded flex items-center">
              {{ product.sizes.reduce((s, sz) => s + sz.stock, 0) }} u.
            </span>
          </div>
        </div>
      </div>
      
      <div v-if="getProductsInWarehouse(selectedWarehouse).length === 0" class="col-span-full py-20 text-center space-y-4">
        <div class="w-16 h-16 bg-zinc-100 rounded-full flex items-center justify-center mx-auto text-zinc-300">
          <Package class="w-8 h-8" />
        </div>
        <p class="text-zinc-500 font-medium">No hay productos en esta bodega</p>
      </div>
    </div>
  </div>

  <div v-else class="max-w-5xl mx-auto p-6 space-y-8">
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-3xl font-bold tracking-tight text-zinc-900">Gestión de Bodegas</h1>
        <p class="text-zinc-500">Administre el inventario según su estado comercial</p>
      </div>
      <div class="flex gap-2">
        <span class="h-8 px-4 border border-zinc-200 rounded-full font-medium text-xs flex items-center text-zinc-700">
          Total Items: {{ totalItemsCount.toLocaleString() }}
        </span>
      </div>
    </div>

    <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
      <div
        v-for="w in warehouses"
        :key="w.type"
        @click="selectedWarehouse = w.type"
        class="h-full border-2 border-zinc-100 hover:border-zinc-900 transition-all rounded-3xl group cursor-pointer overflow-hidden bg-white shadow-xs"
      >
        <div :class="['h-2 w-full', w.color]" />
        <div class="p-6 space-y-4">
          <div class="flex items-center justify-between mb-2">
            <div :class="['p-3 rounded-xl bg-opacity-10 text-zinc-900', w.color]">
              <component :is="w.icon" class="w-6 h-6" />
            </div>
            <span class="bg-zinc-100 text-zinc-600 px-3 py-1 rounded-full text-xs font-semibold">Activa</span>
          </div>
          <h3 class="text-xl font-bold text-zinc-900">{{ w.type }}</h3>
          <p class="text-sm text-zinc-500 leading-relaxed">
            {{ w.description }}
          </p>
          <div class="space-y-4 pt-2">
            <div class="flex justify-between items-center text-sm">
              <span class="text-zinc-500">Capacidad utilizada</span>
              <span class="font-bold">{{ getWarehouseCapacity(w.type) }}%</span>
            </div>
            <div class="w-full bg-zinc-100 h-2 rounded-full overflow-hidden">
              <div :class="['h-full transition-all duration-500', w.color]" :style="{ width: `${getWarehouseCapacity(w.type)}%` }" />
            </div>
            <div class="grid grid-cols-2 gap-4 pt-4 border-t border-zinc-50">
              <div>
                <p class="text-[10px] uppercase font-bold text-zinc-400 tracking-wider">Productos</p>
                <p class="text-lg font-bold text-zinc-900">{{ getWarehouseStockCount(w.type) }}</p>
              </div>
              <div>
                <p class="text-[10px] uppercase font-bold text-zinc-400 tracking-wider">Valor Est.</p>
                <p class="text-lg font-bold text-zinc-900">${{ (calculateWarehouseValue(w.type) / 1000000).toFixed(1) }}M</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="bg-white border-2 border-zinc-100 rounded-3xl p-6 sm:p-8 space-y-6 shadow-xs">
      <div class="flex flex-row items-center justify-between space-y-0 pb-2">
        <div>
          <h3 class="text-xl font-bold text-zinc-900">Movimientos Recientes</h3>
          <p class="text-sm text-zinc-500">Seguimiento de ingresos y salidas de mercancía</p>
        </div>
      </div>
      <div v-if="storeApp.recentMovements.length > 0" class="space-y-6">
        <div v-for="item in storeApp.recentMovements" :key="item.id" class="flex items-center justify-between group">
          <div class="flex items-center gap-4">
            <div class="w-10 h-10 rounded-full bg-zinc-100 flex items-center justify-center text-zinc-500 group-hover:bg-zinc-900 group-hover:text-white transition-colors">
              <Package class="w-5 h-5" />
            </div>
            <div>
              <p class="font-bold text-sm text-zinc-900">{{ item.title }}</p>
              <p class="text-xs text-zinc-500">{{ item.warehouse }} • {{ item.time }}</p>
            </div>
          </div>
          <div class="text-right">
            <p :class="['text-sm font-bold', item.qty.startsWith('-') ? 'text-rose-600' : 'text-emerald-600']">{{ item.qty }}</p>
            <p class="text-[10px] text-zinc-400 uppercase font-bold">{{ item.status }}</p>
          </div>
        </div>
      </div>
      <div v-else class="py-6 text-center text-zinc-400 text-xs font-medium">
        No hay registros de movimientos recientes en inventario.
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue';
import { useStoreApp } from '@/stores/storeApp';
import { ShoppingBag, History, Tag, Package, ChevronLeft, MoreVertical } from 'lucide-vue-next';
import { onMounted } from 'vue';
import type { WarehouseType } from '@/types';

const storeApp = useStoreApp();
const selectedWarehouse = ref<WarehouseType | null>(null);

onMounted(() => {
  storeApp.fetchProducts();
  storeApp.fetchSiteConfigAndOptions();
});

const iconMap: Record<string, any> = {
  ShoppingBag,
  History,
  Tag
};

const warehouses = computed(() => {
  return storeApp.catalogOptions.warehouses.map(w => ({
    type: w.type as WarehouseType,
    icon: iconMap[w.iconName] || Tag,
    color: w.color,
    description: w.description
  }));
});

const getWarehouseInfo = (type: WarehouseType) => {
  return warehouses.value.find(w => w.type === type);
};

const getProductsInWarehouse = (type: WarehouseType) => {
  return storeApp.products.filter(p => p.warehouse === type);
};

const getWarehouseStockCount = (type: WarehouseType) => {
  const warehouseProducts = getProductsInWarehouse(type);
  return warehouseProducts.reduce((sum, p) => sum + p.sizes.reduce((s, sz) => s + sz.stock, 0), 0);
};

const calculateWarehouseValue = (type: WarehouseType) => {
  const warehouseProducts = getProductsInWarehouse(type);
  return warehouseProducts.reduce((sum, p) => {
    const stock = p.sizes.reduce((s, size) => s + size.stock, 0);
    return sum + (p.discountedPrice * stock);
  }, 0);
};

const getWarehouseCapacity = (type: WarehouseType) => {
  const stock = getWarehouseStockCount(type);
  const total = totalItemsCount.value || 1;
  return Math.min(100, Math.max(10, Math.round((stock / total) * 100)));
};

const totalItemsCount = computed(() => {
  return storeApp.products.reduce((sum, p) => sum + p.sizes.reduce((s, sz) => s + sz.stock, 0), 0);
});
</script>
