<template>
  <div v-if="isReviewed" class="p-4 bg-emerald-50 rounded-2xl border border-emerald-100 flex items-center gap-3 text-emerald-800">
    <CheckCircle class="w-5 h-5 text-emerald-500 shrink-0" />
    <div class="text-xs">
      <p class="font-extrabold pb-0.5">¡Valoración guardada!</p>
      <p class="text-zinc-500 font-medium leading-relaxed">Puedes ver tu opinión y promedio actualizado en los detalles de este producto.</p>
    </div>
  </div>

  <form v-else @submit.prevent="handleSubmit" class="space-y-4">
    <div class="space-y-1">
      <p class="text-[10px] font-black text-zinc-500 uppercase tracking-widest">¿Qué calificación le das?</p>
      <div class="flex items-center gap-1.5 h-8">
        <button
          v-for="star in [1, 2, 3, 4, 5]"
          :key="star"
          type="button"
          @mouseenter="hoverRating = star"
          @mouseleave="hoverRating = null"
          @click="rating = star"
          class="text-zinc-200 transition-all hover:scale-110 cursor-pointer"
        >
          <Star
            :class="[
              'w-5 h-5',
              star <= (hoverRating ?? rating)
                ? 'text-yellow-500 fill-yellow-500'
                : 'text-zinc-300'
            ]"
          />
        </button>
      </div>
    </div>

    <div class="space-y-1.5">
      <textarea
        required
        placeholder="Escribe brevemente tu opinión sobre el artículo..."
        v-model="comment"
        class="w-full text-xs p-3 bg-white border border-zinc-200 rounded-xl focus:border-zinc-950 focus:ring-1 focus:ring-zinc-950 resize-none h-16 text-zinc-800"
      />
    </div>

    <button type="submit" class="w-full rounded-xl bg-zinc-900 text-white hover:bg-zinc-800 font-black uppercase text-[10px] tracking-widest h-9 cursor-pointer transition-colors">
      Subir Reseña
    </button>
  </form>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import { CheckCircle, Star } from 'lucide-vue-next';

const props = defineProps<{
  item: { productId: string; description: string; quantity: number; price: number };
  isReviewed: boolean;
}>();

const emit = defineEmits<{
  (e: 'add-review', rating: number, comment: string): void;
}>();

const rating = ref(5);
const comment = ref('');
const hoverRating = ref<number | null>(null);

const handleSubmit = () => {
  if (comment.value.trim()) {
    emit('add-review', rating.value, comment.value);
    comment.value = '';
  }
};
</script>
