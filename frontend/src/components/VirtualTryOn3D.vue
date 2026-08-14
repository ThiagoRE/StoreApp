<template>
  <div class="bg-zinc-900 text-white rounded-[2.5rem] p-6 shadow-2xl space-y-6 overflow-hidden relative border border-white/10 max-w-2xl mx-auto">
    <!-- Header -->
    <div class="flex items-center justify-between">
      <div class="flex items-center gap-3">
        <div class="p-3 bg-gradient-to-br from-indigo-500/30 to-purple-500/30 rounded-2xl border border-indigo-400/40 text-indigo-300">
          <Sparkles class="w-6 h-6 animate-pulse" />
        </div>
        <div>
          <h3 class="text-xl font-black uppercase tracking-tight text-white flex items-center gap-2">
            Probador Virtual 3D & WebXR
            <span class="bg-emerald-500/20 text-emerald-300 text-[10px] font-black uppercase px-2 py-0.5 rounded-full border border-emerald-500/40">
              WebXR Live
            </span>
          </h3>
          <p class="text-xs text-zinc-400 font-medium">Simulación 3D interactiva con rotación 360° y caída de tela (ARCore / ARKit)</p>
        </div>
      </div>
      <button 
        @click="$emit('close')" 
        class="w-8 h-8 rounded-full bg-white/10 hover:bg-white/20 flex items-center justify-center text-zinc-400 hover:text-white cursor-pointer transition-colors"
      >
        <X class="w-4 h-4" />
      </button>
    </div>

    <!-- 3D Canvas / Viewport Simulation -->
    <div 
      ref="canvasContainer"
      class="relative aspect-4/3 bg-zinc-950 rounded-3xl border border-white/15 flex items-center justify-center overflow-hidden cursor-grab active:cursor-grabbing select-none shadow-inner"
      @mousedown="startDrag"
      @mousemove="onDrag"
      @mouseup="stopDrag"
      @mouseleave="stopDrag"
      @touchstart="startDragTouch"
      @touchmove="onDragTouch"
      @touchend="stopDrag"
    >
      <!-- Camera Feed Mode for WebXR AR Simulation -->
      <div v-if="isArModeActive" class="absolute inset-0 z-0 bg-black">
        <video ref="cameraVideo" autoplay playsinline class="w-full h-full object-cover opacity-80" />
        <!-- AR Positioning Guidelines Overlay -->
        <div class="absolute inset-0 border-4 border-dashed border-indigo-400/40 rounded-3xl pointer-events-none flex items-center justify-center">
          <div class="text-center bg-black/60 backdrop-blur-md p-3 rounded-2xl border border-white/20">
            <Camera class="w-6 h-6 text-indigo-400 mx-auto animate-bounce mb-1" />
            <p class="text-[10px] font-bold text-indigo-200">Alinea el cuerpo con el visor AR</p>
          </div>
        </div>
      </div>

      <!-- 3D Stage Background Effects -->
      <div v-else class="absolute inset-0 bg-[radial-gradient(ellipse_at_top,#1e1b4b_0%,#09090b_100%)] pointer-events-none" />

      <!-- Interactive 3D Rendered Garment Box Stage -->
      <div 
        class="relative z-10 transition-transform duration-75 flex flex-col items-center justify-center"
        :style="{ transform: `rotateY(${rotationY}deg) rotateX(${rotationX}deg) scale(${zoomLevel})` }"
      >
        <!-- 3D Lighting Shadow Layer -->
        <div class="absolute -bottom-8 w-40 h-8 bg-indigo-500/20 blur-xl rounded-full pointer-events-none" />

        <div class="relative w-36 h-44 bg-gradient-to-b from-indigo-500/30 via-purple-500/20 to-zinc-900/80 border-2 border-indigo-400/50 rounded-3xl flex flex-col items-center justify-center shadow-2xl backdrop-blur-sm">
          <Shirt :class="['w-20 h-20 transition-all duration-300 drop-shadow-2xl', activeColorClass]" />
          
          <div class="absolute top-2 right-2 bg-black/60 backdrop-blur-md px-2 py-0.5 rounded-full text-[9px] font-bold text-indigo-300 border border-white/10">
            360° Drag
          </div>

          <span class="absolute bottom-2 text-[10px] font-black tracking-widest uppercase bg-black/80 px-2.5 py-0.5 rounded-full text-indigo-300 border border-indigo-400/40">
            Talla: {{ selectedSize }}
          </span>
        </div>
      </div>

      <!-- Overlay Status Info -->
      <div class="absolute bottom-4 left-4 right-4 z-20 flex items-center justify-between pointer-events-none">
        <div class="bg-black/70 backdrop-blur-md px-3 py-1.5 rounded-2xl border border-white/10 text-xs">
          <p class="font-bold text-zinc-200 uppercase tracking-wide text-[11px]">{{ productName || 'Chaqueta Oversize C2M' }}</p>
          <p class="text-[10px] text-emerald-400 font-semibold flex items-center gap-1">
            <CheckCircle2 class="w-3 h-3" /> Caída de Tela: {{ selectedFabric }} (98% Precisión)
          </p>
        </div>

        <!-- Rotation indicator badge -->
        <div class="bg-black/70 backdrop-blur-md px-2.5 py-1.5 rounded-2xl border border-white/10 text-[10px] text-zinc-400 flex items-center gap-1">
          <RotateCcw class="w-3 h-3 animate-spin" /> Rotación Y: {{ Math.round(rotationY) }}°
        </div>
      </div>
    </div>

    <!-- Controls Panel -->
    <div class="space-y-4 pt-2 border-t border-white/10">
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <!-- Color Picker -->
        <div>
          <label class="text-[10px] font-black uppercase tracking-widest text-zinc-400 mb-2 block">Tono de Tela</label>
          <div class="flex gap-2">
            <button 
              v-for="color in colors" 
              :key="color.name"
              @click="selectedColor = color.name"
              :class="['h-9 px-2.5 rounded-xl border text-[11px] font-bold transition-all flex items-center gap-1.5 cursor-pointer', selectedColor === color.name ? 'border-white bg-white/20 text-white shadow-md' : 'border-white/10 bg-white/5 text-zinc-400 hover:bg-white/10']"
            >
              <span class="w-3 h-3 rounded-full border border-white/20" :style="{ backgroundColor: color.hex }" />
              {{ color.name }}
            </button>
          </div>
        </div>

        <!-- Size Selector -->
        <div>
          <label class="text-[10px] font-black uppercase tracking-widest text-zinc-400 mb-2 block">Simular Talla</label>
          <div class="flex gap-1.5">
            <button 
              v-for="size in ['S', 'M', 'L', 'XL']" 
              :key="size"
              @click="selectedSize = size"
              :class="['w-9 h-9 rounded-xl border text-xs font-black transition-all cursor-pointer', selectedSize === size ? 'border-indigo-400 bg-indigo-600 text-white shadow-lg shadow-indigo-500/30' : 'border-white/10 bg-white/5 text-zinc-400 hover:bg-white/10']"
            >
              {{ size }}
            </button>
          </div>
        </div>

        <!-- Fabric Selection -->
        <div>
          <label class="text-[10px] font-black uppercase tracking-widest text-zinc-400 mb-2 block">Textura / Tela</label>
          <select 
            v-model="selectedFabric" 
            class="w-full h-9 px-3 rounded-xl border border-white/15 bg-zinc-800 text-xs font-bold text-zinc-200 focus:outline-none cursor-pointer"
          >
            <option value="Denim 100% Algodón">Denim 100% Algodón (Fabricato)</option>
            <option value="Lino Colombiano">Lino Colombiano Ligero</option>
            <option value="Algodón Jersey 180g">Algodón Jersey 180g</option>
          </select>
        </div>
      </div>

      <!-- Action Buttons (WebXR / AR Activation & Reset) -->
      <div class="flex items-center justify-between pt-2">
        <button 
          @click="toggleArMode"
          :class="['px-4 py-2.5 rounded-xl text-xs font-black uppercase tracking-wider flex items-center gap-2 transition-all cursor-pointer', isArModeActive ? 'bg-rose-600 hover:bg-rose-500 text-white' : 'bg-indigo-600 hover:bg-indigo-500 text-white shadow-lg shadow-indigo-500/25']"
        >
          <Camera class="w-4 h-4" />
          {{ isArModeActive ? 'Desactivar Modo AR WebXR' : 'Activar WebXR / Cámara AR' }}
        </button>

        <button 
          @click="resetView"
          class="px-3 py-2 bg-white/10 hover:bg-white/20 rounded-xl text-xs font-bold text-zinc-300 flex items-center gap-1.5 cursor-pointer transition-colors"
        >
          <RotateCcw class="w-3.5 h-3.5" /> Restablecer 3D
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onUnmounted } from 'vue';
import { Sparkles, Shirt, CheckCircle2, X, Camera, RotateCcw } from 'lucide-vue-next';

const props = defineProps<{
  productName?: string;
}>();

defineEmits(['close']);

const selectedSize = ref('M');
const selectedColor = ref('Azul Índigo');
const selectedFabric = ref('Denim 100% Algodón');

const rotationY = ref(0);
const rotationX = ref(0);
const zoomLevel = ref(1.0);
const isDragging = ref(false);
const startX = ref(0);
const startY = ref(0);

const isArModeActive = ref(false);
const cameraVideo = ref<HTMLVideoElement | null>(null);
let mediaStream: MediaStream | null = null;

const colors = [
  { name: 'Azul Índigo', hex: '#3B82F6', colorClass: 'text-blue-400' },
  { name: 'Negro Azabache', hex: '#18181B', colorClass: 'text-zinc-300' },
  { name: 'Rojo Carmesí', hex: '#EF4444', colorClass: 'text-rose-400' },
];

const activeColorClass = computed(() => {
  const found = colors.find(c => c.name === selectedColor.value);
  return found ? found.colorClass : 'text-indigo-400';
});

const startDrag = (e: MouseEvent) => {
  isDragging.value = true;
  startX.value = e.clientX;
  startY.value = e.clientY;
};

const onDrag = (e: MouseEvent) => {
  if (!isDragging.value) return;
  const deltaX = e.clientX - startX.value;
  const deltaY = e.clientY - startY.value;
  rotationY.value += deltaX * 0.8;
  rotationX.value = Math.max(-30, Math.min(30, rotationX.value - deltaY * 0.4));
  startX.value = e.clientX;
  startY.value = e.clientY;
};

const startDragTouch = (e: TouchEvent) => {
  if (e.touches.length === 1) {
    isDragging.value = true;
    startX.value = e.touches[0].clientX;
    startY.value = e.touches[0].clientY;
  }
};

const onDragTouch = (e: TouchEvent) => {
  if (!isDragging.value || e.touches.length !== 1) return;
  const deltaX = e.touches[0].clientX - startX.value;
  const deltaY = e.touches[0].clientY - startY.value;
  rotationY.value += deltaX * 0.8;
  rotationX.value = Math.max(-30, Math.min(30, rotationX.value - deltaY * 0.4));
  startX.value = e.touches[0].clientX;
  startY.value = e.touches[0].clientY;
};

const stopDrag = () => {
  isDragging.value = false;
};

const resetView = () => {
  rotationY.value = 0;
  rotationX.value = 0;
  zoomLevel.value = 1.0;
};

const toggleArMode = async () => {
  if (isArModeActive.value) {
    stopCamera();
    isArModeActive.value = false;
  } else {
    isArModeActive.value = true;
    try {
      if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
        mediaStream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'user' } });
        if (cameraVideo.value) {
          cameraVideo.value.srcObject = mediaStream;
        }
      }
    } catch (e) {
      console.warn("Acceso a la cámara WebXR no disponible o denegado:", e);
    }
  }
};

const stopCamera = () => {
  if (mediaStream) {
    mediaStream.getTracks().forEach(track => track.stop());
    mediaStream = null;
  }
};

onUnmounted(() => {
  stopCamera();
});
</script>
