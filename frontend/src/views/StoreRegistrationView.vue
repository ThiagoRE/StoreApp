<template>
  <div class="max-w-4xl mx-auto p-4 sm:p-6 my-6">
    <div class="bg-white border-2 border-zinc-200 shadow-xl rounded-3xl overflow-hidden">
      <!-- Header -->
      <div class="bg-zinc-900 text-white p-6 sm:p-8 flex items-center justify-between">
        <div class="flex items-center gap-3">
          <div class="p-3 bg-white/10 rounded-xl backdrop-blur-md">
            <Building2 class="w-7 h-7 text-indigo-400" />
          </div>
          <div>
            <h2 class="text-2xl sm:text-3xl font-black tracking-tight">Registro Inicial de Tienda</h2>
            <p class="text-zinc-400 text-xs sm:text-sm mt-0.5">Configura la información legal, comercial y tu perfil desde el primer instante</p>
          </div>
        </div>
        <Sparkles class="w-6 h-6 text-indigo-400 hidden sm:block" />
      </div>

      <!-- Registration Form -->
      <div class="p-6 sm:p-8">
        <form @submit.prevent="handleSubmit" class="space-y-8">
          <!-- Error Alert -->
          <div v-if="errorMessage" class="p-4 bg-rose-50 border-2 border-rose-200 rounded-2xl flex items-center gap-3 text-rose-800 text-xs font-bold">
            <AlertCircle class="w-5 h-5 text-rose-600 shrink-0" />
            <span>{{ errorMessage }}</span>
          </div>

          <!-- Section 1: Logo & Commercial Identity -->
          <div class="space-y-4">
            <h3 class="text-base font-black text-zinc-900 flex items-center gap-2 pb-2 border-b border-zinc-100">
              <Sparkles class="w-5 h-5 text-indigo-600" />
              1. Identidad de Marca & Logo de Perfil
            </h3>

            <div class="grid grid-cols-1 md:grid-cols-3 gap-6 items-start">
              <!-- Preview Box -->
              <div class="flex flex-col items-center justify-center p-4 bg-zinc-50 border-2 border-dashed border-zinc-200 rounded-2xl text-center">
                <div class="w-24 h-24 rounded-2xl overflow-hidden bg-white border-2 border-zinc-200 shadow-md mb-2 flex items-center justify-center">
                  <img 
                    v-if="formData.brandLogo" 
                    :src="formData.brandLogo" 
                    alt="Logo" 
                    class="w-full h-full object-cover"
                  />
                  <div v-else class="w-full h-full bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center text-white font-black text-xl">
                    {{ formData.brandName ? formData.brandName.substring(0, 2).toUpperCase() : 'ST' }}
                  </div>
                </div>
                <span class="text-xs font-bold text-zinc-700">Logo de la Tienda</span>
                <span class="text-[10px] text-zinc-400">Previsualización inicial</span>
              </div>

              <!-- Inputs -->
              <div class="md:col-span-2 space-y-4">
                <div>
                  <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block mb-1">Nombre Comercial de Marca *</label>
                  <div class="relative">
                    <StoreIcon class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3.5" />
                    <input 
                      v-model="formData.brandName"
                      required
                      placeholder="Ej: Taller Medellín Confecciones"
                      class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-indigo-600 text-sm font-semibold transition-all"
                    />
                  </div>
                </div>

                <div>
                  <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block mb-1">Eslogan Comercial Inicial</label>
                  <div class="relative">
                    <Quote class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3.5" />
                    <input 
                      v-model="formData.slogan"
                      placeholder="Ej: Confección de Alta Calidad & Tejidos Sostenibles"
                      class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-indigo-600 text-sm font-medium transition-all"
                    />
                  </div>
                </div>

                <div>
                  <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block mb-1">URL de la Foto / Logo de Perfil</label>
                  <div class="relative">
                    <ImageIcon class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3.5" />
                    <input 
                      v-model="formData.brandLogo"
                      type="url"
                      placeholder="https://ejemplo.com/logo-tienda.png"
                      class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-indigo-600 text-sm font-medium transition-all"
                    />
                  </div>
                  <div class="mt-2 flex flex-wrap gap-1.5 items-center">
                    <span class="text-[10px] font-bold text-zinc-400 uppercase">Usar Preset:</span>
                    <button 
                      type="button"
                      v-for="(logo, idx) in logoPresets" 
                      :key="idx"
                      @click="formData.brandLogo = logo.url"
                      class="px-2 py-0.5 text-[10px] font-bold bg-zinc-100 hover:bg-indigo-100 hover:text-indigo-700 text-zinc-700 rounded transition-all border border-zinc-200 cursor-pointer"
                    >
                      {{ logo.name }}
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Section 2: Contact & Access Credentials -->
          <div class="space-y-4">
            <h3 class="text-base font-black text-zinc-900 flex items-center gap-2 pb-2 border-b border-zinc-100">
              <Mail class="w-5 h-5 text-indigo-600" />
              2. Datos de Contacto & Clave de Acceso
            </h3>

            <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block mb-1">Email Corporativo *</label>
                <div class="relative">
                  <Mail class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3.5" />
                  <input 
                    v-model="formData.email"
                    type="email"
                    required
                    placeholder="contacto@mitienda.co"
                    class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-indigo-600 text-sm font-medium transition-all"
                  />
                </div>
              </div>

              <div>
                <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block mb-1">Teléfono Corporativo *</label>
                <div class="relative">
                  <Phone class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3.5" />
                  <input 
                    v-model="formData.telefono"
                    required
                    placeholder="+57 300 123 4567"
                    class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-indigo-600 text-sm font-medium transition-all"
                  />
                </div>
              </div>

              <div>
                <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block mb-1">Contraseña de Tienda *</label>
                <div class="relative">
                  <KeyRound class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3.5" />
                  <input 
                    v-model="formData.password"
                    type="password"
                    required
                    placeholder="••••••••••••"
                    class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-indigo-600 text-sm font-medium transition-all"
                  />
                </div>
              </div>
            </div>
          </div>

          <!-- Section 3: Legal & Physical Location -->
          <div class="space-y-4">
            <h3 class="text-base font-black text-zinc-900 flex items-center gap-2 pb-2 border-b border-zinc-100">
              <MapPin class="w-5 h-5 text-indigo-600" />
              3. Información Legal, Ubicación & Capacidad
            </h3>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block mb-1">NIT *</label>
                <div class="relative">
                  <CreditCard class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3.5" />
                  <input 
                    v-model="formData.nit"
                    required
                    placeholder="Ej: 900.123.456-7"
                    class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-indigo-600 text-sm font-medium transition-all"
                  />
                </div>
              </div>

              <div>
                <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block mb-1">Razón Social *</label>
                <div class="relative">
                  <Building2 class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3.5" />
                  <input 
                    v-model="formData.razonSocial"
                    required
                    placeholder="Nombre legal de la empresa"
                    class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-indigo-600 text-sm font-medium transition-all"
                  />
                </div>
              </div>

              <div class="md:col-span-2">
                <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block mb-1">Dirección Física *</label>
                <div class="relative">
                  <MapPin class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3.5" />
                  <input 
                    v-model="formData.direccion"
                    required
                    placeholder="Calle 10 # 43A - 20"
                    class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-indigo-600 text-sm font-medium transition-all"
                  />
                </div>
              </div>

              <div>
                <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block mb-1">Ciudad *</label>
                <div class="relative">
                  <Building class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3.5" />
                  <input 
                    v-model="formData.city"
                    required
                    placeholder="Medellín"
                    class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-indigo-600 text-sm font-medium transition-all"
                  />
                </div>
              </div>

              <div>
                <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block mb-1">Departamento *</label>
                <div class="relative">
                  <Compass class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3.5" />
                  <input 
                    v-model="formData.department"
                    required
                    placeholder="Antioquia"
                    class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-indigo-600 text-sm font-medium transition-all"
                  />
                </div>
              </div>

              <div class="md:col-span-2">
                <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block mb-1">Capacidad Instalada Estimada (Unidades/mes)</label>
                <div class="relative">
                  <Factory class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3.5" />
                  <input 
                    v-model.number="formData.installedCapacityUnits"
                    type="number"
                    placeholder="5000"
                    class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-indigo-600 text-sm font-medium transition-all"
                  />
                </div>
              </div>
            </div>
          </div>

          <!-- Section 4: Categories & Age Target -->
          <div class="space-y-4">
            <h3 class="text-base font-black text-zinc-900 pb-2 border-b border-zinc-100">
              4. Categorías de Comercialización & Audiencia
            </h3>

            <div class="flex flex-wrap gap-6 p-4 bg-zinc-50 rounded-2xl border border-zinc-200">
              <div v-for="cat in (['Ropa', 'Hogar', 'Cuidado Personal', 'Deportes', 'Tecnología'] as Category[])" :key="cat" class="flex items-center space-x-3">
                <input 
                  type="checkbox"
                  :id="`cat-${cat}`" 
                  :checked="formData.categories?.includes(cat)"
                  @change="handleCategoryChange(cat)"
                  class="w-4 h-4 rounded text-indigo-600 focus:ring-indigo-600 cursor-pointer"
                />
                <label :for="`cat-${cat}`" class="cursor-pointer font-semibold text-sm text-zinc-800">{{ cat }}</label>
              </div>
            </div>

            <div class="flex items-center space-x-3 p-4 bg-amber-50 rounded-2xl border border-amber-200">
              <input 
                type="checkbox"
                id="target" 
                v-model="formData.target18Plus"
                class="w-4 h-4 rounded text-amber-600 focus:ring-amber-600 cursor-pointer"
              />
              <div class="grid gap-1 leading-none">
                <label for="target" class="font-bold text-amber-950 cursor-pointer text-xs uppercase tracking-wider">Target +18 Años</label>
                <p class="text-xs text-amber-800">
                  Marque esta casilla si la oferta comercial incluye productos exclusivamente para adultos.
                </p>
              </div>
            </div>
          </div>

          <!-- Submit Button -->
          <button 
            type="submit" 
            :disabled="isLoading"
            class="w-full h-14 text-sm font-black uppercase tracking-wider bg-zinc-900 hover:bg-zinc-800 disabled:opacity-50 text-white rounded-2xl transition-all shadow-xl flex items-center justify-center gap-3 cursor-pointer"
          >
            <Loader2 v-if="isLoading" class="w-5 h-5 animate-spin" />
            <span v-else>Completar Registro & Activar Mi Perfil</span>
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue';
import { useRouter } from 'vue-router';
import { useStoreApp } from '@/stores/storeApp';
import { 
  Building2, Sparkles, Store as StoreIcon, Quote, Image as ImageIcon, Mail, Phone, 
  KeyRound, CreditCard, MapPin, Building, Compass, Factory, AlertCircle, Loader2 
} from 'lucide-vue-next';
import type { Category } from '@/types';

const router = useRouter();
const storeApp = useStoreApp();

const isLoading = ref(false);
const errorMessage = ref('');

const logoPresets = [
  { name: 'Moda Medellín', url: '/cdn/uploads/logo_taller_medellin.webp' },
  { name: 'Confecciones Cali', url: '/cdn/uploads/logo_confecciones_cali.webp' },
  { name: 'Creaciones Bogotá', url: '/cdn/uploads/logo_creaciones_bogota.webp' },
  { name: 'Calzado Bucaramanga', url: '/cdn/uploads/logo_calzado_bucaramanga.webp' },
  { name: 'Moda Caribe', url: '/cdn/uploads/logo_moda_caribe.webp' },
];

const formData = reactive({
  nit: '',
  razonSocial: '',
  brandName: '',
  brandLogo: '',
  slogan: '',
  direccion: '',
  telefono: '',
  email: '',
  password: '',
  city: 'Medellín',
  department: 'Antioquia',
  installedCapacityUnits: 5000,
  categories: ['Ropa', 'Hogar'] as Category[],
  target18Plus: false
});

const handleCategoryChange = (category: Category) => {
  if (formData.categories.includes(category)) {
    formData.categories = formData.categories.filter(c => c !== category);
  } else {
    formData.categories.push(category);
  }
};

const handleSubmit = async () => {
  if (!formData.nit || !formData.brandName || !formData.email || !formData.password) {
    errorMessage.value = 'Por favor complete todos los campos requeridos (*)';
    return;
  }

  isLoading.value = true;
  errorMessage.value = '';

  try {
    const res = await storeApp.registerWorkshop(formData);
    if (res && res.success) {
      router.push('/store-profile');
    }
  } catch (err: any) {
    errorMessage.value = err.message || 'Error durante el registro de la tienda.';
  } finally {
    isLoading.value = false;
  }
};
</script>
