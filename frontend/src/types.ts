export type Category = 'Ropa' | 'Hogar' | 'Cuidado Personal' | 'Deportes' | 'Tecnología';

export type SponsorTier = 'DIAMOND' | 'GOLD' | 'SILVER' | 'BRONZE' | 'FREE';

export interface Store {
  id?: string;
  nit: string;
  razonSocial: string;
  direccion: string;
  telefono: string;
  email: string;
  city?: string;
  department?: string;
  categories?: Category[];
  brandName: string;
  brandLogo?: string;
  slogan?: string;
  qualityScore?: number;
  esgScore?: number;
  installedCapacity?: number;
  isSponsored?: boolean;
  sponsorPriority?: number;
  sponsorTier?: SponsorTier;
  sponsorExpiresAt?: string;
  target18Plus?: boolean;
  documents?: {
    rut?: string;
    ccRepLegal?: string;
    camaraComercio?: string;
  };
}

export interface Address {
  id: string;
  label: string;
  address: string;
  isDefaultShipping: boolean;
}

export interface Customer {
  id: string;
  name: string;
  docType: string;
  docNumber: string;
  email: string;
  phone: string;
  addresses: Address[];
}

export type WarehouseType = 'Bodega Venta' | 'Bodega Preventa' | 'Bodega Outlet';

export interface SizeStock {
  id: string;
  size: string;
  stock: number;
}

export interface Product {
  id: string;
  storeId: string;
  category: Category;
  type: string;
  description: string;
  colors: string[];
  price: number;
  discount: number; // 0-90
  discountedPrice: number;
  cost?: number;
  hechoEnColombia?: boolean;
  importado?: boolean;
  isNew?: boolean;
  isOffer?: boolean;
  sizes: SizeStock[];
  warehouse: WarehouseType;
  images: string[];
  specifications?: {
    target?: 'BABY' | 'JUNIOR' | 'JUVENIL' | 'ADULTO';
    measurements?: {
      pecho?: string;
      cintura?: string;
      cadera?: string;
      largoBrazo?: string;
      anchoBrazo?: string;
      largoPierna?: string;
      anchoPierna?: string;
      tiro?: string;
    };
    materiales?: string;
    cuidado?: string;
  };
}

export interface CarouselSlide {
  id?: string;
  title: string;
  subtitle: string;
  image: string;
  tag: string;
  link?: string;
  order?: number;
  active?: boolean;
}

export interface Promotion {
  id?: string;
  title: string;
  description: string;
  discountTag: string;
  categoryTarget: string;
  buttonText: string;
  active?: boolean;
}

export interface SiteConfig {
  appName: string;
  projectTitle: string;
  supportEmail: string;
  supportPhone: string;
  location: string;
  copyright: string;
}

export interface CatalogOptions {
  colorPalette: { name: string; hex: string }[];
  measurementsList: { id: string; label: string }[];
  warehouses: { type: string; iconName: string; color: string; description: string }[];
  careTipsByCategory: Record<string, string>;
}

export type OrderStatus = 
  | 'Pendiente' 
  | 'En Banda de Picking' 
  | 'Picking Finalizado con Éxito' 
  | 'Novedad en Picking' 
  | 'Facturado' 
  | 'Despachado';

export type PickingNovelty = 'Producto Faltante' | 'Reprocesar Pedido';

export interface OrderItem {
  productId: string;
  description: string;
  size?: string;
  quantity: number;
  price: number;
}

export interface Order {
  id: string;
  customerName: string;
  customerEmail?: string;
  shippingAddress?: string;
  date: string;
  items: OrderItem[];
  total: number;
  status: OrderStatus;
  novelty?: PickingNovelty;
  invoiceNumber?: string;
  trackingNumber?: string;
  carrier?: string;
  barcode?: string;
  wompiReference?: string;
  wompiSignature?: string;
}

export interface CartItem {
  product: Product;
  size: string;
  quantity: number;
}

export interface Review {
  id: string;
  productId: string;
  customerName: string;
  rating: number;
  comment: string;
  date: string;
}

