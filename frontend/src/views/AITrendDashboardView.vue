<template>
  <div class="max-w-7xl mx-auto p-6 space-y-8">
    <!-- Header -->
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
      <div>
        <div class="inline-flex items-center gap-2 px-3 py-1 bg-indigo-50 text-indigo-600 rounded-full text-[10px] font-black uppercase tracking-widest mb-2">
          <Sparkles class="w-3.5 h-3.5" /> Motor Inteligente C2M
        </div>
        <h1 class="text-4xl font-black tracking-tighter text-zinc-900 uppercase">Detección de Tendencias & Inspección IP</h1>
        <p class="text-zinc-500 font-medium">Social listening en TikTok/Instagram, inferencia CLIP y protección de marcas</p>
      </div>

      <button 
        @click="runSocialListening"
        :disabled="loading"
        class="rounded-full bg-zinc-900 text-white gap-2 font-bold uppercase tracking-widest text-xs h-12 px-6 flex items-center justify-center cursor-pointer hover:bg-zinc-800 transition-all shadow-md"
      >
        <RefreshCw :class="['w-4 h-4', loading ? 'animate-spin' : '']" />
        Actualizar Tendencias Virales
      </button>
    </div>

    <!-- Cards Stats Grid -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
      <div class="bg-white border-2 border-zinc-100 rounded-3xl p-6 space-y-2">
        <p class="text-zinc-400 text-[10px] font-black uppercase tracking-widest">Hashtags Rastreados</p>
        <p class="text-3xl font-black text-zinc-900">147.2K</p>
        <span class="text-emerald-600 text-xs font-bold flex items-center gap-1"><TrendingUp class="w-3.5 h-3.5" /> +24% en 24h</span>
      </div>

      <div class="bg-white border-2 border-zinc-100 rounded-3xl p-6 space-y-2">
        <p class="text-zinc-400 text-[10px] font-black uppercase tracking-widest">Infección CLIP / Visión</p>
        <p class="text-3xl font-black text-indigo-600">94.8%</p>
        <span class="text-zinc-500 text-xs font-medium">Precisión de Paleta & Corte</span>
      </div>

      <div class="bg-white border-2 border-zinc-100 rounded-3xl p-6 space-y-2">
        <p class="text-zinc-400 text-[10px] font-black uppercase tracking-widest">Protección IP (Bloqueos)</p>
        <p class="text-3xl font-black text-rose-600">3 Ítems</p>
        <span class="text-rose-600 text-xs font-bold">Similitud > 85% SIC</span>
      </div>

      <div class="bg-white border-2 border-zinc-100 rounded-3xl p-6 space-y-2">
        <p class="text-zinc-400 text-[10px] font-black uppercase tracking-widest">Reorden Automático TR</p>
        <p class="text-3xl font-black text-emerald-600">5 SKU's</p>
        <span class="text-emerald-600 text-xs font-bold">Producción Masiva Activada</span>
      </div>
    </div>

    <!-- Social Listening Trends List -->
    <div class="bg-white border-2 border-zinc-100 rounded-[2.5rem] p-8 space-y-6">
      <h2 class="text-2xl font-black uppercase tracking-tight text-zinc-900 flex items-center gap-3">
        <Share2 class="w-6 h-6 text-indigo-600" /> Tendencias Virales en Colombia (Social Listening)
      </h2>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div 
          v-for="trend in trends" 
          :key="trend.id"
          class="bg-zinc-50 border border-zinc-200/80 rounded-3xl p-6 space-y-4 hover:shadow-md transition-all"
        >
          <div class="flex items-center justify-between">
            <span class="rounded-full px-3 py-1 bg-zinc-900 text-white font-black text-[10px] uppercase tracking-widest">
              {{ trend.platform }}
            </span>
            <span class="text-emerald-600 font-black text-sm flex items-center gap-1">
              🔥 {{ trend.viralScore }} Score
            </span>
          </div>

          <div>
            <h3 class="text-xl font-black text-zinc-900">{{ trend.keyword }}</h3>
            <p class="text-zinc-500 text-xs font-medium">Volumen 24h: {{ trend.volume24h.toLocaleString() }} menciones</p>
          </div>

          <div class="flex items-center justify-between pt-4 border-t border-zinc-200/60 text-xs font-bold">
            <span class="text-zinc-600">Corte Sugerido: <strong class="text-zinc-900">{{ trend.recommendedCut }}</strong></span>
            <div class="flex gap-1">
              <span v-for="c in trend.colorPalette" :key="c" class="w-4 h-4 rounded-full border border-black/20" :style="{ backgroundColor: c }" />
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- IP Inspection Tool Tester -->
    <div class="bg-zinc-900 text-white rounded-[2.5rem] p-8 space-y-6">
      <div class="flex items-center gap-3">
        <ShieldAlert class="w-7 h-7 text-amber-400" />
        <div>
          <h2 class="text-2xl font-black uppercase tracking-tight">Probador del IP Protection Engine</h2>
          <p class="text-zinc-400 text-xs">Inspección de similitud vectorial de marcas registradas en la Superintendencia de Industria y Comercio (SIC)</p>
        </div>
      </div>

      <div class="flex flex-col md:flex-row gap-4">
        <input 
          v-model="inspectProductName"
          placeholder="Nombre del producto a inspeccionar..." 
          class="flex-1 h-14 bg-white/10 border border-white/20 rounded-2xl px-6 font-bold text-white outline-none focus:bg-white/20 transition-all placeholder:text-zinc-500"
        />
        <button 
          @click="testIPInspection"
          class="h-14 px-8 rounded-2xl bg-indigo-600 text-white font-bold uppercase tracking-widest text-xs hover:bg-indigo-700 cursor-pointer transition-all"
        >
          Ejecutar Inspección Vectorial
        </button>
      </div>

      <div v-if="ipResult" class="p-6 rounded-2xl border" :class="ipResult.isBlocked ? 'bg-rose-950/60 border-rose-500/50 text-rose-200' : 'bg-emerald-950/60 border-emerald-500/50 text-emerald-200'">
        <div class="flex items-center justify-between mb-2">
          <span class="font-black text-sm uppercase tracking-widest">{{ ipResult.status }}</span>
          <span class="text-lg font-black">{{ ipResult.similarityPercentage }}% Similitud</span>
        </div>
        <p class="text-xs font-medium">{{ ipResult.message }}</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { Sparkles, RefreshCw, TrendingUp, Share2, ShieldAlert } from 'lucide-vue-next';
import { getSocialTrendsAPI, inspectIPAPI } from '@/services/api';

const loading = ref(false);
const trends = ref<any[]>([]);
const inspectProductName = ref('');
const ipResult = ref<any>(null);

onMounted(async () => {
  await runSocialListening();
});

const runSocialListening = async () => {
  loading.value = true;
  try {
    const res = await getSocialTrendsAPI();
    trends.value = res;
  } catch (err) {
    console.warn('Error en Social Listening API:', err);
  } finally {
    loading.value = false;
  }
};

const testIPInspection = async () => {
  if (!inspectProductName.value) return;
  try {
    const res = await inspectIPAPI(inspectProductName.value, 'https://cdn.com/image.webp');
    ipResult.value = res;
  } catch (err) {
    console.warn('Error en IP Inspection API:', err);
  }
};
</script>
