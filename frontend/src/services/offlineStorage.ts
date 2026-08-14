/**
 * Servicio de Almacenamiento Offline-First e IndexedDB para el sistema MES SaaS en talleres satélites.
 * Garantiza que si un operario escanea códigos QR en zonas con baja conectividad celular (4G/5G),
 * los registros se encolen localmente en IndexedDB y se sincronicen en segundo plano al reconectarse.
 */

export interface OfflineQRScan {
  id: string;
  qrCode: string;
  station: 'CORTE' | 'CONFECCION' | 'ESTAMPADO' | 'LAVANDERIA' | 'EMPAQUE';
  operatorId: string;
  timestamp: string;
  synced: boolean;
}

const DB_NAME = 'c2m_mes_offline_db';
const STORE_NAME = 'qr_scans_queue';
const DB_VERSION = 1;

function openDB(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open(DB_NAME, DB_VERSION);
    request.onupgradeneeded = () => {
      const db = request.result;
      if (!db.objectStoreNames.contains(STORE_NAME)) {
        const store = db.createObjectStore(STORE_NAME, { keyPath: 'id' });
        store.createIndex('synced', 'synced', { unique: false });
      }
    };
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
}

export async function saveOfflineScan(scan: Omit<OfflineQRScan, 'id' | 'synced'>): Promise<OfflineQRScan> {
  const db = await openDB();
  const record: OfflineQRScan = {
    ...scan,
    id: `scan-${Date.now()}-${Math.random().toString(36).substring(2, 7)}`,
    synced: false
  };

  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_NAME, 'readwrite');
    const store = tx.objectStore(STORE_NAME);
    const req = store.add(record);
    req.onsuccess = () => resolve(record);
    req.onerror = () => reject(req.error);
  });
}

export async function getUnsyncedScans(): Promise<OfflineQRScan[]> {
  const db = await openDB();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_NAME, 'readonly');
    const store = tx.objectStore(STORE_NAME);
    const index = store.index('synced');
    const req = index.getAll(IDBKeyRange.only(false));
    req.onsuccess = () => resolve(req.result as OfflineQRScan[]);
    req.onerror = () => reject(req.error);
  });
}

export async function markScanAsSynced(id: string): Promise<void> {
  const db = await openDB();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_NAME, 'readwrite');
    const store = tx.objectStore(STORE_NAME);
    const getReq = store.get(id);
    getReq.onsuccess = () => {
      const data = getReq.result as OfflineQRScan;
      if (data) {
        data.synced = true;
        store.put(data);
      }
      resolve();
    };
    getReq.onerror = () => reject(getReq.error);
  });
}

export async function syncOfflineScansWithServer(): Promise<{ syncedCount: number; errorsCount: number }> {
  const pending = await getUnsyncedScans();
  let syncedCount = 0;
  let errorsCount = 0;

  for (const scan of pending) {
    try {
      const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api/v1';
      const res = await fetch(`${API_BASE}/mes/qr-telemetry`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          qrCode: scan.qrCode,
          station: scan.station,
          operatorId: scan.operatorId
        })
      });

      if (res.ok) {
        await markScanAsSynced(scan.id);
        syncedCount++;
      } else {
        errorsCount++;
      }
    } catch {
      errorsCount++;
    }
  }

  return { syncedCount, errorsCount };
}

// Escuchador de reconexión a Internet
if (typeof window !== 'undefined') {
  window.addEventListener('online', () => {
    console.log('Conexión 4G/5G restablecida en taller. Iniciando sincronización de escaneos QR offline...');
    syncOfflineScansWithServer();
  });
}
