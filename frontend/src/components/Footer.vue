<template>
  <footer class="bg-zinc-50 border-t border-zinc-100 py-20 px-6">
    <div class="max-w-7xl mx-auto grid grid-cols-1 md:grid-cols-4 gap-12">
      <div class="space-y-6">
        <div class="flex items-center gap-2">
          <div class="w-8 h-8 bg-zinc-900 rounded-lg flex items-center justify-center text-white">
            <ShoppingBag class="w-5 h-5" />
          </div>
          <span class="text-xl font-black tracking-tighter uppercase">{{ storeApp.siteConfig.appName }}</span>
        </div>
        <p class="text-zinc-500 text-sm leading-relaxed">
          La plataforma líder para gestionar tus tiendas y encontrar los mejores productos de moda, hogar y cuidado personal.
        </p>
      </div>

      <div>
        <h4 class="font-bold uppercase tracking-widest text-xs mb-6 text-zinc-400">Categorías</h4>
        <ul class="space-y-4 text-sm font-medium">
          <li v-for="cat in availableCategories" :key="cat">
            <button @click="selectCategory(cat)" class="hover:text-zinc-500 transition-colors cursor-pointer">
              {{ cat }}
            </button>
          </li>
        </ul>
      </div>

      <div>
        <h4 class="font-bold uppercase tracking-widest text-xs mb-6 text-zinc-400">Empresa</h4>
        <ul class="space-y-4 text-sm font-medium">
          <li>
            <router-link to="/store-registration" class="hover:text-zinc-500 transition-colors">
              Vende con nosotros (Registro)
            </router-link>
          </li>
          <li>
            <router-link to="/store-login" class="hover:text-zinc-500 transition-colors font-semibold text-zinc-800">
              Acceso a Tiendas (Login)
            </router-link>
          </li>
          <li>
            <button class="hover:text-zinc-500 transition-colors cursor-pointer">
              Términos y Condiciones
            </button>
          </li>
          <li>
            <button class="hover:text-zinc-500 transition-colors cursor-pointer">
              Privacidad
            </button>
          </li>
        </ul>
      </div>

      <div>
        <h4 class="font-bold uppercase tracking-widest text-xs mb-6 text-zinc-400">Contacto</h4>
        <ul class="space-y-4 text-sm font-medium">
          <li class="text-zinc-500">{{ storeApp.siteConfig.supportEmail }}</li>
          <li class="text-zinc-500">{{ storeApp.siteConfig.supportPhone }}</li>
          <li class="text-zinc-500">{{ storeApp.siteConfig.location }}</li>
        </ul>
      </div>
    </div>

    <div class="max-w-7xl mx-auto mt-20 pt-8 border-t border-zinc-200 flex flex-col md:flex-row justify-between items-center gap-4">
      <p class="text-xs text-zinc-400 font-medium">{{ storeApp.siteConfig.copyright }}</p>
      <div class="flex gap-6">
        <Facebook class="w-4 h-4 text-zinc-400 cursor-pointer hover:text-zinc-900 transition-colors" />
        <MessageCircle class="w-4 h-4 text-zinc-400 cursor-pointer hover:text-zinc-900 transition-colors" />
      </div>
    </div>
  </footer>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { useStoreApp } from '@/stores/storeApp';
import { ShoppingBag, Facebook, MessageCircle } from 'lucide-vue-next';
import type { Category } from '@/types';

const router = useRouter();
const storeApp = useStoreApp();

onMounted(() => {
  storeApp.fetchSiteConfigAndOptions();
});

const availableCategories = computed<Category[]>(() => {
  const set = new Set(storeApp.products.map(p => p.category));
  return Array.from(set).length > 0 
    ? Array.from(set) as Category[] 
    : ['Ropa', 'Hogar', 'Cuidado Personal', 'Deportes', 'Tecnología'];
});

const selectCategory = (category: Category) => {
  storeApp.selectedCategory = category;
  router.push({ name: 'category', params: { category } });
};
</script>
