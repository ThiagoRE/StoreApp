/**
 * Módulo de Almacenamiento Offline-First (IndexedDB) para el Sistema MES SaaS
 * Permite que los talleres satélites registren datos de producción y lotes sin conexión a Internet.
 */

export interface OfflineWorkOrder {
  id?: number;
  batchNumber: string;
  styleName: string;
  targetQuantity: number;
  completedQuantity: number;
  station: 'CORTE' | 'CONFECCION' | 'ESTAMPADO' | 'EMPAQUE';
  status: 'PENDIENTE' | 'EN_PROCESO' | 'COMPLETADO';
  timestamp: string;
  synced: boolean;
}

const DB_NAME = 'C2M_MES_OfflineDB';
const DB_VERSION = 1;

export function openMESIndexedDB(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open(DB_NAME, DB_VERSION);

    request.onupgradeneeded = (event: IDBVersionChangeEvent) => {
      const db = (event.target as IDBOpenDBRequest).result;
      if (!db.objectStoreNames.contains('work_orders')) {
        const store = db.createObjectStore('work_orders', { keyPath: 'id', autoIncrement: true });
        store.createIndex('batchNumber', 'batchNumber', { unique: false });
        store.createIndex('synced', 'synced', { unique: false });
      }
    };

    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
}

export async function saveOfflineWorkOrder(order: Omit<OfflineWorkOrder, 'id'>): Promise<number> {
  const db = await openMESIndexedDB();
  return new Promise((resolve, reject) => {
    const tx = db.transaction('work_orders', 'readwrite');
    const store = tx.objectStore('work_orders');
    const req = store.add(order);

    req.onsuccess = () => resolve(req.result as number);
    req.onerror = () => reject(req.error);
  });
}

export async function getUnsyncedWorkOrders(): Promise<OfflineWorkOrder[]> {
  const db = await openMESIndexedDB();
  return new Promise((resolve, reject) => {
    const tx = db.transaction('work_orders', 'readonly');
    const store = tx.objectStore('work_orders');
    const index = store.index('synced');
    const req = index.getAll(IDBKeyRange.only(false));

    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

export async function markOrdersAsSynced(ids: number[]): Promise<void> {
  const db = await openMESIndexedDB();
  const tx = db.transaction('work_orders', 'readwrite');
  const store = tx.objectStore('work_orders');

  for (const id of ids) {
    const getReq = store.get(id);
    getReq.onsuccess = () => {
      if (getReq.result) {
        const updated = { ...getReq.result, synced: true };
        store.put(updated);
      }
    };
  }

  return new Promise((resolve, reject) => {
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
}
