<template>
  <div class="max-w-4xl mx-auto p-6 space-y-8">
    <div class="flex items-center justify-between">
      <h1 class="text-4xl font-black tracking-tighter">TU CARRITO</h1>
      <span class="bg-zinc-100 text-zinc-900 font-bold px-4 py-1 rounded-full text-xs">
        {{ storeApp.cartCount }} ITEMS
      </span>
    </div>

    <div v-if="storeApp.cart.length === 0" class="py-20 text-center space-y-6">
      <div class="w-24 h-24 bg-zinc-100 rounded-full flex items-center justify-center mx-auto">
        <ShoppingBag class="w-10 h-10 text-zinc-300" />
      </div>
      <p class="text-zinc-500 font-medium">Tu carrito está vacío</p>
      <button 
        @click="router.push('/')" 
        class="rounded-full bg-zinc-900 text-white px-8 py-3 font-bold text-xs uppercase tracking-widest hover:bg-zinc-800 cursor-pointer"
      >
        Ir a comprar
      </button>
    </div>

    <div v-else class="grid grid-cols-1 lg:grid-cols-3 gap-12">
      <div class="lg:col-span-2 space-y-4">
        <div 
          v-for="(item, idx) in storeApp.cart" 
          :key="idx" 
          class="flex gap-6 p-4 bg-white border border-zinc-100 rounded-3xl shadow-sm group"
        >
          <div class="w-24 h-32 bg-zinc-100 rounded-2xl overflow-hidden flex-shrink-0">
            <img 
              :src="item.product.images?.[0] || `https://picsum.photos/seed/${item.product.id}/200/300`" 
              alt="" 
              class="w-full h-full object-cover"
            />
          </div>
          <div class="flex-1 space-y-1">
            <div class="flex justify-between">
              <h3 class="font-bold text-lg text-zinc-900">{{ item.product.description }}</h3>
              <button 
                @click="storeApp.removeFromCart(idx)" 
                class="text-zinc-400 hover:text-red-500 cursor-pointer transition-colors p-1"
              >
                <Trash2 class="w-4 h-4" />
              </button>
            </div>
            <p class="text-sm text-zinc-400 font-medium uppercase tracking-widest">
              {{ item.product.type }} • Talla: {{ item.size }}
            </p>
            <div class="flex justify-between items-end pt-4">
              <p class="font-bold text-zinc-900">Cant: {{ item.quantity }}</p>
              <p class="font-black text-xl text-zinc-900">
                ${{ (item.product.discountedPrice * item.quantity).toLocaleString() }}
              </p>
            </div>
          </div>
        </div>
      </div>

      <div class="space-y-6">
        <div class="bg-zinc-900 text-white p-8 rounded-[2.5rem] shadow-2xl space-y-6">
          <h3 class="text-xl font-bold uppercase tracking-widest">Resumen</h3>
          
          <!-- Cliente Autenticado o Banner de Autenticación -->
          <div class="p-4 bg-white/10 rounded-2xl border border-white/10 space-y-1">
            <p class="text-[10px] font-black uppercase text-zinc-400 tracking-widest">Cliente Asignado</p>
            <div v-if="storeApp.customer" class="flex items-center justify-between">
              <div>
                <p class="text-xs font-extrabold text-white">{{ storeApp.customer.name }}</p>
                <p class="text-[11px] text-zinc-400">{{ storeApp.customer.email }}</p>
              </div>
              <UserCheck class="w-4 h-4 text-emerald-400" />
            </div>
            <div v-else class="flex items-center justify-between">
              <span class="text-xs text-amber-300 font-bold">Requiere iniciar sesión</span>
              <button 
                @click="showAuthModal = true"
                class="text-[10px] font-bold uppercase bg-white text-zinc-900 px-3 py-1 rounded-full cursor-pointer hover:bg-zinc-100"
              >
                Ingresar
              </button>
            </div>
          </div>

          <div class="space-y-3">
            <label class="text-xs font-bold text-zinc-400 uppercase tracking-wider block">Método de Pago (Wompi Colombia)</label>
            <select v-model="selectedPaymentMethod" class="w-full bg-zinc-800 border border-zinc-700 rounded-xl px-3 py-2 text-xs font-bold text-white cursor-pointer focus:outline-none">
              <option value="NEQUI">Nequi</option>
              <option value="PSE">PSE (Débito Bancario)</option>
              <option value="DAVIPLATA">Daviplata</option>
              <option value="CARD">Tarjeta Crédito / Débito</option>
              <option value="BANCOLOMBIA">Bancolombia Botón</option>
            </select>
          </div>

          <div class="space-y-4 border-b border-white/10 pb-6">
            <div class="flex justify-between text-zinc-400 text-sm font-medium">
              <span>Subtotal</span>
              <span>${{ storeApp.cartTotal.toLocaleString() }}</span>
            </div>
            <div class="flex justify-between text-zinc-400 text-sm font-medium">
              <span>Envío Nacional</span>
              <span class="text-emerald-400 font-bold uppercase tracking-widest text-xs">Gratis</span>
            </div>
          </div>
          <div class="flex justify-between items-baseline">
            <span class="text-lg font-bold">Total</span>
            <span class="text-3xl font-black tracking-tighter">${{ storeApp.cartTotal.toLocaleString() }}</span>
          </div>
          <button 
            @click="handleCheckout"
            :disabled="isProcessing" 
            class="w-full h-14 rounded-2xl bg-white text-zinc-900 font-black uppercase tracking-widest hover:bg-zinc-100 cursor-pointer transition-colors flex items-center justify-center gap-2 disabled:opacity-50"
          >
            <span v-if="!isProcessing">PAGAR CON WOMPI</span>
            <span v-else class="animate-pulse">PROCESANDO PEDIDO...</span>
          </button>
        </div>
      </div>
    </div>

    <!-- MODAL DE AUTENTICACIÓN REQUERIDA -->
    <div v-if="showAuthModal" class="fixed inset-0 z-50 bg-black/60 backdrop-blur-xs flex items-center justify-center p-4">
      <div class="bg-white max-w-md w-full rounded-3xl p-8 shadow-2xl space-y-6 border border-zinc-200">
        <div class="w-16 h-16 bg-zinc-100 rounded-full flex items-center justify-center mx-auto text-zinc-900">
          <User class="w-8 h-8" />
        </div>
        <div class="text-center space-y-2">
          <h3 class="text-2xl font-black uppercase text-zinc-900 tracking-tight">Iniciar Sesión Requerido</h3>
          <p class="text-xs text-zinc-500 font-medium leading-relaxed">
            Para garantizar la seguridad y el rastreo exclusivo de tu compra, debes iniciar sesión o registrarte con tu usuario antes de pagar.
          </p>
        </div>
        <div class="space-y-3 pt-2">
          <button 
            @click="router.push('/customer-registration')" 
            class="w-full h-12 bg-zinc-900 hover:bg-zinc-800 text-white font-bold text-xs uppercase tracking-wider rounded-xl cursor-pointer transition-all flex items-center justify-center gap-2"
          >
            <LogIn class="w-4 h-4" /> Iniciar Sesión / Registrarse
          </button>
          <button 
            @click="showAuthModal = false" 
            class="w-full h-10 bg-transparent text-zinc-500 hover:text-zinc-900 font-bold text-xs uppercase tracking-wider rounded-xl cursor-pointer transition-all"
          >
            Cancelar
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { useStoreApp } from '@/stores/storeApp';
import { ShoppingBag, Trash2, UserCheck, User, LogIn } from 'lucide-vue-next';

const router = useRouter();
const storeApp = useStoreApp();
const selectedPaymentMethod = ref('NEQUI');
const isProcessing = ref(false);
const showAuthModal = ref(false);

const handleCheckout = async () => {
  if (!storeApp.customer) {
    showAuthModal.value = true;
    return;
  }

  isProcessing.value = true;
  try {
    const orderRes = await storeApp.checkout(selectedPaymentMethod.value);
    
    // Si el widget Wompi está disponible en el entorno global, abrir pasarela modal nativa Wompi
    if (typeof (window as any).WidgetCheckout !== 'undefined' && orderRes?.order?.id) {
      try {
        const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api/v1';
        const payInit = await fetch(`${API_BASE}/payments/init`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            orderId: orderRes.order.id,
            amountInCents: Math.round(storeApp.cartTotal * 100),
            currency: 'COP',
            paymentMethod: selectedPaymentMethod.value
          })
        }).then(r => r.json());

        if (payInit.success) {
          const checkout = new (window as any).WidgetCheckout({
            currency: 'COP',
            amountInCents: payInit.amountInCents,
            reference: payInit.reference,
            publicKey: payInit.publicKey,
            signature: { integrity: payInit.signature }
          });
          checkout.open((result: any) => {
            console.log('Resultado checkout Wompi:', result);
            router.push('/checkout-success');
          });
          return;
        }
      } catch (e) {
        console.warn('Wompi Widget initialization fallback:', e);
      }
    }

    router.push('/checkout-success');
  } catch (err) {
    console.error('Checkout error:', err);
  } finally {
    isProcessing.value = false;
  }
};
</script>
