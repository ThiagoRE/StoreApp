<template>
  <div class="max-w-xl mx-auto p-6 my-8">
    <div class="bg-white border-2 border-zinc-200 shadow-xl rounded-3xl overflow-hidden">
      <!-- Header -->
      <div class="bg-zinc-900 text-white p-6 sm:p-8">
        <div class="flex items-center justify-between">
          <div class="flex items-center gap-3">
            <div class="p-2.5 bg-white/10 rounded-xl backdrop-blur-md">
              <Building2 class="w-6 h-6 text-white" />
            </div>
            <div>
              <h2 class="text-2xl font-black tracking-tight">Acceso a Tiendas</h2>
              <p class="text-zinc-400 text-xs mt-0.5">Ingresa al portal de administración para comercios y talleres</p>
            </div>
          </div>
          <Lock class="w-5 h-5 text-zinc-500 hidden sm:block" />
        </div>
      </div>

      <!-- Active Session Notice -->
      <div v-if="storeApp.store" class="p-6 bg-emerald-50 border-b border-emerald-100 flex flex-col sm:flex-row items-center justify-between gap-4">
        <div class="flex items-center gap-3">
          <div class="w-10 h-10 rounded-full bg-emerald-600 text-white flex items-center justify-center font-bold">
            <StoreIcon class="w-5 h-5" />
          </div>
          <div>
            <p class="text-xs font-semibold text-emerald-800 uppercase tracking-wider">Sesión Activa de Tienda</p>
            <p class="text-sm font-bold text-emerald-950">{{ storeApp.store.brandName }} (NIT: {{ storeApp.store.nit }})</p>
          </div>
        </div>
        <div class="flex items-center gap-2 w-full sm:w-auto flex-wrap">
          <button 
            @click="router.push('/store-profile')" 
            class="flex-1 sm:flex-none px-4 h-9 bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-bold rounded-xl transition-all cursor-pointer shadow-xs flex items-center gap-1.5 justify-center"
          >
            <Settings class="w-3.5 h-3.5 text-indigo-200" />
            Editar Perfil
          </button>
          <button 
            @click="router.push('/inventory')" 
            class="flex-1 sm:flex-none px-4 h-9 bg-emerald-700 hover:bg-emerald-800 text-white text-xs font-bold rounded-xl transition-all cursor-pointer shadow-xs"
          >
            Ir al Panel
          </button>
          <button 
            @click="handleLogout" 
            class="flex-1 sm:flex-none px-4 h-9 border border-emerald-300 text-emerald-800 hover:bg-emerald-100 text-xs font-bold rounded-xl transition-all cursor-pointer"
          >
            Cerrar Sesión
          </button>
        </div>
      </div>

      <!-- Login Form -->
      <div v-else class="p-6 sm:p-8">
        <form @submit.prevent="handleLogin" class="space-y-6">
          <div v-if="errorMessage" class="p-4 bg-rose-50 border border-rose-200 rounded-xl text-rose-700 text-xs font-semibold flex items-center gap-2">
            <AlertCircle class="w-4 h-4 shrink-0" />
            <span>{{ errorMessage }}</span>
          </div>

          <div class="space-y-2">
            <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block">NIT o Email Corporativo</label>
            <div class="relative">
              <Mail class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3" />
              <input 
                placeholder="Ej: 900.123.456-7 o contacto@empresa.com" 
                v-model="identifier"
                required
                class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-zinc-900 text-sm font-medium transition-all"
              />
            </div>
          </div>

          <div class="space-y-2">
            <div class="flex justify-between items-center">
              <label class="text-xs font-bold uppercase tracking-wider text-zinc-700 block">Contraseña de Tienda</label>
              <a href="#" @click.prevent="showForgotNotice" class="text-xs font-semibold text-zinc-500 hover:text-zinc-900">¿Olvidaste tu contraseña?</a>
            </div>
            <div class="relative">
              <KeyRound class="w-4 h-4 text-zinc-400 absolute left-3.5 top-3" />
              <input 
                type="password"
                placeholder="••••••••••••" 
                v-model="password"
                required
                class="w-full h-11 pl-10 pr-3 rounded-xl border border-zinc-200 focus:outline-none focus:ring-2 focus:ring-zinc-900 text-sm font-medium transition-all"
              />
            </div>
          </div>

          <button 
            type="submit" 
            :disabled="isLoading"
            class="w-full h-12 text-sm font-black uppercase tracking-wider bg-zinc-900 hover:bg-zinc-800 text-white rounded-xl transition-all shadow-lg flex items-center justify-center gap-2 cursor-pointer"
          >
            <Loader2 v-if="isLoading" class="w-4 h-4 animate-spin" />
            <span v-else>Iniciar Sesión de Tienda</span>
          </button>
        </form>

        <!-- Divider -->
        <div class="my-6 flex items-center gap-4">
          <div class="h-px bg-zinc-200 flex-1"></div>
          <span class="text-xs font-bold uppercase tracking-widest text-zinc-400">O Autentícate Con</span>
          <div class="h-px bg-zinc-200 flex-1"></div>
        </div>

        <!-- OAuth 2.0 / Enterprise SSO Button -->
        <button 
          type="button" 
          @click="handleOAuthLogin"
          class="w-full h-11 border-2 border-zinc-200 hover:border-zinc-400 bg-white text-zinc-800 text-xs font-bold rounded-xl transition-all flex items-center justify-center gap-3 cursor-pointer shadow-2xs"
        >
          <svg class="w-4 h-4" viewBox="0 0 24 24">
            <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
            <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
            <path fill="#FBBC05" d="M5.84 14.1c-.22-.66-.35-1.36-.35-2.1s.13-1.44.35-2.1V7.06H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.94l2.85-2.22.81-.62z"/>
            <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.06l3.66 2.84c.87-2.6 3.3-4.52 6.16-4.52z"/>
          </svg>
          Continuar con Google / SSO Empresarial (OAuth 2.0)
        </button>

        <!-- Link to Store Registration -->
        <div class="mt-8 text-center pt-6 border-t border-zinc-100">
          <p class="text-xs text-zinc-500">
            ¿Aún no has registrado tu establecimiento?
            <router-link to="/store-registration" class="font-bold text-zinc-900 underline hover:text-indigo-600 ml-1">
              Regístrate como Tienda
            </router-link>
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { useStoreApp } from '@/stores/storeApp';
import { Building2, Lock, Store as StoreIcon, Mail, KeyRound, AlertCircle, Loader2, Settings } from 'lucide-vue-next';

const router = useRouter();
const storeApp = useStoreApp();

const identifier = ref('');
const password = ref('');
const errorMessage = ref('');
const isLoading = ref(false);

const handleLogin = async () => {
  if (!identifier.value) {
    errorMessage.value = 'Por favor ingresa el NIT o Email corporativo de la tienda';
    return;
  }

  isLoading.value = true;
  errorMessage.value = '';

  try {
    const storeData = await storeApp.loginStore(identifier.value, password.value);
    if (storeData) {
      router.push('/inventory');
    }
  } catch (err: any) {
    errorMessage.value = err.message || 'Error de credenciales de la tienda.';
  } finally {
    isLoading.value = false;
  }
};

const handleOAuthLogin = async () => {
  isLoading.value = true;
  // Simulación OAuth 2.0 SSO empresarial
  setTimeout(async () => {
    await storeApp.loginStore('contacto@mitienda-sso.com', 'oauth-sso-token');
    isLoading.value = false;
    router.push('/analytics');
  }, 1000);
};

const handleLogout = () => {
  storeApp.logoutStore();
};

const showForgotNotice = () => {
  alert('Para restablecer la clave de su NIT o correo corporativo, contacte al soporte legal de la plataforma.');
};
</script>
