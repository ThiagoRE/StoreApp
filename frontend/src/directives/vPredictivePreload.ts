import type { Directive, DirectiveBinding } from 'vue';

const observerMap = new WeakMap<HTMLElement, IntersectionObserver>();

export const vPredictivePreload: Directive = {
  mounted(el: HTMLElement, binding: DirectiveBinding<string | { src: string; srcset?: string }>) {
    const rawValue = binding.value;
    const imageSrc = typeof rawValue === 'string' ? rawValue : rawValue?.src;
    const imageSrcset = typeof rawValue === 'object' ? rawValue?.srcset : undefined;

    if (!imageSrc) return;

    // Si IntersectionObserver no está soportado, cargar inmediatamente
    if (!('IntersectionObserver' in window)) {
      if (el instanceof HTMLImageElement) {
        el.src = imageSrc;
        if (imageSrcset) el.srcset = imageSrcset;
      }
      return;
    }

    const observer = new IntersectionObserver(
      (entries, obs) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            // Precarga predictiva en memoria de la imagen WebP
            const imgLoader = new Image();
            imgLoader.src = imageSrc;
            if (imageSrcset) imgLoader.srcset = imageSrcset;

            imgLoader.onload = () => {
              if (el instanceof HTMLImageElement) {
                el.src = imageSrc;
                if (imageSrcset) el.srcset = imageSrcset;
                el.classList.add('fade-in-loaded');
              }
            };

            // Dejar de observar una vez precargada
            obs.unobserve(el);
            observerMap.delete(el);
          }
        });
      },
      {
        rootMargin: '250px 0px', // Precargar 250px antes de entrar al viewport
        threshold: 0.01,
      }
    );

    observer.observe(el);
    observerMap.set(el, observer);
  },

  unmounted(el: HTMLElement) {
    const observer = observerMap.get(el);
    if (observer) {
      observer.unobserve(el);
      observerMap.delete(el);
    }
  },
};
