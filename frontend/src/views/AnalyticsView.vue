<template>
  <div class="max-w-7xl mx-auto p-6 space-y-8">
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
      <div>
        <h1 class="text-4xl font-black tracking-tighter text-zinc-900 uppercase">Analítica</h1>
        <p class="text-zinc-500 font-medium">Reportes detallados y métricas de rendimiento</p>
      </div>
      <div class="flex gap-2">
        <div class="px-4 py-2 bg-zinc-100 rounded-full text-xs font-bold uppercase tracking-widest text-zinc-600 flex items-center gap-2">
          <Calendar class="w-3.5 h-3.5" /> Últimos 30 días
        </div>
      </div>
    </div>

    <!-- Report Tabs -->
    <div class="space-y-8">
      <div class="overflow-x-auto pb-2 no-scrollbar">
        <div class="bg-zinc-100 p-1 rounded-full inline-flex min-w-max">
          <button 
            @click="activeReport = 'resumen'"
            :class="['rounded-full font-bold uppercase tracking-widest text-[10px] h-10 px-6 cursor-pointer transition-all', activeReport === 'resumen' ? 'bg-zinc-900 text-white shadow-sm' : 'text-zinc-600 hover:text-zinc-900']"
          >
            Resumen
          </button>
          <button 
            @click="activeReport = 'ventas'"
            :class="['rounded-full font-bold uppercase tracking-widest text-[10px] h-10 px-6 gap-2 flex items-center cursor-pointer transition-all', activeReport === 'ventas' ? 'bg-zinc-900 text-white shadow-sm' : 'text-zinc-600 hover:text-zinc-900']"
          >
            <DollarSign class="w-3.5 h-3.5" /> Ventas
          </button>
          <button 
            @click="activeReport = 'inventarios'"
            :class="['rounded-full font-bold uppercase tracking-widest text-[10px] h-10 px-6 gap-2 flex items-center cursor-pointer transition-all', activeReport === 'inventarios' ? 'bg-zinc-900 text-white shadow-sm' : 'text-zinc-600 hover:text-zinc-900']"
          >
            <Package class="w-3.5 h-3.5" /> Inventarios
          </button>
          <button 
            @click="activeReport = 'top-ventas'"
            :class="['rounded-full font-bold uppercase tracking-widest text-[10px] h-10 px-6 gap-2 flex items-center cursor-pointer transition-all', activeReport === 'top-ventas' ? 'bg-zinc-900 text-white shadow-sm' : 'text-zinc-600 hover:text-zinc-900']"
          >
            <Star class="w-3.5 h-3.5" /> Top Ventas
          </button>
          <button 
            @click="activeReport = 'lanzamientos'"
            :class="['rounded-full font-bold uppercase tracking-widest text-[10px] h-10 px-6 gap-2 flex items-center cursor-pointer transition-all', activeReport === 'lanzamientos' ? 'bg-zinc-900 text-white shadow-sm' : 'text-zinc-600 hover:text-zinc-900']"
          >
            <Rocket class="w-3.5 h-3.5" /> Lanzamientos
          </button>
          <button 
            @click="activeReport = 'ofertas'"
            :class="['rounded-full font-bold uppercase tracking-widest text-[10px] h-10 px-6 gap-2 flex items-center cursor-pointer transition-all', activeReport === 'ofertas' ? 'bg-zinc-900 text-white shadow-sm' : 'text-zinc-600 hover:text-zinc-900']"
          >
            <Zap class="w-3.5 h-3.5" /> Ofertas
          </button>
        </div>
      </div>

      <!-- Resumen View -->
      <div v-if="activeReport === 'resumen'" class="space-y-8">
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          <div
            v-for="stat in stats"
            :key="stat.label"
            class="bg-white border-2 border-zinc-100 shadow-sm hover:shadow-md transition-all rounded-[2rem] overflow-hidden p-6"
          >
            <div class="flex justify-between items-start">
              <div :class="['p-3 rounded-2xl', stat.bg, stat.color]">
                <component :is="stat.icon" class="w-6 h-6" />
              </div>
              <div :class="['flex items-center gap-1 text-xs font-bold', stat.trend === 'up' ? 'text-emerald-600' : 'text-rose-600']">
                {{ stat.change }}
                <ArrowUpRight v-if="stat.trend === 'up'" class="w-3 h-3" />
                <ArrowDownRight v-else class="w-3 h-3" />
              </div>
            </div>
            <div class="mt-4 space-y-1">
              <p class="text-zinc-500 text-xs font-bold uppercase tracking-widest">{{ stat.label }}</p>
              <p class="text-3xl font-black tracking-tighter text-zinc-900">{{ stat.value }}</p>
            </div>
          </div>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <div class="bg-white border-2 border-zinc-100 rounded-[2.5rem] shadow-sm overflow-hidden p-6">
            <div class="mb-4">
              <h3 class="text-xl font-black uppercase tracking-tight text-zinc-900">Ventas por Categoría</h3>
              <p class="text-xs text-zinc-500">Distribución de ingresos según el catálogo real</p>
            </div>
            <div class="space-y-4 p-4 bg-zinc-50/60 rounded-[2rem] border border-zinc-100">
              <div v-for="catItem in storeApp.salesByCategory" :key="catItem.category" class="space-y-1.5">
                <div class="flex justify-between text-xs font-bold">
                  <span class="text-zinc-800 uppercase tracking-wider">{{ catItem.category }}</span>
                  <span class="text-zinc-950 font-black">${{ catItem.amount.toLocaleString() }}</span>
                </div>
                <div class="w-full bg-zinc-200 h-2.5 rounded-full overflow-hidden">
                  <div 
                    class="h-full bg-zinc-900 rounded-full transition-all duration-500" 
                    :style="{ width: `${storeApp.totalRevenue > 0 ? (catItem.amount / storeApp.totalRevenue) * 100 : 20}%` }"
                  />
                </div>
              </div>
            </div>
          </div>

          <div class="bg-white border-2 border-zinc-100 rounded-[2.5rem] shadow-sm overflow-hidden p-6">
            <div class="mb-4">
              <h3 class="text-xl font-black uppercase tracking-tight text-zinc-900">Rendimiento de Productos</h3>
              <p class="text-xs text-zinc-500">Top 5 productos con mayor rotación</p>
            </div>
            <div class="divide-y divide-zinc-100">
              <div v-for="(item, idx) in storeApp.topSellingProducts" :key="item.product.id" class="flex items-center justify-between p-4 hover:bg-zinc-50 transition-colors rounded-xl">
                <div class="flex items-center gap-4">
                  <div class="w-10 h-10 bg-zinc-100 rounded-xl flex items-center justify-center text-zinc-900 font-black">
                    #{{ idx + 1 }}
                  </div>
                  <div>
                    <p class="font-bold text-sm text-zinc-900 uppercase leading-tight line-clamp-1">{{ item.product.description }}</p>
                    <p class="text-xs text-zinc-400 font-semibold">{{ item.product.category }} • {{ item.product.type }}</p>
                  </div>
                </div>
                <div class="text-right shrink-0">
                  <p class="font-black text-sm text-zinc-900">${{ item.totalRevenue.toLocaleString() }}</p>
                  <p class="text-[10px] font-bold text-emerald-600 uppercase">{{ item.unitsSold }} ventas</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Specific Report Views -->
      <div v-else class="space-y-6">
        <div class="bg-white border-2 border-zinc-100 rounded-[2.5rem] shadow-sm overflow-hidden p-8 space-y-6">
          <div class="flex items-center gap-4 border-b border-zinc-100 pb-6">
            <div :class="['p-3 rounded-2xl bg-zinc-50', getReportData(activeReport).color]">
              <component :is="getReportData(activeReport).icon" class="w-6 h-6" />
            </div>
            <div>
              <h3 class="text-2xl font-black uppercase tracking-tight text-zinc-900">{{ getReportData(activeReport).title }}</h3>
              <p class="text-xs text-zinc-500">{{ getReportData(activeReport).description }}</p>
            </div>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            <div v-for="metric in dynamicReportMetrics" :key="metric.label" class="p-6 bg-zinc-50 rounded-[2rem] border border-zinc-100 space-y-1">
              <p class="text-zinc-400 text-[10px] font-black uppercase tracking-widest">{{ metric.label }}</p>
              <p class="text-2xl font-black text-zinc-900">{{ metric.value }}</p>
            </div>
          </div>

          <div class="h-64 bg-zinc-50/50 rounded-[2rem] border-2 border-dashed border-zinc-200 flex items-center justify-center p-6 text-center">
            <div class="space-y-2">
              <PieChart class="w-10 h-10 text-zinc-300 mx-auto" />
              <p class="text-zinc-600 font-bold uppercase tracking-widest text-xs">Datos Sincronizados con el Middleware C2M</p>
              <p class="text-zinc-400 text-xs">Información en tiempo real de pedidos (PostgreSQL) y catálogo (MongoDB)</p>
            </div>
          </div>
        </div>
      </div>

    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useStoreApp } from '@/stores/storeApp';
import { 
  BarChart, TrendingUp, Users, ShoppingBag, DollarSign, ArrowUpRight, 
  ArrowDownRight, Package, Star, Zap, Rocket, PieChart, Calendar 
} from 'lucide-vue-next';

const storeApp = useStoreApp();
const activeReport = ref('resumen');

onMounted(() => {
  storeApp.fetchProducts();
  storeApp.fetchOrders();
});

const stats = computed(() => [
  { 
    label: 'Ventas Totales', 
    value: `$${storeApp.totalRevenue.toLocaleString()}`, 
    change: '+12.5%', 
    trend: 'up', 
    icon: DollarSign, 
    color: 'text-emerald-600', 
    bg: 'bg-emerald-50' 
  },
  { 
    label: 'Pedidos Procesados', 
    value: `${storeApp.completedOrders.length}`, 
    change: '+8.2%', 
    trend: 'up', 
    icon: ShoppingBag, 
    color: 'text-blue-600', 
    bg: 'bg-blue-50' 
  },
  { 
    label: 'Clientes Activos', 
    value: `${storeApp.uniqueCustomersCount}`, 
    change: '+5.0%', 
    trend: 'up', 
    icon: Users, 
    color: 'text-indigo-600', 
    bg: 'bg-indigo-50' 
  },
  { 
    label: 'Stock en Inventario', 
    value: `${storeApp.totalInventoryStock} u.`, 
    change: '+1.5%', 
    trend: 'up', 
    icon: TrendingUp, 
    color: 'text-amber-600', 
    bg: 'bg-amber-50' 
  },
]);

const dynamicReportMetrics = computed(() => {
  switch (activeReport.value) {
    case 'ventas':
      return [
        { label: 'Total Transacciones', value: `${storeApp.completedOrders.length}` },
        { label: 'Ingresos Totales', value: `$${storeApp.totalRevenue.toLocaleString()}` },
        { label: 'Ticket Promedio', value: storeApp.completedOrders.length > 0 ? `$${Math.round(storeApp.totalRevenue / storeApp.completedOrders.length).toLocaleString()}` : '$0' }
      ];
    case 'inventarios':
      return [
        { label: 'Unidades en Stock', value: `${storeApp.totalInventoryStock} u.` },
        { label: 'Valorización Inventario', value: `$${(storeApp.totalInventoryValue / 1000000).toFixed(1)}M` },
        { label: 'Variedad de Productos', value: `${storeApp.products.length}` }
      ];
    case 'top-ventas':
      return [
        { label: 'Producto #1 Vendido', value: storeApp.topSellingProducts[0]?.product.type || 'N/A' },
        { label: 'Ventas Producto #1', value: `${storeApp.topSellingProducts[0]?.unitsSold || 0} u.` },
        { label: 'Ingresos Top #1', value: `$${(storeApp.topSellingProducts[0]?.totalRevenue || 0).toLocaleString()}` }
      ];
    case 'lanzamientos': {
      const preventaProds = storeApp.products.filter(p => p.warehouse === 'Bodega Preventa');
      return [
        { label: 'Novedades / Preventa', value: `${preventaProds.length}` },
        { label: 'Stock Preventa', value: `${preventaProds.reduce((sum, p) => sum + p.sizes.reduce((s, sz) => s + sz.stock, 0), 0)} u.` },
        { label: 'Valorización Preventa', value: `$${preventaProds.reduce((sum, p) => sum + (p.discountedPrice * p.sizes.reduce((s, sz) => s + sz.stock, 0)), 0).toLocaleString()}` }
      ];
    }
    case 'ofertas': {
      const offerProds = storeApp.products.filter(p => p.discount > 0);
      const maxDesc = offerProds.length > 0 ? Math.max(...offerProds.map(p => p.discount)) : 0;
      return [
        { label: 'Productos en Oferta', value: `${offerProds.length}` },
        { label: 'Descuento Máximo', value: `${maxDesc}% OFF` },
        { label: 'Categorías con Oferta', value: `${new Set(offerProds.map(p => p.category)).size}` }
      ];
    }
    default:
      return [
        { label: 'Métrica 1', value: '100' },
        { label: 'Métrica 2', value: '$0' },
        { label: 'Métrica 3', value: '100%' }
      ];
  }
});

const getReportData = (report: string) => {
  switch (report) {
    case 'ventas':
      return { title: 'Reporte de Ventas', description: 'Análisis detallado de transacciones e ingresos recibidos', icon: DollarSign, color: 'text-emerald-600' };
    case 'inventarios':
      return { title: 'Reporte de Inventarios', description: 'Estado de stock, rotación y valorización de bodegas', icon: Package, color: 'text-blue-600' };
    case 'top-ventas':
      return { title: 'Top Ventas de Productos', description: 'Ranking de los artículos más populares en la tienda', icon: Star, color: 'text-amber-600' };
    case 'lanzamientos':
      return { title: 'Ventas Lanzamiento', description: 'Rendimiento de nuevos artículos en el catálogo', icon: Rocket, color: 'text-indigo-600' };
    case 'ofertas':
      return { title: 'Ventas Ofertas', description: 'Impacto de promociones y porcentajes de descuento', icon: Zap, color: 'text-rose-600' };
    default:
      return { title: 'Reporte', description: 'Detalle de analítica', icon: BarChart, color: 'text-zinc-900' };
  }
};
</script>
