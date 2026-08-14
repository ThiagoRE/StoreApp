<template>
  <div class="max-w-6xl mx-auto p-6 space-y-8">
    <!-- Header -->
    <div class="text-center space-y-3">
      <div class="inline-flex items-center gap-2 px-4 py-1 bg-amber-500/10 text-amber-600 rounded-full text-xs font-black uppercase tracking-widest border border-amber-500/20">
        <Sparkles class="w-4 h-4" /> Gamificación Social & Recompensas LTV
      </div>
      <h1 class="text-4xl md:text-5xl font-black text-zinc-900 tracking-tighter uppercase">Ruleta de Premios C2M</h1>
      <p class="text-zinc-500 max-w-xl mx-auto font-medium text-sm">Gira la ruleta y gana cupones de descuento exclusivos adaptados a tu nivel de cliente (LTV).</p>
    </div>

    <!-- Main Interactive Grid -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 items-center">
      <!-- Wheel Stage -->
      <div class="bg-zinc-900 text-white rounded-[2.5rem] p-8 shadow-2xl space-y-6 flex flex-col items-center justify-center relative overflow-hidden">
        <div class="absolute -top-12 -left-12 w-40 h-40 bg-indigo-500/20 rounded-full blur-3xl pointer-events-none" />
        <div class="absolute -bottom-12 -right-12 w-40 h-40 bg-amber-500/20 rounded-full blur-3xl pointer-events-none" />

        <!-- Wheel Visual Canvas / CSS 3D Rotation -->
        <div class="relative w-64 h-64 md:w-72 md:h-72 flex items-center justify-center">
          <!-- Wheel Pointer Marker -->
          <div class="absolute -top-3 z-30 w-0 h-0 border-l-[14px] border-l-transparent border-r-[14px] border-r-transparent border-t-[24px] border-t-amber-400 drop-shadow-md" />

          <!-- Rotating Wheel Disc -->
          <div 
            :style="{ transform: `rotate(${rotationDegrees}deg)`, transition: isSpinning ? 'transform 4s cubic-bezier(0.15, 0.90, 0.25, 1.0)' : 'none' }"
            class="w-full h-full rounded-full border-4 border-amber-400/80 shadow-2xl bg-gradient-to-tr from-indigo-900 via-zinc-900 to-amber-900 flex items-center justify-center relative overflow-hidden"
          >
            <div class="absolute inset-0 bg-[radial-gradient(#ffffff20_1px,transparent_1px)] [background-size:12px_12px]" />
            <div class="text-center p-4 z-10 space-y-2">
              <Gift class="w-12 h-12 text-amber-400 mx-auto animate-bounce" />
              <p class="text-xs font-black uppercase tracking-widest text-zinc-300">RULETA C2M</p>
            </div>
          </div>
        </div>

        <!-- Spin Action Button -->
        <button 
          @click="handleSpinWheel"
          :disabled="isSpinning"
          class="w-full max-w-xs h-14 bg-gradient-to-r from-amber-400 to-amber-500 hover:from-amber-500 hover:to-amber-600 text-zinc-950 font-black uppercase tracking-wider rounded-2xl shadow-xl transition-all flex items-center justify-center gap-3 cursor-pointer disabled:opacity-50"
        >
          <RotateCw :class="['w-5 h-5', isSpinning ? 'animate-spin' : '']" />
          {{ isSpinning ? 'GIRANDO RULETA...' : '¡GIRAR Y GANAR!' }}
        </button>
      </div>

      <!-- User Rewards & LTV Status Card -->
      <div class="space-y-6">
        <!-- LTV Badge Tier Card -->
        <div class="bg-white border-2 border-zinc-200 rounded-3xl p-6 space-y-4 shadow-sm">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-xs font-black text-zinc-400 uppercase tracking-widest">Nivel de Cliente (LTV)</p>
              <h3 class="text-2xl font-black text-zinc-900">$620,000 COP</h3>
            </div>
            <span class="px-4 py-1.5 bg-amber-100 text-amber-800 rounded-full font-black text-xs uppercase tracking-widest flex items-center gap-1.5 border border-amber-300">
              <Crown class="w-4 h-4 text-amber-600" /> Nivel VIP C2M
            </span>
          </div>

          <div class="w-full bg-zinc-100 h-3 rounded-full overflow-hidden">
            <div class="bg-gradient-to-r from-amber-400 to-amber-500 h-full w-[85%] rounded-full" />
          </div>
          <p class="text-xs text-zinc-500 font-medium">¡Tienes acceso a la Ruleta VIP de recompensas por compras frecuentes!</p>
        </div>

        <!-- Won Rewards List -->
        <div class="bg-white border-2 border-zinc-200 rounded-3xl p-6 space-y-4 shadow-sm">
          <h3 class="text-lg font-black uppercase tracking-tight text-zinc-900 flex items-center gap-2">
            <Ticket class="w-5 h-5 text-indigo-600" /> Mis Cupones Ganados
          </h3>

          <div v-if="wonRewards.length === 0" class="text-center py-6 text-zinc-400 text-sm font-medium">
            Aún no has girado la ruleta hoy. ¡Prueba tu suerte!
          </div>

          <div v-else class="space-y-3">
            <div 
              v-for="reward in wonRewards" 
              :key="reward.couponCode"
              class="p-4 bg-gradient-to-r from-indigo-50 to-amber-50 border border-indigo-200/60 rounded-2xl flex items-center justify-between shadow-xs"
            >
              <div class="space-y-1">
                <p class="font-black text-sm text-zinc-900">{{ reward.title }}</p>
                <span class="inline-block px-2.5 py-0.5 bg-zinc-900 text-white rounded-md text-[10px] font-mono font-bold tracking-widest">
                  {{ reward.couponCode }}
                </span>
              </div>
              <button 
                @click="copyCoupon(reward.couponCode)"
                class="px-3 py-1.5 bg-white border border-zinc-300 hover:bg-zinc-100 rounded-xl text-xs font-bold text-zinc-800 transition-colors flex items-center gap-1.5 cursor-pointer"
              >
                <Copy class="w-3.5 h-3.5" /> Copiar
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import { Sparkles, Gift, RotateCw, Crown, Ticket, Copy } from 'lucide-vue-next';

const isSpinning = ref(false);
const rotationDegrees = ref(0);
const wonRewards = ref<Array<{ title: string; couponCode: string }>>([]);

const handleSpinWheel = async () => {
  if (isSpinning.value) return;

  isSpinning.value = true;
  const extraSpins = 1440 + Math.floor(Math.random() * 360);
  rotationDegrees.value += extraSpins;

  try {
    const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api/v1';
    const response = await fetch(`${API_BASE}/promotions/spin-wheel`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        userId: 'user-demo-ltv-999',
        customerLtvCOP: 620000.0
      })
    });

    const data = await response.json();
    setTimeout(() => {
      isSpinning.value = false;
      if (data.success && data.reward) {
        wonRewards.value.unshift({
          title: data.reward.title,
          couponCode: data.reward.couponCode
        });
      }
    }, 4000);
  } catch {
    setTimeout(() => {
      isSpinning.value = false;
    }, 4000);
  }
};

const copyCoupon = (code: string) => {
  navigator.clipboard.writeText(code);
  alert(`¡Código de cupón ${code} copiado al portapapeles!`);
};
</script>
