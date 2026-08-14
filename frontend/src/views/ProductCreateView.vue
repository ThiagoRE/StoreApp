<template>
  <div class="max-w-4xl mx-auto p-6">
    <div class="bg-white border-2 border-zinc-200 shadow-2xl rounded-3xl overflow-hidden">
      <div class="bg-zinc-50 border-b border-zinc-100 p-8">
        <div class="flex items-center gap-4">
          <div class="p-3 bg-zinc-900 rounded-2xl shadow-lg text-white">
            <Plus class="w-8 h-8" />
          </div>
          <div>
            <h2 class="text-3xl font-bold tracking-tight text-zinc-900">Crear Nuevo Producto</h2>
            <p class="text-zinc-500 text-sm">Defina las características, precios e inventario de su artículo</p>
          </div>
        </div>
      </div>

      <div class="p-8">
        <form @submit.prevent="handleSubmit" class="space-y-10">
          <div class="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div class="space-y-6">
              <div class="space-y-2">
                <label class="text-sm font-bold uppercase tracking-wider text-zinc-500 block">Categoría</label>
                <div class="flex flex-wrap gap-2">
                  <button
                    v-for="cat in storeCategories"
                    :key="cat"
                    type="button"
                    @click="formData.category = cat"
                    :class="[
                      'h-12 px-6 rounded-xl font-bold transition-all cursor-pointer border',
                      formData.category === cat ? 'bg-zinc-900 text-white border-zinc-900 shadow-md' : 'border-zinc-200 text-zinc-700 bg-white hover:bg-zinc-50'
                    ]"
                  >
                    {{ cat }}
                  </button>
                </div>
              </div>

              <div class="space-y-4">
                <label class="text-sm font-bold uppercase tracking-wider text-zinc-500 flex items-center gap-2">
                  <Palette class="w-4 h-4" /> Gama de Colores (Selecciona uno o más)
                </label>
                <div class="flex flex-wrap gap-3 p-4 bg-white border border-zinc-200 rounded-2xl">
                  <button
                    v-for="color in COLOR_PALETTE"
                    :key="color.name"
                    type="button"
                    @click="toggleColor(color.name)"
                    :class="[
                      'w-8 h-8 rounded-full border-2 transition-all hover:scale-110 shadow-sm relative cursor-pointer',
                      formData.colors?.includes(color.name) ? 'border-zinc-900 scale-110 ring-2 ring-zinc-100' : 'border-zinc-100'
                    ]"
                    :style="{ backgroundColor: color.hex }"
                    :title="color.name"
                  >
                    <span v-if="formData.colors?.includes(color.name)" class="absolute -bottom-6 left-1/2 -translate-x-1/2 text-[10px] font-bold uppercase text-zinc-900 whitespace-nowrap">
                      {{ color.name }}
                    </span>
                  </button>
                </div>
              </div>

              <div class="space-y-2">
                <label class="text-sm font-semibold text-zinc-700 block">Tipo de Producto</label>
                <input 
                  placeholder="Ej: Camiseta, Sofá, Crema" 
                  v-model="formData.type"
                  required
                  class="w-full h-10 px-3 rounded-lg border border-zinc-200 focus:outline-none focus:ring-1 focus:ring-zinc-900 text-sm"
                />
              </div>

              <div class="space-y-2">
                <label class="text-sm font-semibold text-zinc-700 block">Descripción</label>
                <input 
                  placeholder="Detalles del producto..." 
                  v-model="formData.description"
                  required
                  class="w-full h-10 px-3 rounded-lg border border-zinc-200 focus:outline-none focus:ring-1 focus:ring-zinc-900 text-sm"
                />
              </div>

              <div class="grid grid-cols-2 gap-4">
                <div class="space-y-2">
                  <label class="text-sm font-semibold text-zinc-700 block">Bodega Destino</label>
                  <select 
                    v-model="formData.warehouse"
                    class="w-full h-10 px-3 rounded-lg border border-zinc-200 focus:outline-none focus:ring-1 focus:ring-zinc-900 text-sm bg-white cursor-pointer"
                  >
                    <option value="Bodega Venta">Venta</option>
                    <option value="Bodega Preventa">Preventa</option>
                    <option value="Bodega Outlet">Outlet</option>
                  </select>
                </div>
              </div>

              <div class="pt-4 border-t border-zinc-100 space-y-4">
                <label class="text-sm font-bold uppercase tracking-wider text-zinc-500 flex items-center gap-2">
                  <FileText class="w-4 h-4" /> Información Detallada
                </label>
                
                <button
                  type="button"
                  @click="isSpecsModalOpen = true"
                  class="w-full h-12 rounded-xl border border-zinc-200 gap-2 font-bold text-zinc-600 hover:text-zinc-900 bg-white flex items-center justify-center cursor-pointer transition-colors"
                >
                  <Ruler class="w-4 h-4" /> Especificaciones y Medidas
                </button>
              </div>
            </div>

            <div class="space-y-6 bg-zinc-50 p-6 rounded-2xl border border-zinc-100">
              <div class="flex items-center gap-2 mb-2">
                <Tag class="w-5 h-5 text-zinc-400" />
                <label class="text-lg font-bold text-zinc-900">Precios y Ofertas</label>
              </div>

              <div class="space-y-4">
                <div class="space-y-2">
                  <label class="text-sm font-semibold text-zinc-700 block">Precio de Venta</label>
                  <div class="relative">
                    <span class="absolute left-3 top-2.5 text-zinc-400 font-bold">$</span>
                    <input 
                      type="number" 
                      v-model.number="formData.price"
                      required
                      class="w-full pl-8 pr-3 h-11 text-lg font-bold rounded-lg border border-zinc-200 bg-white focus:outline-none focus:ring-1 focus:ring-zinc-900"
                    />
                  </div>
                </div>

                <div class="space-y-2">
                  <label class="text-sm font-semibold text-zinc-700 block">Costo del Producto</label>
                  <div class="relative">
                    <span class="absolute left-3 top-2.5 text-zinc-400 font-bold">$</span>
                    <input 
                      type="number" 
                      placeholder="0"
                      v-model.number="formData.cost"
                      class="w-full pl-8 pr-3 h-11 text-lg font-bold rounded-lg border border-zinc-200 bg-white focus:outline-none focus:ring-1 focus:ring-zinc-900"
                    />
                  </div>
                </div>

                <div class="space-y-2">
                  <div class="flex justify-between items-center">
                    <label class="text-sm font-semibold text-zinc-700 flex items-center gap-2">
                      <Percent class="w-4 h-4" /> Descuento
                    </label>
                    <span class="bg-zinc-200 text-zinc-700 px-2 py-0.5 rounded text-xs font-bold">
                      {{ formData.discount }}% OFF
                    </span>
                  </div>
                  <input 
                    type="range" 
                    min="0" 
                    max="90" 
                    step="5"
                    v-model.number="formData.discount"
                    class="w-full h-2 bg-zinc-200 rounded-lg appearance-none cursor-pointer accent-zinc-900"
                  />
                </div>

                <div class="pt-4 border-t border-zinc-200 space-y-4">
                  <div>
                    <label class="text-xs font-bold uppercase text-zinc-400 block">Precio Final con Descuento</label>
                    <p class="text-4xl font-black text-zinc-900 tracking-tighter">
                      ${{ discountedPrice.toLocaleString() }}
                    </p>
                  </div>

                  <div class="space-y-4 pt-4 border-t border-zinc-200">
                    <div class="flex items-center gap-2 mb-2">
                      <Calculator class="w-4 h-4 text-zinc-400" />
                      <label class="text-xs font-black uppercase tracking-widest text-zinc-500">Análisis de Rentabilidad</label>
                    </div>
                    
                    <div class="space-y-2">
                      <div class="flex justify-between items-center text-[11px] px-2">
                        <div class="flex items-center gap-2 text-zinc-500 font-bold uppercase tracking-tighter">
                          <Info class="w-3 h-3" /> Operación (15%)
                        </div>
                        <span class="font-bold text-rose-600">-${ profitability.operation.toLocaleString() }</span>
                      </div>
                      <div class="flex justify-between items-center text-[11px] px-2">
                        <div class="flex items-center gap-2 text-zinc-500 font-bold uppercase tracking-tighter">
                          <Info class="w-3 h-3" /> Administración (12%)
                        </div>
                        <span class="font-bold text-rose-600">-${ profitability.administration.toLocaleString() }</span>
                      </div>
                    </div>

                    <div class="p-4 bg-emerald-50 border border-emerald-100 rounded-2xl text-center">
                      <p class="text-[10px] font-black text-emerald-600 uppercase tracking-widest mb-1">Total Venta Neta</p>
                      <p class="text-3xl font-black text-emerald-700 tracking-tighter">
                        ${{ profitability.netTotal.toLocaleString() }}
                      </p>
                    </div>

                    <div class="grid grid-cols-2 gap-3">
                      <div class="p-3 bg-zinc-100 border border-zinc-200/60 rounded-2xl text-center">
                        <p class="text-[9px] font-black text-zinc-500 uppercase tracking-widest mb-1">Venta Neta (Sin IVA)</p>
                        <p class="text-base font-black text-zinc-800 tracking-tight">
                          ${{ Math.round(profitability.ventaNetaIvaExcluido).toLocaleString() }}
                        </p>
                      </div>
                      
                      <div :class="[
                        'p-3 border rounded-2xl text-center',
                        profitability.marginPercent >= 30 
                          ? 'bg-emerald-50 border-emerald-150 text-emerald-700' 
                          : profitability.marginPercent > 0 
                          ? 'bg-amber-50 border-amber-150 text-amber-700' 
                          : 'bg-rose-50 border-rose-150 text-rose-700'
                      ]">
                        <p class="text-[9px] font-black uppercase tracking-widest mb-1">Margen de Utilidad</p>
                        <p class="text-base font-black tracking-tight">
                          {{ profitability.marginPercent.toFixed(1) }}%
                        </p>
                      </div>
                    </div>

                    <!-- Origen del Producto (Option Box - Mutualmente Exclusivo) -->
                    <div class="pt-4 border-t border-zinc-200 space-y-3">
                      <div>
                        <label class="text-xs font-black uppercase tracking-widest text-zinc-500 block">Etiqueta de Origen del Producto</label>
                        <p class="text-xs text-zinc-500 mt-1">Seleccione una opción. Al elegir una, la otra se deselecciona automáticamente.</p>
                      </div>

                      <div class="space-y-3">
                        <!-- Option Box 1: Hecho en Colombia -->
                        <div 
                          @click="originType = 'colombia'"
                          :class="[
                            'flex items-center justify-between p-4 rounded-2xl border-2 transition-all cursor-pointer select-none',
                            originType === 'colombia'
                              ? 'bg-yellow-500/10 border-yellow-500 text-zinc-950 shadow-sm'
                              : 'bg-white border-zinc-200 hover:border-zinc-300 hover:bg-zinc-50'
                          ]"
                        >
                          <div class="flex items-center gap-3">
                            <input 
                              type="radio" 
                              id="hechoEnColombiaRadio" 
                              name="productOrigin" 
                              value="colombia" 
                              v-model="originType" 
                              class="w-4 h-4 text-yellow-500 focus:ring-yellow-500 cursor-pointer"
                            />
                            <div class="space-y-0.5">
                              <label for="hechoEnColombiaRadio" class="font-bold cursor-pointer text-zinc-950 text-sm block">
                                Artículo Fabricado en Colombia
                              </label>
                              <p class="text-xs text-zinc-500">Muestra el distintivo patrio apoyando la industria local.</p>
                            </div>
                          </div>
                          <HechoEnColombiaSeal class-name="w-12 h-12 flex-shrink-0" />
                        </div>

                        <!-- Option Box 2: Producto Importado -->
                        <div 
                          @click="originType = 'importado'"
                          :class="[
                            'flex items-center justify-between p-4 rounded-2xl border-2 transition-all cursor-pointer select-none',
                            originType === 'importado'
                              ? 'bg-slate-900/10 border-slate-900 text-zinc-950 shadow-sm'
                              : 'bg-white border-zinc-200 hover:border-zinc-300 hover:bg-zinc-50'
                          ]"
                        >
                          <div class="flex items-center gap-3">
                            <input 
                              type="radio" 
                              id="importadoRadio" 
                              name="productOrigin" 
                              value="importado" 
                              v-model="originType" 
                              class="w-4 h-4 text-slate-900 focus:ring-slate-900 cursor-pointer"
                            />
                            <div class="space-y-0.5">
                              <label for="importadoRadio" class="font-bold cursor-pointer text-zinc-950 text-sm block">
                                Artículo Importado
                              </label>
                              <p class="text-xs text-zinc-500">Muestra el sello oficial de calidad de producto importado.</p>
                            </div>
                          </div>
                          <ImportadoSeal class-name="w-12 h-12 flex-shrink-0" />
                        </div>

                        <!-- Option Box 3: Sin Sello Especial -->
                        <div 
                          @click="originType = 'none'"
                          :class="[
                            'flex items-center justify-between p-3 px-4 rounded-2xl border-2 transition-all cursor-pointer select-none',
                            originType === 'none'
                              ? 'bg-zinc-100 border-zinc-400 text-zinc-950 shadow-sm'
                              : 'bg-white border-zinc-200 hover:border-zinc-300 hover:bg-zinc-50'
                          ]"
                        >
                          <div class="flex items-center gap-3">
                            <input 
                              type="radio" 
                              id="sinSelloRadio" 
                              name="productOrigin" 
                              value="none" 
                              v-model="originType" 
                              class="w-4 h-4 text-zinc-700 focus:ring-zinc-700 cursor-pointer"
                            />
                            <div>
                              <label for="sinSelloRadio" class="font-medium cursor-pointer text-zinc-700 text-xs block">
                                Sin distintivo especial (Estándar)
                              </label>
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>

                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Multimedia Section -->
          <div class="space-y-6">
            <div class="flex items-center justify-between">
              <div class="flex items-center gap-2">
                <ImageIcon class="w-5 h-5 text-zinc-400" />
                <label class="text-lg font-bold text-zinc-900">Multimedia del Producto</label>
              </div>
              <div class="flex gap-2">
                <span class="px-2 py-1 border border-zinc-200 rounded text-[10px] uppercase font-bold text-zinc-600">
                  {{ media.filter(m => m.type === 'image').length }}/10 Fotos
                </span>
                <span class="px-2 py-1 border border-zinc-200 rounded text-[10px] uppercase font-bold text-zinc-600">
                  {{ media.filter(m => m.type === 'video').length }}/1 Video
                </span>
              </div>
            </div>

            <div class="grid grid-cols-2 sm:grid-cols-4 md:grid-cols-6 gap-4">
              <div
                v-for="(item, index) in media"
                :key="item.url"
                class="relative aspect-square bg-zinc-100 rounded-2xl overflow-hidden group border border-zinc-200"
              >
                <img v-if="item.type === 'image'" :src="item.url" alt="" class="w-full h-full object-cover" />
                <div v-else class="w-full h-full flex items-center justify-center bg-zinc-900">
                  <Video class="w-8 h-8 text-white" />
                </div>
                <button
                  type="button"
                  @click="removeMedia(index)"
                  class="absolute top-2 right-2 p-1.5 bg-white/90 text-zinc-900 rounded-full opacity-0 group-hover:opacity-100 transition-opacity shadow-lg cursor-pointer"
                >
                  <X class="w-3 h-3" />
                </button>
              </div>
              
              <button
                v-if="media.filter(m => m.type === 'image').length < 10 || media.filter(m => m.type === 'video').length < 1"
                type="button"
                @click="mediaInputRef?.click()"
                class="aspect-square border-2 border-dashed border-zinc-200 rounded-2xl flex flex-col items-center justify-center gap-2 hover:border-zinc-900 hover:bg-zinc-50 transition-all text-zinc-400 hover:text-zinc-900 cursor-pointer"
              >
                <Plus class="w-6 h-6" />
                <span class="text-[10px] font-bold uppercase tracking-widest">Cargar</span>
              </button>
            </div>
            <input
              type="file"
              multiple
              accept="image/*,video/*"
              class="hidden"
              ref="mediaInputRef"
              @change="handleMediaUpload"
            />
          </div>

          <!-- Tallas y Saldos Section -->
          <div class="space-y-6">
            <div class="flex items-center justify-between">
              <div class="flex items-center gap-2">
                <Layers class="w-5 h-5 text-zinc-400" />
                <label class="text-lg font-bold text-zinc-900">Ingreso de Tallas y Saldos</label>
              </div>
              <button 
                type="button" 
                @click="addSizeRow" 
                class="gap-2 border border-zinc-300 rounded-lg px-3 py-1.5 text-xs font-bold text-zinc-700 flex items-center hover:bg-zinc-50 cursor-pointer"
              >
                <Plus class="w-4 h-4" /> Nueva Talla
              </button>
            </div>

            <div class="bg-white border border-zinc-200 rounded-2xl overflow-hidden shadow-sm">
              <table class="w-full">
                <thead class="bg-zinc-50 border-b border-zinc-200">
                  <tr>
                    <th class="px-6 py-4 text-left text-xs font-bold uppercase tracking-widest text-zinc-500">Talla</th>
                    <th class="px-6 py-4 text-left text-xs font-bold uppercase tracking-widest text-zinc-500">Saldo (Stock)</th>
                    <th class="px-6 py-4 w-16"></th>
                  </tr>
                </thead>
                <tbody class="divide-y divide-zinc-100">
                  <tr v-for="size in formData.sizes" :key="size.id">
                    <td class="px-6 py-4">
                      <input 
                        placeholder="Ej: M, 38, Única" 
                        v-model="size.size"
                        class="w-full h-10 px-3 rounded border border-transparent hover:border-zinc-200 focus:border-zinc-900 transition-all text-sm"
                      />
                    </td>
                    <td class="px-6 py-4">
                      <input 
                        type="number" 
                        placeholder="0" 
                        v-model.number="size.stock"
                        class="w-full h-10 px-3 rounded border border-transparent hover:border-zinc-200 focus:border-zinc-900 transition-all font-mono text-sm"
                      />
                    </td>
                    <td class="px-6 py-4">
                      <button 
                        v-if="formData.sizes && formData.sizes.length > 1"
                        type="button" 
                        @click="removeSizeRow(size.id)"
                        class="text-zinc-400 hover:text-red-500 hover:bg-red-50 p-2 rounded-lg cursor-pointer transition-colors"
                      >
                        <Trash2 class="w-4 h-4" />
                      </button>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <div class="pt-6 border-t border-zinc-100">
            <button 
              type="submit" 
              class="w-full h-16 text-xl font-black bg-zinc-900 hover:bg-zinc-800 text-white shadow-2xl transition-all rounded-2xl cursor-pointer"
            >
              Publicar Producto
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- Specs Dialog Modal -->
    <Transition
      enter-active-class="transition duration-300 ease-out"
      enter-from-class="opacity-0 scale-95"
      enter-to-class="opacity-100 scale-100"
      leave-active-class="transition duration-200 ease-in"
      leave-from-class="opacity-100 scale-100"
      leave-to-class="opacity-0 scale-95"
    >
      <div 
        v-if="isSpecsModalOpen" 
        class="fixed inset-0 z-50 bg-black/60 backdrop-blur-xs flex items-center justify-center p-4"
        @click.self="isSpecsModalOpen = false"
      >
        <div class="bg-white rounded-[2.5rem] max-w-2xl w-full p-8 max-h-[90vh] overflow-y-auto space-y-6 shadow-2xl">
          <div class="flex justify-between items-center border-b border-zinc-100 pb-4">
            <div>
              <h3 class="text-2xl font-black uppercase tracking-tight text-zinc-900">Especificaciones del Producto</h3>
              <p class="text-xs text-zinc-500">Ingrese medidas, materiales y cuidados del producto</p>
            </div>
            <button @click="isSpecsModalOpen = false" class="text-zinc-400 hover:text-zinc-900">
              <X class="w-6 h-6" />
            </button>
          </div>

          <div class="space-y-8 py-2">
            <div class="space-y-4">
              <label class="text-xs font-black uppercase tracking-widest text-zinc-400 block">Público Objetivo (Target)</label>
              <div class="grid grid-cols-2 sm:grid-cols-4 gap-2">
                <button
                  v-for="t in ['BABY', 'JUNIOR', 'JUVENIL', 'ADULTO'] as const"
                  :key="t"
                  type="button"
                  @click="formData.specifications!.target = t"
                  :class="[
                    'h-10 rounded-xl font-bold text-xs cursor-pointer border',
                    formData.specifications?.target === t ? 'bg-zinc-900 text-white border-zinc-900' : 'bg-white border-zinc-200 text-zinc-700 hover:bg-zinc-50'
                  ]"
                >
                  {{ t }}
                </button>
              </div>
            </div>

            <div class="space-y-4">
              <label class="text-xs font-black uppercase tracking-widest text-zinc-400 block">Guía de Medidas (cm)</label>
              <div class="grid grid-cols-2 sm:grid-cols-3 gap-4">
                <div v-for="m in measurementsList" :key="m.id" class="space-y-1.5">
                  <label class="text-[10px] font-bold uppercase text-zinc-500 block">{{ m.label }}</label>
                  <input 
                    placeholder="0 cm"
                    v-model="(formData.specifications!.measurements as any)[m.id]"
                    class="w-full h-10 px-3 rounded-lg border border-zinc-200 text-sm focus:outline-none focus:ring-1 focus:ring-zinc-900"
                  />
                </div>
              </div>
            </div>

            <div class="space-y-4">
              <div class="space-y-2">
                <label class="text-xs font-black uppercase tracking-widest text-zinc-400 block">Materiales</label>
                <textarea 
                  placeholder="Ej: 100% Algodón, Poliéster..."
                  v-model="formData.specifications!.materiales"
                  class="w-full rounded-xl min-h-[80px] p-3 border border-zinc-200 text-sm focus:outline-none focus:ring-1 focus:ring-zinc-900"
                />
              </div>
              <div class="space-y-2">
                <label class="text-xs font-black uppercase tracking-widest text-zinc-400 flex items-center gap-2">
                  <HeartPulse class="w-3 h-3" /> Información de Cuidado
                </label>
                <textarea 
                  placeholder="Ej: Lavar a mano, No usar blanqueador..."
                  v-model="formData.specifications!.cuidado"
                  class="w-full rounded-xl min-h-[80px] p-3 border border-zinc-200 text-sm focus:outline-none focus:ring-1 focus:ring-zinc-900"
                />
              </div>
            </div>
          </div>

          <div class="pt-4 border-t border-zinc-100">
            <button 
              @click="isSpecsModalOpen = false" 
              class="w-full bg-zinc-900 text-white rounded-xl h-12 font-bold uppercase tracking-widest text-xs cursor-pointer hover:bg-zinc-800 transition-colors"
            >
              Guardar Especificaciones
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import { useStoreApp } from '@/stores/storeApp';
import HechoEnColombiaSeal from '@/components/HechoEnColombiaSeal.vue';
import ImportadoSeal from '@/components/ImportadoSeal.vue';
import { 
  Plus, Trash2, Tag, Percent, Image as ImageIcon, Video, X, Palette, 
  Calculator, Info, Ruler, FileText, HeartPulse, Layers 
} from 'lucide-vue-next';
import type { Product, Category, WarehouseType, SizeStock } from '@/types';

const router = useRouter();
const route = useRoute();
const storeApp = useStoreApp();

const productIdToEdit = computed(() => route.query.id as string | undefined);
const isEditing = computed(() => !!productIdToEdit.value);

const storeCategories = computed<Category[]>(() => {
  return storeApp.store?.categories || ['Ropa', 'Hogar', 'Cuidado Personal', 'Deportes', 'Tecnología'];
});

const isSpecsModalOpen = ref(false);
const mediaInputRef = ref<HTMLInputElement | null>(null);
const media = ref<{ url: string, type: 'image' | 'video' }[]>([]);

onMounted(async () => {
  await storeApp.fetchSiteConfigAndOptions();
  if (productIdToEdit.value) {
    if (storeApp.products.length === 0) {
      await storeApp.fetchProducts();
    }
    const existing = storeApp.products.find(p => p.id === productIdToEdit.value);
    if (existing) {
      formData.value = JSON.parse(JSON.stringify(existing));
      if (existing.images && existing.images.length > 0) {
        media.value = existing.images.map(img => ({ url: img, type: 'image' }));
      }
    }
  }
});

const COLOR_PALETTE = computed(() => storeApp.catalogOptions.colorPalette);
const measurementsList = computed(() => storeApp.catalogOptions.measurementsList);

const formData = ref<Partial<Product>>({
  category: 'Ropa',
  type: '',
  description: '',
  colors: [],
  price: 0,
  discount: 0,
  cost: 0,
  warehouse: 'Bodega Venta',
  sizes: [{ id: '1', size: '', stock: 0 }],
  images: [],
  hechoEnColombia: false,
  importado: false,
  specifications: {
    target: 'ADULTO',
    measurements: {
      pecho: '', cintura: '', cadera: '',
      largoBrazo: '', anchoBrazo: '',
      largoPierna: '', anchoPierna: '', tiro: ''
    },
    materiales: '',
    cuidado: ''
  }
});

const originType = computed({
  get() {
    if (formData.value.hechoEnColombia) return 'colombia';
    if (formData.value.importado) return 'importado';
    return 'none';
  },
  set(val: string) {
    if (val === 'colombia') {
      formData.value.hechoEnColombia = true;
      formData.value.importado = false;
    } else if (val === 'importado') {
      formData.value.hechoEnColombia = false;
      formData.value.importado = true;
    } else {
      formData.value.hechoEnColombia = false;
      formData.value.importado = false;
    }
  }
});

const discountedPrice = computed(() => {
  const price = formData.value.price || 0;
  const discount = formData.value.discount || 0;
  return price - (price * (discount / 100));
});

const profitability = computed(() => {
  const price = discountedPrice.value || 0;
  const operation = price * 0.15;
  const administration = price * 0.12;
  const netTotal = price - (operation + administration);
  const ventaNetaIvaExcluido = netTotal / 1.19;
  const cost = formData.value.cost || 0;
  const margin = ventaNetaIvaExcluido > 0 ? ((ventaNetaIvaExcluido - cost) / ventaNetaIvaExcluido) : 0;
  const marginPercent = margin * 100;
  
  return {
    operation,
    administration,
    netTotal,
    ventaNetaIvaExcluido,
    marginPercent
  };
});

import { uploadCDNImage } from '@/services/api';

const isUploadingImage = ref(false);

const toggleColor = (colorName: string) => {
  const current = formData.value.colors || [];
  if (current.includes(colorName)) {
    formData.value.colors = current.filter(c => c !== colorName);
  } else {
    formData.value.colors = [...current, colorName];
  }
};

const handleMediaUpload = async (e: Event) => {
  const files = Array.from((e.target as HTMLInputElement).files || []);
  const newMedia = [...media.value];

  isUploadingImage.value = true;
  for (const file of files) {
    const isVideo = file.type.startsWith('video/');
    const currentImages = newMedia.filter(m => m.type === 'image').length;
    const currentVideos = newMedia.filter(m => m.type === 'video').length;

    if (isVideo && currentVideos < 1) {
      newMedia.push({ url: URL.createObjectURL(file), type: 'video' });
    } else if (!isVideo && currentImages < 10) {
      try {
        const cdnRes = await uploadCDNImage(file);
        newMedia.push({ url: cdnRes.cdn_url, type: 'image' });
      } catch (err) {
        console.warn('CDN Upload failed, fallback to local URL:', err);
        newMedia.push({ url: URL.createObjectURL(file), type: 'image' });
      }
    }
  }
  isUploadingImage.value = false;

  media.value = newMedia;
  formData.value.images = newMedia.filter(m => m.type === 'image').map(m => m.url);
};

const removeMedia = (index: number) => {
  media.value.splice(index, 1);
  formData.value.images = media.value.filter(m => m.type === 'image').map(m => m.url);
};

const addSizeRow = () => {
  const newSize: SizeStock = {
    id: Math.random().toString(36).substring(2, 11),
    size: '',
    stock: 0
  };
  formData.value.sizes = [...(formData.value.sizes || []), newSize];
};

const removeSizeRow = (id: string) => {
  formData.value.sizes = (formData.value.sizes || []).filter(s => s.id !== id);
};

const handleSubmit = async () => {
  if (formData.value.category && formData.value.type && formData.value.description) {
    const productPayload = {
      ...(productIdToEdit.value ? { id: productIdToEdit.value } : {}),
      storeId: formData.value.storeId || storeApp.store?.brandName || 'taller-medellin-01',
      category: formData.value.category as Category,
      type: formData.value.type,
      description: formData.value.description,
      colors: formData.value.colors || [],
      price: formData.value.price || 0,
      discount: formData.value.discount || 0,
      discountedPrice: discountedPrice.value,
      cost: formData.value.cost,
      warehouse: formData.value.warehouse as WarehouseType,
      hechoEnColombia: !!formData.value.hechoEnColombia,
      importado: !!formData.value.importado,
      sizes: formData.value.sizes || [],
      images: formData.value.images || [],
      specifications: formData.value.specifications
    };

    if (productIdToEdit.value) {
      await storeApp.updateProduct(productPayload as Product);
    } else {
      await storeApp.addProduct(productPayload);
    }
    router.push('/inventory');
  }
};
</script>

