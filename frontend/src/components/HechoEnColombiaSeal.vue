<template>
  <div :class="['relative inline-block select-none shrink-0', className]">
    <svg 
      viewBox="0 0 100 100" 
      class="w-full h-full drop-shadow-[0_3px_6px_rgba(0,0,0,0.12)] hover:scale-105 transition-transform duration-300"
      xmlns="http://www.w3.org/2000/svg"
    >
      <!-- Crisp solid white background circle for excellent contrast -->
      <circle cx="50" cy="50" r="46" fill="#ffffff" stroke="#e4e4e7" stroke-width="1" />

      <!-- Solid outside border like a official manufacturing seal -->
      <circle 
        cx="50" 
        cy="50" 
        r="41" 
        fill="none" 
        stroke="#18181b" 
        stroke-width="3.5" 
      />

      <!-- Dotted inner stamp border to give it an authentic textile tag/seal feel -->
      <circle 
        cx="50" 
        cy="50" 
        r="36" 
        fill="none" 
        stroke="#18181b" 
        stroke-width="1.5" 
        stroke-dasharray="3 3" 
      />

      <!-- Circular text path running around the inside upper border -->
      <path 
        id="seal-text-arc" 
        d="M 19 50 A 31 31 0 0 1 81 50" 
        fill="none" 
        stroke="transparent" 
      />

      <!-- Curved premium sub-text "CALIDAD GARANTIZADA" -->
      <text 
        fill="#71717a" 
        font-weight="800" 
        font-size="5.2" 
        letter-spacing="1.8"
        class="font-sans uppercase"
      >
        <textPath href="#seal-text-arc" startOffset="50%" text-anchor="middle">
          CALIDAD GARANTIZADA
        </textPath>
      </text>

      <!-- Central Bold Text Stack "HECHO EN COLOMBIA" featuring Flag Colors -->
      <g transform="translate(50, 48)">
        <!-- Top Word: "HECHO" in deep Colombian Yellow, bordered -->
        <text
          x="0"
          y="-10"
          text-anchor="middle"
          fill="#fcd116"
          stroke="#18181b"
          stroke-width="2.5"
          stroke-linejoin="round"
          paint-order="stroke"
          font-size="16.5"
          font-weight="900"
          letter-spacing="0.5"
          class="font-sans select-none tracking-tight font-black"
        >
          HECHO
        </text>

        <!-- Middle Word: "EN" in deep Colombian Blue, bordered -->
        <text
          x="0"
          y="5"
          text-anchor="middle"
          fill="#003893"
          stroke="#18181b"
          stroke-width="2.2"
          stroke-linejoin="round"
          paint-order="stroke"
          font-size="13"
          font-weight="900"
          letter-spacing="1.2"
          class="font-sans select-none tracking-widest font-black"
        >
          EN
        </text>

        <!-- Bottom Word: "COLOMBIA" in vibrant Colombian Red, bordered -->
        <text
          x="0"
          y="23"
          text-anchor="middle"
          fill="#ce1126"
          stroke="#18181b"
          stroke-width="2.5"
          stroke-linejoin="round"
          paint-order="stroke"
          font-size="16.5"
          font-weight="900"
          letter-spacing="0.2"
          class="font-sans select-none tracking-tight font-black"
        >
          COLOMBIA
        </text>
      </g>

      <!-- Small aesthetic star details on left/right sides -->
      <polygon points="19,50 20.5,48.5 22,50 20.5,51.5" fill="#18181b" />
      <polygon points="81,50 79.5,48.5 78,50 79.5,51.5" fill="#18181b" />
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
