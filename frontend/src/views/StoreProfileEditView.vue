<template>
  <div class="max-w-4xl mx-auto p-4 sm:p-6 my-6">
    <!-- Breadcrumb & Header -->
    <div class="mb-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <div class="flex items-center gap-2 text-xs font-semibold text-zinc-500 mb-1">
          <router-link to="/" class="hover:text-zinc-900 transition-colors">Inicio</router-link>
          <span>/</span>
          <router-link to="/inventory" class="hover:text-zinc-900 transition-colors">Panel Tienda</router-link>
          <span>/</span>
          <span class="text-zinc-900">Editar Perfil</span>
        </div>
        <h1 class="text-2xl sm:text-3xl font-black text-zinc-900 tracking-tight flex items-center gap-3">
          <Building2 class="w-7 h-7 text-indigo-600" />
          Editar Perfil de Mi Tienda
        </h1>
        <p class="text-zinc-500 text-xs sm:text-sm mt-1">
          Actualiza el logo, eslogan, ubicación física, correo de recuperación y detalles de tu comercio
        </p>
      </div>

      <div class="flex items-center gap-2">
        <button 
          v-if="storeApp.store?.id || storeApp.store?.brandName"
          @click="router.push(`/store/${storeApp.store.id || storeApp.store.brandName}`)"
          class="px-4 h-10 border border-zinc-300 hover:bg-zinc-100 text-zinc-800 text-xs font-bold rounded-xl flex items-center gap-2 transition-all cursor-pointer"
        >
          <Eye class="w-4 h-4 text-zinc-600" />
          Ver Tienda Pública
        </button>
        <button 
          @click="router.push('/inventory')"
          class="px-4 h-10 bg-zinc-900 hover:bg-zinc-800 text-white text-xs font-bold rounded-xl flex items-center gap-2 transition-all cursor-pointer shadow-md"
        >
          <ArrowLeft class="w-4 h-4" />
          Ir al Inventario
        </button>
      </div>
    </div>

    <!-- Active Store Status Banner -->
    <div v-if="!storeApp.store" class="p-8 bg-amber-50 border-2 border-amber-200 rounded-3xl text-center space-y-4 shadow-sm">
      <div class="w-14 h-14 bg-amber-100 text-amber-700 rounded-full flex items-center justify-center mx-auto">
        <StoreIcon class="w-8 h-8" />
      </div>
      <div>
        <h3 class="text-lg font-bold text-amber-950">No hay una sesión de tienda activa</h3>
        <p class="text-xs text-amber-800 mt-1 max-w-md mx-auto">
          Para editar la información de tu establecimiento, debes iniciar sesión con las credenciales corporativas o NIT de tu tienda.
        </p>
      </div>
      <button 
        @click="router.push('/store-login')"
        class="px-6 h-11 bg-amber-600 hover:bg-amber-700 text-white text-xs font-bold uppercase tracking-wider rounded-xl transition-all cursor-pointer shadow-md"
      >
        Iniciar Sesión de Tienda
      </button>
    </div>

    <!-- Profile Edit Form -->
    <div v-else class="space-y-6">
      <!-- Success Toast / Alert -->
      <Transition
        enter-active-class="transition duration-300 ease-out"
        enter-from-class="opacity-0 -translate-y-2"
        enter-to-class="opacity-100 translate-y-0"
        leave-active-class="transition duration-200 ease-in"
        leave-from-class="opacity-100 translate-y-0"
        leave-to-class="opacity-0 -translate-y-2"
      >
        <div v-if="successMessage" class="p-4 bg-emerald-50 border-2 border-emerald-200 rounded-2xl flex items-center justify-between gap-3 text-emerald-900 text-sm font-semibold shadow-sm">
          <div class="flex items-center gap-3">
            <CheckCircle2 class="w-5 h-5 text-emerald-600 shrink-0" />
            <span>{{ successMessage }}</span>
          </div>
          <button @click="successMessage = ''" class="text-emerald-700 hover:text-emerald-950">
            <X class="w-4 h-4" />
          </button>
        </div>
      </Transition>

      <!-- Error Alert -->
      <div v-if="errorMessage" class="p-4 bg-rose-50 border-2 border-rose-200 rounded-2xl flex items-center gap-3 text-rose-800 text-sm font-semibold shadow-sm">
        <AlertCircle class="w-5 h-5 text-rose-600 shrink-0" />
        <span>{{ errorMessage }}</span>
      </div>

      <form @submit.prevent="handleSaveProfile" class="space-y-6">
        <!-- Section 1: Logo & Brand Identity -->
        <div class="bg-white border-2 border-zinc-200 rounded-3xl p-6 sm:p-8 shadow-sm">
          <h2 class="text-lg font-black text-zinc-900 flex items-center gap-2 mb-6 pb-3 border-b border-zinc-100">
            <Sparkles class="w-5 h-5 text-indigo-600" />
            Identidad de Marca & Logo
          </h2>

          <div class="grid grid-cols-1 md:grid-cols-3 gap-6 items-start">
            <!-- Logo Preview Card -->
            <div class="flex flex-col items-center justify-center p-6 bg-zinc-50 border-2 border-dashed border-zinc-200 rounded-2xl text-center">
              <div class="relative w-28 h-28 rounded-2xl overflow-hidden bg-white border-2 border-zinc-200 shadow-md mb-3 flex items-center justify-center group">
                <img 
                  v-if="form.brandLogo" 
                  :src="form.brandLogo" 
                  alt="Logo Tienda" 
                  class="w-full h-full object-cover"
                  @error="onImageError"
                />
                <div v-else class="w-full h-full bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center text-white font-black text-2xl">
                  {{ form.brandName ? form.brandName.substring(0, 2).toUpperCase() : 'ST' }}
                </div>
              </div>
              <p class="text-xs font-bold text-zinc-700">Vista Previa del Logo</p>
              <p class="text-[10px] text-zinc-400 mt-0.5">Visible en catálogo y compras</p>
            </div>

            <!-- Fields -->
            <div class="md:col-span-2 space-y-4">
              <div>
                <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block mb-1.5">
                  URL de la Foto / Logo de Perfil
                </label>
                <div class="relative">
                  <Image class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3.5" />
                  <input 
                    v-model="form.brandLogo"
                    type="url"
                    placeholder="https://ejemplo.com/mi-logo.png"
                    class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-indigo-600 text-sm font-medium transition-all"
                  />
                </div>
                <div class="mt-2 flex flex-wrap gap-2">
                  <span class="text-[11px] font-semibold text-zinc-500 self-center">Preajustes Rápidos:</span>
                  <button 
                    type="button"
                    v-for="(logo, idx) in logoPresets" 
                    :key="idx"
                    @click="form.brandLogo = logo.url"
                    class="px-2.5 py-1 text-[11px] font-bold bg-zinc-100 hover:bg-indigo-100 hover:text-indigo-700 text-zinc-700 rounded-lg transition-all border border-zinc-200 cursor-pointer"
                  >
                    {{ logo.name }}
                  </button>
                </div>
              </div>

              <div>
                <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block mb-1.5">
                  Nombre Comercial de Marca
                </label>
                <div class="relative">
                  <StoreIcon class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3.5" />
                  <input 
                    v-model="form.brandName"
                    required
                    placeholder="Ej: Taller Medellín 01"
                    class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-indigo-600 text-sm font-semibold transition-all"
                  />
                </div>
              </div>

              <div>
                <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block mb-1.5">
                  Eslogan / Descripción Comercial Corta
                </label>
                <div class="relative">
                  <Quote class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3.5" />
                  <input 
                    v-model="form.slogan"
                    placeholder="Ej: Moda Sostenible y Alta Densidad Textil Medellín"
                    class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-indigo-600 text-sm font-medium transition-all"
                  />
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Section 2: Contact Information & Recovery Email -->
        <div class="bg-white border-2 border-zinc-200 rounded-3xl p-6 sm:p-8 shadow-sm">
          <h2 class="text-lg font-black text-zinc-900 flex items-center gap-2 mb-6 pb-3 border-b border-zinc-100">
            <Mail class="w-5 h-5 text-indigo-600" />
            Contacto Corporativo & Email de Recuperación
          </h2>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block mb-1.5">
                Correo Electrónico (Contacto / Recuperación de Cuenta)
              </label>
              <div class="relative">
                <Mail class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3.5" />
                <input 
                  v-model="form.email"
                  type="email"
                  required
                  placeholder="contacto@empresa.com"
                  class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-indigo-600 text-sm font-medium transition-all"
                />
              </div>
              <p class="text-[11px] text-zinc-500 mt-1">Este correo se usará para comunicaciones corporativas e inicio de sesión.</p>
            </div>

            <div>
              <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block mb-1.5">
                Teléfono de Atención / WhatsApp Corporativo
              </label>
              <div class="relative">
                <Phone class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3.5" />
                <input 
                  v-model="form.telefono"
                  required
                  placeholder="+57 300 123 4567"
                  class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-indigo-600 text-sm font-medium transition-all"
                />
              </div>
            </div>
          </div>
        </div>

        <!-- Section 3: Physical Location & Capacity -->
        <div class="bg-white border-2 border-zinc-200 rounded-3xl p-6 sm:p-8 shadow-sm">
          <h2 class="text-lg font-black text-zinc-900 flex items-center gap-2 mb-6 pb-3 border-b border-zinc-100">
            <MapPin class="w-5 h-5 text-indigo-600" />
            Ubicación Física & Capacidad de Producción
          </h2>

          <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div class="sm:col-span-3">
              <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block mb-1.5">
                Dirección Física de la Tienda / Taller
              </label>
              <div class="relative">
                <MapPin class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3.5" />
                <input 
                  v-model="form.direccion"
                  required
                  placeholder="Calle 10 # 43A - 20"
                  class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-indigo-600 text-sm font-medium transition-all"
                />
              </div>
            </div>

            <div>
              <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block mb-1.5">
                Ciudad
              </label>
              <div class="relative">
                <Building class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3.5" />
                <input 
                  v-model="form.city"
                  placeholder="Medellín"
                  class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-indigo-600 text-sm font-medium transition-all"
                />
              </div>
            </div>

            <div>
              <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block mb-1.5">
                Departamento
              </label>
              <div class="relative">
                <Compass class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3.5" />
                <input 
                  v-model="form.department"
                  placeholder="Antioquia"
                  class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-indigo-600 text-sm font-medium transition-all"
                />
              </div>
            </div>

            <div>
              <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block mb-1.5">
                Capacidad Instalada (Unidades/mes)
              </label>
              <div class="relative">
                <Factory class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3.5" />
                <input 
                  v-model.number="form.installedCapacity"
                  type="number"
                  placeholder="5000"
                  class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-indigo-600 text-sm font-medium transition-all"
                />
              </div>
            </div>
          </div>
        </div>

        <!-- Section 4: Legal & Administrative Data -->
        <div class="bg-white border-2 border-zinc-200 rounded-3xl p-6 sm:p-8 shadow-sm">
          <h2 class="text-lg font-black text-zinc-900 flex items-center gap-2 mb-6 pb-3 border-b border-zinc-100">
            <FileText class="w-5 h-5 text-indigo-600" />
            Datos Legales & Tributarios
          </h2>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block mb-1.5">
                Razón Social de la Empresa
              </label>
              <div class="relative">
                <Building2 class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3.5" />
                <input 
                  v-model="form.razonSocial"
                  required
                  placeholder="Confecciones Medellín S.A.S."
                  class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-indigo-600 text-sm font-medium transition-all"
                />
              </div>
            </div>

            <div>
              <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block mb-1.5">
                NIT / Identificación Tributaria
              </label>
              <div class="relative">
                <CreditCard class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3.5" />
                <input 
                  v-model="form.nit"
                  required
                  placeholder="901.234.567-1"
                  class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-indigo-600 text-sm font-medium transition-all"
                />
              </div>
            </div>
          </div>
        </div>

        <!-- Submit & Actions Bar -->
        <div class="flex flex-col sm:flex-row items-center justify-between gap-4 p-6 bg-zinc-900 rounded-3xl text-white shadow-xl">
          <div class="flex items-center gap-3">
            <ShieldCheck class="w-6 h-6 text-emerald-400 shrink-0" />
            <div>
              <p class="text-xs font-bold">Información Sincronizada con PostgreSQL</p>
              <p class="text-[11px] text-zinc-400">Los cambios se guardan de forma directa y permanente en la base de datos.</p>
            </div>
          </div>

          <div class="flex items-center gap-3 w-full sm:w-auto">
            <button 
              type="button" 
              @click="resetForm"
              class="flex-1 sm:flex-none px-5 h-12 border border-zinc-700 hover:bg-zinc-800 text-zinc-300 text-xs font-bold uppercase tracking-wider rounded-xl transition-all cursor-pointer"
            >
              Restablecer
            </button>
            <button 
              type="submit" 
              :disabled="isLoading"
              class="flex-1 sm:flex-none px-8 h-12 bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-xs font-black uppercase tracking-wider rounded-xl transition-all shadow-lg flex items-center justify-center gap-2 cursor-pointer"
            >
              <Loader2 v-if="isLoading" class="w-4 h-4 animate-spin" />
              <Save v-else class="w-4 h-4" />
              <span>Guardar Cambios de Perfil</span>
            </button>
          </div>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, watch } from 'vue';
import { useRouter } from 'vue-router';
import { useStoreApp } from '@/stores/storeApp';
import type { Store } from '@/types';
import { 
  Building2, Store as StoreIcon, Eye, ArrowLeft, Image, Sparkles, Quote, 
  Mail, Phone, MapPin, Building, Compass, Factory, FileText, CreditCard, 
  ShieldCheck, Loader2, Save, CheckCircle2, AlertCircle, X 
} from 'lucide-vue-next';

const router = useRouter();
const storeApp = useStoreApp();

const isLoading = ref(false);
const successMessage = ref('');
const errorMessage = ref('');

const logoPresets = [
  { name: 'Moda Medellín', url: '/cdn/uploads/logo_taller_medellin.webp' },
  { name: 'Confecciones Cali', url: '/cdn/uploads/logo_confecciones_cali.webp' },
  { name: 'Creaciones Bogotá', url: '/cdn/uploads/logo_creaciones_bogota.webp' },
  { name: 'Calzado Bucaramanga', url: '/cdn/uploads/logo_calzado_bucaramanga.webp' },
  { name: 'Moda Caribe', url: '/cdn/uploads/logo_moda_caribe.webp' },
];

const form = reactive({
  brandName: '',
  brandLogo: '',
  slogan: '',
  razonSocial: '',
  nit: '',
  email: '',
  telefono: '',
  direccion: '',
  city: 'Medellín',
  department: 'Antioquia',
  installedCapacity: 5000
});

const populateFormFromStore = (store: Store) => {
  form.brandName = store.brandName || '';
  form.brandLogo = store.brandLogo || '';
  form.slogan = store.slogan || '';
  form.razonSocial = store.razonSocial || '';
  form.nit = store.nit || '';
  form.email = store.email || '';
  form.telefono = store.telefono || '';
  form.direccion = store.direccion || '';
  form.city = store.city || 'Medellín';
  form.department = store.department || 'Antioquia';
  form.installedCapacity = store.installedCapacity || 5000;
};

onMounted(() => {
  if (storeApp.store) {
    populateFormFromStore(storeApp.store);
  }
});

watch(() => storeApp.store, (newStore) => {
  if (newStore) {
    populateFormFromStore(newStore);
  }
}, { immediate: true });

const resetForm = () => {
  if (storeApp.store) {
    populateFormFromStore(storeApp.store);
    successMessage.value = '';
    errorMessage.value = '';
  }
};

const onImageError = (e: Event) => {
  // If preview URL fails to load, keep value but don't break UI
};

const handleSaveProfile = async () => {
  if (!storeApp.store) {
    errorMessage.value = 'No hay una sesión de tienda activa.';
    return;
  }

  isLoading.value = true;
  errorMessage.value = '';
  successMessage.value = '';

  try {
    const updatedStore = await storeApp.updateStoreProfile({
      brandName: form.brandName,
      brandLogo: form.brandLogo,
      slogan: form.slogan,
      razonSocial: form.razonSocial,
      nit: form.nit,
      email: form.email,
      telefono: form.telefono,
      direccion: form.direccion,
      city: form.city,
      department: form.department,
      installedCapacity: form.installedCapacity
    });

    if (updatedStore) {
      successMessage.value = `¡El perfil de ${updatedStore.brandName} ha sido actualizado e integrado correctamente en la base de datos!`;
    }
  } catch (err: any) {
    errorMessage.value = err.message || 'Error al guardar la información del perfil en el servidor.';
  } finally {
    isLoading.value = false;
  }
};
</script>
