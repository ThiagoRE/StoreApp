<template>
  <div class="min-h-screen bg-white font-sans text-zinc-900 selection:bg-zinc-900 selection:text-white flex flex-col justify-between">
    <div>
      <Navbar />
      <main class="pb-20 md:pb-8 pt-2 md:pt-4">
        <router-view v-slot="{ Component }">
          <transition name="fade-slide" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>

    <CompareBar />
    <Footer class="pb-16 md:pb-0" />
    <BottomNavigation />
  </div>
</template>

<script setup lang="ts">
import Navbar from '@/components/Navbar.vue';
import Footer from '@/components/Footer.vue';
import CompareBar from '@/components/CompareBar.vue';
import BottomNavigation from '@/components/BottomNavigation.vue';
</script>

<style>
.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: opacity 0.3s ease, transform 0.3s ease;
}

.fade-slide-enter-from {
  opacity: 0;
  transform: translateY(10px);
}

.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}
</style>
