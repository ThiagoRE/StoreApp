<template>
  <div class="max-w-7xl mx-auto p-6 space-y-8">
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
      <div>
        <h1 class="text-4xl font-black tracking-tighter text-zinc-900 uppercase">Logística</h1>
        <p class="text-zinc-500 font-medium">Gestión integral de despachos y cadena de suministro</p>
      </div>
    </div>

    <!-- Tabs switcher -->
    <div class="space-y-8">
      <div class="bg-zinc-100 p-1 rounded-full w-full max-w-md flex">
        <button 
          @click="activeTab = 'intra-loggy'"
          :class="['flex-1 rounded-full font-bold uppercase tracking-widest text-[10px] h-10 transition-all cursor-pointer', activeTab === 'intra-loggy' ? 'bg-zinc-900 text-white shadow-sm' : 'text-zinc-600 hover:text-zinc-900']"
        >
          Intra-Loggy
        </button>
        <button 
          @click="activeTab = 'out-loggy'"
          :class="['flex-1 rounded-full font-bold uppercase tracking-widest text-[10px] h-10 transition-all cursor-pointer', activeTab === 'out-loggy' ? 'bg-zinc-900 text-white shadow-sm' : 'text-zinc-600 hover:text-zinc-900']"
        >
          Out-Loggy
        </button>
        <button 
          @click="activeTab = 'cedi'"
          :class="['flex-1 rounded-full font-bold uppercase tracking-widest text-[10px] h-10 transition-all cursor-pointer', activeTab === 'cedi' ? 'bg-zinc-900 text-white shadow-sm' : 'text-zinc-600 hover:text-zinc-900']"
        >
          CEDI Unificación
        </button>
      </div>

      <!-- Tab 1: Intra-Loggy -->
      <div v-if="activeTab === 'intra-loggy'" class="space-y-6">
        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div class="bg-zinc-900 text-white rounded-[2rem] p-6 flex items-center gap-4">
            <div class="p-3 bg-white/10 rounded-2xl">
              <ClipboardList class="w-6 h-6" />
            </div>
            <div>
              <p class="text-zinc-400 text-xs font-bold uppercase tracking-widest">Pendientes</p>
              <p class="text-2xl font-black">{{ pendingOrders.filter(o => o.status === 'Pendiente').length }}</p>
            </div>
          </div>
          <div class="bg-blue-600 text-white rounded-[2rem] p-6 flex items-center gap-4">
            <div class="p-3 bg-white/10 rounded-2xl">
              <Package class="w-6 h-6" />
            </div>
            <div>
              <p class="text-blue-100 text-xs font-bold uppercase tracking-widest">En Picking</p>
              <p class="text-2xl font-black">{{ pendingOrders.filter(o => o.status === 'En Banda de Picking').length }}</p>
            </div>
          </div>
          <div class="bg-rose-600 text-white rounded-[2rem] p-6 flex items-center gap-4">
            <div class="p-3 bg-white/10 rounded-2xl">
              <AlertCircle class="w-6 h-6" />
            </div>
            <div>
              <p class="text-rose-100 text-xs font-bold uppercase tracking-widest">Novedades</p>
              <p class="text-2xl font-black">{{ pendingOrders.filter(o => o.status === 'Novedad en Picking').length }}</p>
            </div>
          </div>
        </div>

        <div class="space-y-4">
          <div
            v-for="order in pendingOrders"
            :key="order.id"
            class="bg-white border-2 border-zinc-100 rounded-3xl overflow-hidden hover:shadow-md transition-all"
          >
            <div class="flex flex-col md:flex-row items-stretch">
              <div class="p-6 flex-1 space-y-4">
                <div class="flex items-center justify-between">
                  <div class="flex items-center gap-3">
                    <span class="rounded-full px-3 py-1 font-bold text-xs bg-zinc-50 border border-zinc-200 text-zinc-700">
                      {{ order.id }}
                    </span>
                    <span class="text-zinc-400 text-xs font-bold uppercase tracking-widest">{{ order.date }}</span>
                  </div>
                  <span 
                    :class="[
                      'rounded-full px-3 py-1 font-bold text-[10px] uppercase tracking-widest',
                      order.status === 'Pendiente' ? 'bg-zinc-100 text-zinc-600' : 
                      order.status === 'En Banda de Picking' ? 'bg-blue-100 text-blue-600' : 
                      order.status === 'Novedad en Picking' ? 'bg-rose-100 text-rose-600' : 
                      'bg-emerald-100 text-emerald-600'
                    ]"
                  >
                    {{ order.status }}
                  </span>
                </div>
                
                <div>
                  <h3 class="text-lg font-black text-zinc-900 uppercase">{{ order.customerName }}</h3>
                  <p class="text-zinc-500 text-sm font-medium">
                    {{ order.items.map(i => `${i.quantity}x ${i.description}`).join(', ') }}
                  </p>
                </div>

                <div v-if="order.novelty" class="flex items-center gap-2 p-3 bg-rose-50 rounded-2xl text-rose-600">
                  <AlertCircle class="w-4 h-4" />
                  <span class="text-xs font-bold uppercase tracking-widest">Novedad: {{ order.novelty }}</span>
                </div>
              </div>

              <div class="bg-zinc-50 p-6 flex items-center justify-center border-t md:border-t-0 md:border-l border-zinc-100 min-w-[240px]">
                <button 
                  v-if="order.status === 'Pendiente'"
                  @click="updateOrderStatus(order.id, 'En Banda de Picking')"
                  class="w-full rounded-2xl bg-zinc-900 text-white h-12 font-bold uppercase tracking-widest gap-2 flex items-center justify-center hover:bg-zinc-800 cursor-pointer"
                >
                  Procesar Pedido <ArrowRight class="w-4 h-4" />
                </button>

                <div v-else-if="order.status === 'En Banda de Picking'" class="flex flex-col gap-2 w-full">
                  <button 
                    @click="updateOrderStatus(order.id, 'Picking Finalizado con Éxito')"
                    class="w-full rounded-2xl bg-emerald-600 text-white h-12 font-bold uppercase tracking-widest gap-2 flex items-center justify-center hover:bg-emerald-700 cursor-pointer"
                  >
                    Finalizar Picking <CheckCircle2 class="w-4 h-4" />
                  </button>
                  <div class="relative">
                    <button 
                      @click="toggleNoveltyMenu(order.id)"
                      class="w-full rounded-2xl h-12 font-bold uppercase tracking-widest text-xs text-rose-600 border border-rose-100 bg-white hover:bg-rose-50 cursor-pointer"
                    >
                      Reportar Novedad
                    </button>
                    <div v-if="openNoveltyMenuId === order.id" class="absolute left-0 right-0 top-14 bg-white border border-zinc-200 rounded-xl shadow-xl z-20 py-2">
                      <button 
                        @click="updateOrderStatus(order.id, 'Novedad en Picking', 'Producto Faltante'); openNoveltyMenuId = null"
                        class="w-full text-left px-4 py-2 hover:bg-zinc-50 font-bold uppercase text-xs tracking-widest text-zinc-800 cursor-pointer"
                      >
                        Producto Faltante
                      </button>
                      <button 
                        @click="updateOrderStatus(order.id, 'Novedad en Picking', 'Reprocesar Pedido'); openNoveltyMenuId = null"
                        class="w-full text-left px-4 py-2 hover:bg-zinc-50 font-bold uppercase text-xs tracking-widest text-zinc-800 cursor-pointer"
                      >
                        Reprocesar Pedido
                      </button>
                    </div>
                  </div>
                </div>

                <button 
                  v-else-if="order.status === 'Novedad en Picking'"
                  @click="updateOrderStatus(order.id, 'En Banda de Picking')"
                  class="w-full rounded-2xl bg-zinc-900 text-white h-12 font-bold uppercase tracking-widest gap-2 flex items-center justify-center hover:bg-zinc-800 cursor-pointer"
                >
                  Reintentar Picking <ArrowRight class="w-4 h-4" />
                </button>

                <button 
                  v-else-if="order.status === 'Picking Finalizado con Éxito'"
                  @click="updateOrderStatus(order.id, 'Facturado')"
                  class="w-full rounded-2xl bg-indigo-600 text-white h-12 font-bold uppercase tracking-widest gap-2 flex items-center justify-center hover:bg-indigo-700 cursor-pointer"
                >
                  Generar Factura <FileText class="w-4 h-4" />
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Tab 2: Out-Loggy -->
      <div v-else-if="activeTab === 'out-loggy'" class="space-y-6">
        <div class="flex items-center justify-between">
          <div class="relative flex-1 max-w-md">
            <Search class="absolute left-3 top-3 w-4 h-4 text-zinc-400" />
            <input 
              placeholder="Buscar por factura o guía..." 
              class="w-full pl-10 pr-4 h-11 rounded-full border border-zinc-200 bg-zinc-50 focus:bg-white transition-all text-sm outline-none"
            />
          </div>
          <button class="rounded-full bg-zinc-900 text-white gap-2 font-bold uppercase tracking-widest text-xs h-11 px-6 flex items-center cursor-pointer hover:bg-zinc-800">
            <Printer class="w-4 h-4" /> Generar Guías Masivas
          </button>
        </div>

        <div class="bg-white border-2 border-zinc-100 rounded-[2.5rem] overflow-hidden shadow-sm">
          <table class="w-full text-left border-collapse">
            <thead>
              <tr class="bg-zinc-50 border-b border-zinc-100">
                <th class="p-6 text-[10px] font-black uppercase tracking-widest text-zinc-400">Pedido / Factura</th>
                <th class="p-6 text-[10px] font-black uppercase tracking-widest text-zinc-400">Cliente</th>
                <th class="p-6 text-[10px] font-black uppercase tracking-widest text-zinc-400">Estado</th>
                <th class="p-6 text-[10px] font-black uppercase tracking-widest text-zinc-400">Acciones</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-zinc-100">
              <tr v-for="order in processedOrders" :key="order.id" class="hover:bg-zinc-50/50 transition-colors">
                <td class="p-6">
                  <div class="space-y-1">
                    <p class="font-black text-zinc-900">{{ order.id }}</p>
                    <p class="text-xs font-bold text-indigo-600">{{ order.invoiceNumber }}</p>
                  </div>
                </td>
                <td class="p-6">
                  <p class="font-bold text-zinc-900">{{ order.customerName }}</p>
                  <p class="text-xs text-zinc-400">{{ order.date }}</p>
                </td>
                <td class="p-6">
                  <span class="rounded-full px-3 py-1 font-bold text-[10px] uppercase tracking-widest bg-emerald-100 text-emerald-600">
                    {{ order.status }}
                  </span>
                </td>
                <td class="p-6">
                  <div class="flex items-center gap-2">
                    <button class="rounded-xl font-bold uppercase text-[10px] tracking-widest gap-2 px-3 py-1.5 border border-zinc-200 hover:bg-zinc-50 flex items-center cursor-pointer">
                      <FileDown class="w-3 h-3" /> Guía
                    </button>
                    <button class="p-1.5 rounded-full text-zinc-400 hover:text-zinc-900 cursor-pointer">
                      <MoreVertical class="w-4 h-4" />
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
          <div v-if="processedOrders.length === 0" class="py-20 text-center space-y-4">
            <Truck class="w-12 h-12 text-zinc-100 mx-auto" />
            <p class="text-zinc-400 font-medium">No hay pedidos procesados aún</p>
          </div>
        </div>
      </div>

      <!-- Tab 3: CEDI Unificación -->
      <div v-else-if="activeTab === 'cedi'" class="space-y-8">
        <div class="bg-zinc-900 text-white rounded-[2.5rem] border-none overflow-hidden p-10">
          <div class="flex flex-col md:flex-row items-center justify-between gap-8">
            <div class="space-y-4 text-center md:text-left">
              <div class="inline-flex items-center gap-2 px-4 py-2 bg-white/10 rounded-full text-zinc-400 text-[10px] font-black uppercase tracking-widest">
                <Scan class="w-3 h-3" /> Terminal de Unificación CEDI
              </div>
              <h2 class="text-4xl font-black tracking-tighter">Escaneo de Pedidos Multi-Tienda</h2>
              <p class="text-zinc-400 max-w-md">Lea el código de barras del producto para unificar el pedido del cliente y preparar el despacho final.</p>
            </div>
            
            <form @submit.prevent="handleScan" class="w-full max-w-sm">
              <div class="relative">
                <Barcode class="absolute left-4 top-4 w-6 h-6 text-zinc-500" />
                <input 
                  v-model="scannedCode"
                  placeholder="Escanear Código..."
                  class="w-full h-14 pl-14 pr-6 bg-white/5 border border-white/10 rounded-2xl text-lg font-bold focus:bg-white/10 focus:border-white/20 outline-none transition-all"
                />
              </div>
            </form>
          </div>
        </div>

        <div class="space-y-4">
          <div class="flex items-center justify-between">
            <h3 class="text-xl font-black uppercase tracking-tight text-zinc-900">Pedidos Unificados ({{ unifiedOrders.length }})</h3>
            <button v-if="unifiedOrders.length > 0" @click="unifiedOrders = []" class="rounded-full text-xs font-bold uppercase tracking-widest border border-zinc-200 px-4 py-1.5 hover:bg-zinc-50 cursor-pointer">
              Limpiar Lista
            </button>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            <div
              v-for="order in unifiedOrders"
              :key="order.id"
              class="bg-white border-2 border-zinc-100 rounded-3xl overflow-hidden hover:shadow-lg transition-all p-6 space-y-4"
            >
              <div class="flex justify-between items-start">
                <span class="bg-emerald-100 text-emerald-600 rounded-full font-black text-[10px] uppercase tracking-widest px-3 py-1">
                  Unificado con Éxito
                </span>
                <Barcode class="w-5 h-5 text-zinc-300" />
              </div>
              <div>
                <p class="text-[10px] font-black text-zinc-400 uppercase tracking-widest mb-1">{{ order.id }}</p>
                <h4 class="text-lg font-black text-zinc-900 uppercase">{{ order.customerName }}</h4>
              </div>
              <div class="pt-4 border-t border-zinc-100 flex justify-between items-center">
                <span class="text-xs font-bold text-zinc-500">{{ order.items.length }} Productos</span>
                <button class="rounded-xl bg-zinc-900 text-white font-bold uppercase text-[10px] tracking-widest px-4 py-2 hover:bg-zinc-800 cursor-pointer">
                  Despachar
                </button>
              </div>
            </div>
          </div>

          <div v-if="unifiedOrders.length === 0" class="py-20 text-center border-2 border-dashed border-zinc-100 rounded-[2.5rem] space-y-4">
            <Layers class="w-12 h-12 text-zinc-100 mx-auto" />
            <p class="text-zinc-400 font-medium">No hay pedidos escaneados para unificación</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue';
import { useStoreApp } from '@/stores/storeApp';
import { onMounted } from 'vue';
import { 
  Truck, Package, ClipboardList, CheckCircle2, AlertCircle, 
  FileText, ArrowRight, MoreVertical, Search, Printer, FileDown, 
  Barcode, Scan, Layers 
} from 'lucide-vue-next';
import type { Order, OrderStatus, PickingNovelty } from '@/types';

const storeApp = useStoreApp();
const activeTab = ref('intra-loggy');
const openNoveltyMenuId = ref<string | null>(null);
const scannedCode = ref('');
const unifiedOrders = ref<Order[]>([]);

onMounted(() => {
  storeApp.fetchOrders();
});

const allOrders = computed(() => {
  return storeApp.completedOrders;
});

const pendingOrders = computed(() => {
  return allOrders.value.filter(o => o.status !== 'Facturado' && o.status !== 'Despachado');
});

const processedOrders = computed(() => {
  return allOrders.value.filter(o => o.status === 'Facturado' || o.status === 'Despachado');
});

const toggleNoveltyMenu = (id: string) => {
  openNoveltyMenuId.value = openNoveltyMenuId.value === id ? null : id;
};

const updateOrderStatus = async (orderId: string, status: OrderStatus, novelty?: PickingNovelty) => {
  await storeApp.updateOrderStatus(orderId, status, novelty);
};

const handleScan = () => {
  const code = scannedCode.value.trim();
  const order = allOrders.value.find(o => o.barcode === code || o.id === code);
  if (order && !unifiedOrders.value.find(o => o.id === order.id)) {
    unifiedOrders.value.unshift(order);
    scannedCode.value = '';
  }
};
</script>
