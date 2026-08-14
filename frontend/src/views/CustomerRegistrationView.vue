<template>
  <div class="max-w-2xl mx-auto p-6">
    <div class="bg-white border-2 border-zinc-200 shadow-xl rounded-3xl overflow-hidden">
      <!-- Top Header -->
      <div class="bg-zinc-900 text-white p-8">
        <div class="flex items-center justify-between">
          <div class="flex items-center gap-4">
            <div class="p-3 bg-white/10 rounded-full backdrop-blur-sm">
              <User class="w-8 h-8" />
            </div>
            <div>
              <h2 class="text-3xl font-bold">
                {{ storeApp.customer ? 'Perfil de Cliente' : (mode === 'login' ? 'Iniciar Sesión' : 'Registro de Cliente') }}
              </h2>
              <p class="text-zinc-400 text-sm">
                {{ storeApp.customer ? 'Gestiona tu cuenta y direcciones' : 'Accede a tu historial de compras y estado de pedidos' }}
              </p>
            </div>
          </div>
          <button 
            v-if="storeApp.customer" 
            @click="handleLogout"
            class="px-4 py-2 bg-red-600/80 hover:bg-red-600 text-white text-xs font-bold uppercase rounded-xl transition-all cursor-pointer flex items-center gap-2"
          >
            <LogOut class="w-4 h-4" /> Cerrar Sesión
          </button>
        </div>

        <!-- Mode Switcher Tabs (If not logged in) -->
        <div v-if="!storeApp.customer" class="flex gap-2 mt-6 p-1 bg-white/10 rounded-2xl backdrop-blur-xs">
          <button 
            @click="mode = 'login'; errorMessage = ''" 
            :class="['flex-1 py-2.5 text-xs font-bold uppercase tracking-wider rounded-xl transition-all cursor-pointer', mode === 'login' ? 'bg-white text-zinc-900 shadow-md' : 'text-zinc-300 hover:text-white']"
          >
            Iniciar Sesión
          </button>
          <button 
            @click="mode = 'register'; errorMessage = ''" 
            :class="['flex-1 py-2.5 text-xs font-bold uppercase tracking-wider rounded-xl transition-all cursor-pointer', mode === 'register' ? 'bg-white text-zinc-900 shadow-md' : 'text-zinc-300 hover:text-white']"
          >
            Crear Cuenta
          </button>
        </div>
      </div>
      
      <!-- LOGGED IN USER PROFILE VIEW -->
      <div v-if="storeApp.customer" class="p-8 space-y-6">
        <div class="p-6 bg-zinc-50 border border-zinc-200/80 rounded-2xl space-y-3">
          <div class="flex items-center justify-between">
            <h3 class="text-xl font-black text-zinc-900">{{ storeApp.customer.name }}</h3>
            <span class="bg-emerald-100 text-emerald-800 text-[10px] font-bold uppercase tracking-widest px-3 py-1 rounded-full">
              Cuenta Verificada
            </span>
          </div>
          <p class="text-sm text-zinc-600 flex items-center gap-2"><Mail class="w-4 h-4 text-zinc-400" /> {{ storeApp.customer.email }}</p>
          <p class="text-sm text-zinc-600 flex items-center gap-2"><Phone class="w-4 h-4 text-zinc-400" /> {{ storeApp.customer.phone || 'No registrado' }}</p>
          <p class="text-xs text-zinc-500 flex items-center gap-2"><FileText class="w-4 h-4 text-zinc-400" /> Documento: {{ storeApp.customer.docType }} - {{ storeApp.customer.docNumber }}</p>
        </div>

        <div class="space-y-4">
          <div class="flex items-center justify-between">
            <h4 class="text-lg font-bold text-zinc-900">Acciones de Cuenta</h4>
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <button 
              @click="router.push('/my-purchases')"
              class="p-5 border border-zinc-200 hover:border-zinc-900 rounded-2xl flex items-center gap-4 bg-white hover:bg-zinc-50 text-left transition-all cursor-pointer"
            >
              <div class="p-3 bg-zinc-100 rounded-xl text-zinc-800"><ShoppingBag class="w-6 h-6" /></div>
              <div>
                <p class="font-bold text-sm text-zinc-900">Mis Compras</p>
                <p class="text-xs text-zinc-500">Historial y seguimiento de pedidos</p>
              </div>
            </button>

            <button 
              @click="router.push('/')"
              class="p-5 border border-zinc-200 hover:border-zinc-900 rounded-2xl flex items-center gap-4 bg-white hover:bg-zinc-50 text-left transition-all cursor-pointer"
            >
              <div class="p-3 bg-zinc-100 rounded-xl text-zinc-800"><Store class="w-6 h-6" /></div>
              <div>
                <p class="font-bold text-sm text-zinc-900">Ir al Catálogo</p>
                <p class="text-xs text-zinc-500">Explorar productos y promociones</p>
              </div>
            </button>
          </div>
        </div>
      </div>

      <!-- NOT LOGGED IN FORMS -->
      <div v-else class="p-8 space-y-6">
        <!-- Error Alert -->
        <div v-if="errorMessage" class="p-4 bg-red-50 border border-red-200 text-red-700 text-xs font-semibold rounded-xl flex items-center gap-2">
          <AlertCircle class="w-4 h-4 text-red-600 shrink-0" />
          {{ errorMessage }}
        </div>

        <!-- 1. LOGIN FORM -->
        <form v-if="mode === 'login'" @submit.prevent="handleLogin" class="space-y-6">
          <div class="space-y-2">
            <label class="text-sm font-semibold text-zinc-700 block">Correo Electrónico</label>
            <div class="relative">
              <Mail class="absolute left-3 top-3 w-4 h-4 text-zinc-400" />
              <input 
                type="email" 
                v-model="loginEmail"
                required
                placeholder="juan@ejemplo.com"
                class="w-full pl-10 pr-3 h-11 rounded-xl border border-zinc-200 focus:outline-none focus:ring-1 focus:ring-zinc-900 text-sm"
              />
            </div>
          </div>

          <div class="space-y-2">
            <label class="text-sm font-semibold text-zinc-700 block">Contraseña</label>
            <div class="relative">
              <Lock class="absolute left-3 top-3 w-4 h-4 text-zinc-400" />
              <input 
                type="password" 
                v-model="loginPassword"
                required
                placeholder="••••••••"
                class="w-full pl-10 pr-3 h-11 rounded-xl border border-zinc-200 focus:outline-none focus:ring-1 focus:ring-zinc-900 text-sm"
              />
            </div>
          </div>

          <button 
            type="submit" 
            :disabled="isSubmitting"
            class="w-full h-12 text-sm font-bold uppercase tracking-wider bg-zinc-900 hover:bg-zinc-800 text-white rounded-xl shadow-md transition-all cursor-pointer flex items-center justify-center gap-2"
          >
            <Loader2 v-if="isSubmitting" class="w-4 h-4 animate-spin" />
            <span v-else>Iniciar Sesión</span>
          </button>
        </form>

        <!-- 2. REGISTER FORM -->
        <form v-else @submit.prevent="handleRegister" class="space-y-6">
          <div class="space-y-2">
            <label class="text-sm font-semibold text-zinc-700 block">Nombre Completo</label>
            <input 
              placeholder="Juan Pérez" 
              v-model="formData.name"
              required
              class="w-full h-10 px-3 rounded-lg border border-zinc-200 focus:outline-none focus:ring-1 focus:ring-zinc-900 text-sm"
            />
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div class="space-y-2">
              <label class="text-sm font-semibold text-zinc-700 block">Correo Electrónico</label>
              <div class="relative">
                <Mail class="absolute left-3 top-3 w-4 h-4 text-zinc-400" />
                <input 
                  type="email" 
                  class="w-full pl-10 pr-3 h-10 rounded-lg border border-zinc-200 focus:outline-none focus:ring-1 focus:ring-zinc-900 text-sm"
                  placeholder="juan@ejemplo.com" 
                  v-model="formData.email"
                  required
                />
              </div>
            </div>
            <div class="space-y-2">
              <label class="text-sm font-semibold text-zinc-700 block">Contraseña</label>
              <div class="relative">
                <Lock class="absolute left-3 top-3 w-4 h-4 text-zinc-400" />
                <input 
                  type="password"
                  class="w-full pl-10 pr-3 h-10 rounded-lg border border-zinc-200 focus:outline-none focus:ring-1 focus:ring-zinc-900 text-sm"
                  placeholder="••••••••" 
                  v-model="formData.password"
                  required
                />
              </div>
            </div>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div class="space-y-2">
              <label class="text-sm font-semibold text-zinc-700 block">Tipo de Doc.</label>
              <select 
                v-model="formData.docType" 
                class="w-full h-10 px-3 rounded-lg border border-zinc-200 focus:outline-none focus:ring-1 focus:ring-zinc-900 text-sm bg-white cursor-pointer"
              >
                <option value="CC">C.C.</option>
                <option value="CE">C.E.</option>
                <option value="NIT">NIT</option>
                <option value="PP">Pasaporte</option>
              </select>
            </div>
            <div class="sm:col-span-2 space-y-2">
              <label class="text-sm font-semibold text-zinc-700 block">N° Documento</label>
              <input 
                placeholder="1234567890" 
                v-model="formData.docNumber"
                required
                class="w-full h-10 px-3 rounded-lg border border-zinc-200 focus:outline-none focus:ring-1 focus:ring-zinc-900 text-sm"
              />
            </div>
          </div>

          <div class="space-y-2">
            <label class="text-sm font-semibold text-zinc-700 block">Teléfono</label>
            <div class="relative">
              <Phone class="absolute left-3 top-3 w-4 h-4 text-zinc-400" />
              <input 
                class="w-full pl-10 pr-3 h-10 rounded-lg border border-zinc-200 focus:outline-none focus:ring-1 focus:ring-zinc-900 text-sm"
                placeholder="300 123 4567" 
                v-model="formData.phone"
                required
              />
            </div>
          </div>

          <!-- Autorización Ley de Hábeas Data (Ley 1581 de 2012) -->
          <div class="p-4 bg-indigo-50/60 border border-indigo-100 rounded-xl space-y-2">
            <div class="flex items-start space-x-3">
              <input 
                type="checkbox"
                id="habeas-data-consent" 
                v-model="habeasDataAccepted"
                required
                class="w-4 h-4 mt-1 rounded text-zinc-900 focus:ring-zinc-900 cursor-pointer"
              />
              <label for="habeas-data-consent" class="text-xs text-zinc-700 leading-relaxed cursor-pointer">
                Autorizo de manera explícita el tratamiento de mis datos personales de acuerdo con la 
                <strong class="text-indigo-950 font-bold">Ley de Hábeas Data (Ley 1581 de 2012 de Colombia)</strong> y la política de privacidad de la plataforma C2M.
              </label>
            </div>
          </div>

          <button 
            type="submit" 
            :disabled="isSubmitting"
            class="w-full h-14 text-sm font-bold uppercase tracking-wider bg-zinc-900 hover:bg-zinc-800 text-white rounded-xl shadow-xl transition-all cursor-pointer flex items-center justify-center gap-2"
          >
            <Loader2 v-if="isSubmitting" class="w-4 h-4 animate-spin" />
            <span v-else>Crear Cuenta</span>
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { useStoreApp } from '@/stores/storeApp';
import { User, Mail, Phone, Lock, FileText, ShoppingBag, Store, LogOut, Loader2, AlertCircle } from 'lucide-vue-next';

const router = useRouter();
const storeApp = useStoreApp();

const mode = ref<'login' | 'register'>('login');
const isSubmitting = ref(false);
const errorMessage = ref('');

const loginEmail = ref('');
const loginPassword = ref('');

const habeasDataAccepted = ref(true);

const formData = ref({
  name: '',
  email: '',
  password: '',
  docType: 'CC',
  docNumber: '',
  phone: '',
  addresses: []
});

const handleLogin = async () => {
  isSubmitting.value = true;
  errorMessage.value = '';
  try {
    await storeApp.loginCustomer(loginEmail.value, loginPassword.value);
    router.push('/');
  } catch (err: any) {
    errorMessage.value = err.message || 'Error al iniciar sesión';
  } finally {
    isSubmitting.value = false;
  }
};

const handleRegister = async () => {
  isSubmitting.value = true;
  errorMessage.value = '';
  try {
    await storeApp.registerCustomer({
      name: formData.value.name,
      email: formData.value.email,
      password: formData.value.password,
      docType: formData.value.docType,
      docNumber: formData.value.docNumber,
      phone: formData.value.phone,
      habeasDataAccepted: habeasDataAccepted.value
    });
    router.push('/');
  } catch (err: any) {
    errorMessage.value = err.message || 'Error al registrar la cuenta';
  } finally {
    isSubmitting.value = false;
  }
};

const handleLogout = () => {
  storeApp.logoutCustomer();
  mode.value = 'login';
};
</script>
