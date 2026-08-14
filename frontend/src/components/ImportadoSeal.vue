<template>
  <div :class="['relative inline-block select-none shrink-0', className]">
    <svg 
      viewBox="0 0 100 100" 
      class="w-full h-full drop-shadow-[0_3px_6px_rgba(0,0,0,0.12)] hover:scale-105 transition-transform duration-300"
      xmlns="http://www.w3.org/2000/svg"
    >
      <!-- Crisp solid white background circle for excellent contrast -->
      <circle cx="50" cy="50" r="46" fill="#ffffff" stroke="#e4e4e7" stroke-width="1" />

      <!-- Outer navy border -->
      <circle 
        cx="50" 
        cy="50" 
        r="41" 
        fill="none" 
        stroke="#0f172a" 
        stroke-width="3.5" 
      />

      <!-- Dotted inner stamp border -->
      <circle 
        cx="50" 
        cy="50" 
        r="36" 
        fill="none" 
        stroke="#0f172a" 
        stroke-width="1.5" 
        stroke-dasharray="3 3" 
      />

      <!-- Circular text path running around the inside upper border -->
      <path 
        id="import-text-arc" 
        d="M 19 50 A 31 31 0 0 1 81 50" 
        fill="none" 
        stroke="transparent" 
      />

      <!-- Curved premium sub-text "CALIDAD PREMIUM" -->
      <text 
        fill="#d97706" 
        font-weight="900" 
        font-size="5" 
        letter-spacing="1.8"
        class="font-sans uppercase"
      >
        <textPath href="#import-text-arc" startOffset="50%" text-anchor="middle">
          CALIDAD PREMIUM ★
        </textPath>
      </text>

      <!-- Central Bold Text Stack -->
      <g transform="translate(50, 48)">
        <!-- Top Word: "PRODUCTO" -->
        <text
          x="0"
          y="-10"
          text-anchor="middle"
          fill="#d97706"
          stroke="#0f172a"
          stroke-width="2.5"
          stroke-linejoin="round"
          paint-order="stroke"
          font-size="15"
          font-weight="900"
          letter-spacing="0.3"
          class="font-sans select-none tracking-tight font-black"
        >
          PRODUCTO
        </text>

        <!-- Middle Graphic: Minimalist Globe -->
        <g transform="scale(0.85) translate(-11, 2)">
          <circle cx="13" cy="3" r="8" fill="none" stroke="#0f172a" stroke-width="1.2" opacity="0.4" />
          <path d="M 5 3 L 21 3" stroke="#0f172a" stroke-width="1" opacity="0.4" />
          <path d="M 13 -5 L 13 11" stroke="#0f172a" stroke-width="1" opacity="0.4" />
          <path 
            d="M 5 8 Q 13 0 21 -2 Q 13 2 5 8 Z" 
            fill="#0f172a" 
          />
        </g>

        <!-- Bottom Word: "IMPORTADO" -->
        <text
          x="0"
          y="23"
          text-anchor="middle"
          fill="#0f172a"
          stroke="#0f172a"
          stroke-width="0.5"
          font-size="14.5"
          font-weight="900"
          letter-spacing="0.2"
          class="font-sans select-none tracking-tight font-black"
        >
          IMPORTADO
        </text>
      </g>

      <!-- Small aesthetic star details on left/right sides -->
      <polygon points="19,50 20.5,48.5 22,50 20.5,51.5" fill="#0f172a" />
      <polygon points="81,50 79.5,48.5 78,50 79.5,51.5" fill="#0f172a" />
    </svg>
  </div>
</template>

<script setup lang="ts">
withDefaults(defineProps<{
  className?: string;
}>(), {
  className: 'w-14 h-14'
});
</script>
