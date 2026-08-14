import { createRouter, createWebHistory } from 'vue-router';
import type { RouteRecordRaw } from 'vue-router';

import CustomerHomeView from '@/views/CustomerHomeView.vue';
import CategoryView from '@/views/CategoryView.vue';
import ProductDetailView from '@/views/ProductDetailView.vue';
import CartView from '@/views/CartView.vue';
import WishlistView from '@/views/WishlistView.vue';
import ProductCompareView from '@/views/ProductCompareView.vue';
import CheckoutSuccessView from '@/views/CheckoutSuccessView.vue';
import MyPurchasesView from '@/views/MyPurchasesView.vue';
import StoreRegistrationView from '@/views/StoreRegistrationView.vue';
import StoreLoginView from '@/views/StoreLoginView.vue';
import CustomerRegistrationView from '@/views/CustomerRegistrationView.vue';
import InventoryView from '@/views/InventoryView.vue';
import ProductCreateView from '@/views/ProductCreateView.vue';
import AnalyticsView from '@/views/AnalyticsView.vue';
import LogisticsView from '@/views/LogisticsView.vue';
import AITrendDashboardView from '@/views/AITrendDashboardView.vue';
import GamificationView from '@/views/GamificationView.vue';
import StoreDetailView from '@/views/StoreDetailView.vue';
import StoreProfileEditView from '@/views/StoreProfileEditView.vue';

const routes: Array<RouteRecordRaw> = [
  { path: '/', name: 'home', component: CustomerHomeView },
  { path: '/category/:category?', name: 'category', component: CategoryView },
  { path: '/product/:id', name: 'product-detail', component: ProductDetailView },
  { path: '/store/:id', name: 'store-detail', component: StoreDetailView },
  { path: '/store-profile', name: 'store-profile', component: StoreProfileEditView },
  { path: '/cart', name: 'cart', component: CartView },
  { path: '/wishlist', name: 'wishlist', component: WishlistView },
  { path: '/compare', name: 'compare', component: ProductCompareView },
  { path: '/checkout-success', name: 'checkout-success', component: CheckoutSuccessView },
  { path: '/my-purchases', name: 'my-purchases', component: MyPurchasesView },
  { path: '/store-registration', name: 'store-registration', component: StoreRegistrationView },
  { path: '/store-login', name: 'store-login', component: StoreLoginView },
  { path: '/customer-registration', name: 'customer-registration', component: CustomerRegistrationView },
  { path: '/inventory', name: 'inventory', component: InventoryView },
  { path: '/product-create', name: 'product-create', component: ProductCreateView },
  { path: '/analytics', name: 'analytics', component: AnalyticsView },
  { path: '/logistics', name: 'logistics', component: LogisticsView },
  { path: '/ai-trends', name: 'ai-trends', component: AITrendDashboardView },
  { path: '/gamification', name: 'gamification', component: GamificationView },
  { path: '/:pathMatch(.*)*', redirect: '/' }
];

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 };
  }
});

export default router;
