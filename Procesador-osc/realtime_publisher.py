#!/usr/bin/env python3
"""
realtime_publisher.py
====================
Publica samples cerebrales procesados por py-v26 al canal Realtime de Supabase
en biomechanics.cl/live — sin tocar el flujo OSC existente hacia TouchDesigner.

Uso desde py-v26:
    from realtime_publisher import RealtimePublisher

    publisher = RealtimePublisher(
        supabase_url=os.environ.get('SUPABASE_URL'),
        anon_key=os.environ.get('SUPABASE_ANON_KEY'),
        channel='bm:brain:tomas',
        rate_hz=2.0,    # respeta el throttling de Supabase free tier
    )
    publisher.start()

    # En el loop de proceso EEG:
    publisher.update_bands(delta=z_d, theta=z_t, alpha=z_a, beta=z_b, gamma=z_g)
    publisher.update_bpm(bpm)
    publisher.send_event('jaw_clench')   # o 'blink'

    # Al cerrar:
    publisher.stop()

Diseño:
  - Thread de envío independiente (no bloquea el loop de OSC)
  - Estado mutable protegido por lock
  - Snapshot enviado cada `1/rate_hz` segundos
  - Eventos discretos en cola (no se pierden si llegan muchos juntos)
  - Si Supabase no responde, falla silenciosamente y reintenta en el próximo tick
"""

import time
import threading
import queue
import requests
from pathlib import Path
import os


class RealtimePublisher:
    def __init__(self, supabase_url, anon_key, channel='bm:brain:tomas', rate_hz=2.0):
        if not supabase_url or not anon_key:
            raise ValueError('supabase_url y anon_key son requeridos')

        self.url = f"{supabase_url.rstrip('/')}/realtime/v1/api/broadcast"
        self.headers = {
            'apikey':        anon_key,
            'Authorization': f'Bearer {anon_key}',
            'Content-Type':  'application/json',
        }
        self.channel  = channel
        self.interval = 1.0 / rate_hz

        # Estado mutable — protegido por lock
        self._state = {
            'z_delta': 0.0,
            'z_theta': 0.0,
            'z_alpha': 0.0,
            'z_beta':  0.0,
            'z_gamma': 0.0,
            'bpm':     None,
            # Desviación de acelerómetro respecto a posición neutra del baseline
            # — usado por el cliente para inclinar el plano orbital cuando el usuario mueve la cabeza.
            'acc_dx':  0.0,
            'acc_dy':  0.0,
            'acc_dz':  0.0,
        }
        self._lock = threading.Lock()

        # Cola de eventos discretos (FIFO, hasta 100 buffered)
        self._events = queue.Queue(maxsize=100)

        # Thread + control
        self._running = False
        self._thread  = None
        self._t_start = None

        # Stats
        self.sent_count   = 0
        self.failed_count = 0

    # ── Lifecycle ─────────────────────────────────────────────────────────────
    def start(self):
        if self._running:
            return
        self._running = True
        self._t_start = time.time()
        self._thread  = threading.Thread(target=self._run, daemon=True, name='RealtimePublisher')
        self._thread.start()

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=2.0)

    # ── API pública: alimentadores de estado ──────────────────────────────────
    def update_bands(self, delta=None, theta=None, alpha=None, beta=None, gamma=None):
        """Actualiza Z-scores de bandas. Cualquier parámetro None se ignora."""
        with self._lock:
            if delta is not None: self._state['z_delta'] = float(delta)
            if theta is not None: self._state['z_theta'] = float(theta)
            if alpha is not None: self._state['z_alpha'] = float(alpha)
            if beta  is not None: self._state['z_beta']  = float(beta)
            if gamma is not None: self._state['z_gamma'] = float(gamma)

    def update_bpm(self, bpm):
        """Actualiza heart rate. None = sin lectura aún."""
        with self._lock:
            self._state['bpm'] = float(bpm) if bpm is not None else None

    def update_acc_deviation(self, dx=None, dy=None, dz=None):
        """Actualiza la desviación del acelerómetro respecto al baseline neutro.
        El cliente usa esto para inclinar el plano orbital cuando el usuario mueve la cabeza.
        Cualquier parámetro None se ignora."""
        with self._lock:
            if dx is not None: self._state['acc_dx'] = float(dx)
            if dy is not None: self._state['acc_dy'] = float(dy)
            if dz is not None: self._state['acc_dz'] = float(dz)

    def send_event(self, event_type):
        """Encola un evento discreto: 'blink', 'jaw_clench', etc.
        Se enviará en el próximo tick. Si la cola está llena, se descarta."""
        try:
            self._events.put_nowait(str(event_type))
        except queue.Full:
            pass

    # ── Loop interno de envío ────────────────────────────────────────────────
    def _run(self):
        next_tick = time.time()
        while self._running:
            now = time.time()
            if now >= next_tick:
                next_tick = now + self.interval

                # Snapshot atómico
                with self._lock:
                    payload = dict(self._state)
                payload['t'] = round(now - self._t_start, 3)

                # Pop un evento si hay
                try:
                    payload['event'] = self._events.get_nowait()
                except queue.Empty:
                    payload['event'] = None

                self._send(payload)

            # Sleep corto para no quemar CPU
            time.sleep(0.02)

    def _send(self, payload):
        try:
            body = {
                'messages': [{
                    'topic':   self.channel,
                    'event':   'sample',
                    'payload': payload,
                    'private': False,
                }]
            }
            r = requests.post(self.url, json=body, headers=self.headers, timeout=2.0)
            if r.status_code < 400:
                self.sent_count += 1
            else:
                self.failed_count += 1
        except requests.RequestException:
            self.failed_count += 1

    @property
    def stats(self):
        return {'sent': self.sent_count, 'failed': self.failed_count}


# ── Utilidad: cargar Supabase config desde .env del sitio web ────────────────
def load_supabase_from_website_env(website_path=None):
    """Lee SUPABASE_URL y SUPABASE_ANON_KEY desde el .env.local del repo web,
    para no duplicar credenciales. Retorna (url, key) o (None, None)."""
    if website_path is None:
        website_path = Path.home() / 'Documents' / 'GitHub' / 'biomechanics-website'
    env_file = Path(website_path) / '.env.local'
    if not env_file.exists():
        return (None, None)

    url, key = None, None
    for line in env_file.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        k, _, v = line.partition('=')
        k = k.strip()
        if not k.isidentifier():
            continue
        v = v.strip().strip('"').strip("'")
        if k == 'SUPABASE_URL':
            url = v
        elif k == 'SUPABASE_ANON_KEY':
            key = v
    return (url, key)


# ── Test manual ──────────────────────────────────────────────────────────────
if __name__ == '__main__':
    import math
    url, key = load_supabase_from_website_env()
    if not url or not key:
        url = os.environ.get('SUPABASE_URL', '')
        key = os.environ.get('SUPABASE_ANON_KEY', '')
    if not url or not key:
        print('ERROR: define SUPABASE_URL y SUPABASE_ANON_KEY en env o en biomechanics-website/.env.local')
        exit(1)

    print(f'Publicando a {url} canal bm:brain:tomas a 2 Hz...')
    pub = RealtimePublisher(url, key, rate_hz=2.0)
    pub.start()

    t0 = time.time()
    try:
        while True:
            t = time.time() - t0
            pub.update_bands(
                delta=0.5*math.sin(t/30),
                theta=0.8*math.sin(t/45 + 1),
                alpha=1.0*math.sin(t/60 + 2),
                beta =0.6*math.sin(t/20 + 3),
                gamma=0.4*math.sin(t/15 + 4),
            )
            pub.update_bpm(72 + 8*math.sin(t/90))
            if int(t) % 7 == 0 and int(t*10) % 10 == 0:
                pub.send_event('blink')
            time.sleep(0.1)
    except KeyboardInterrupt:
        pub.stop()
        print(f'\nStats: {pub.stats}')
