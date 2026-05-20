#!/usr/bin/env python3
"""
DIAGNÓSTICO MIND MONITOR
========================
Sniffer puro que escucha en el puerto 5001 y muestra TODO lo que Mind Monitor
está enviando. Úsalo para saber qué topics OSC llegan realmente.

IMPORTANTE: AYANAMI debe estar CERRADO antes de correr esto — ambos quieren el
puerto 5001 y se pelean.

Uso:
    python diagnose_mindmonitor.py

Mientras corre:
    - Cada mensaje único se imprime UNA VEZ con su valor de muestra
    - Los repetidos solo incrementan contador (para no inundar la pantalla)
    - Cada 5 segundos se imprime un resumen
    - Ctrl+C imprime el resumen final con TODO lo recibido
"""

import time
import sys
from collections import defaultdict
from pythonosc.dispatcher import Dispatcher
from pythonosc.osc_server import BlockingOSCUDPServer

PORT = 5001

# Estado
topics = defaultdict(lambda: {'count': 0, 'first_value': None, 'last_value': None,
                              'first_seen': None, 'last_seen': None, 'n_args': 0})
total_messages = 0
start_time = time.time()


def handle(address, *args):
    """Captura cualquier mensaje OSC y lo cataloga"""
    global total_messages
    total_messages += 1
    
    info = topics[address]
    info['count'] += 1
    info['n_args'] = len(args)
    info['last_value'] = args
    info['last_seen'] = time.time()
    
    if info['first_value'] is None:
        info['first_value'] = args
        info['first_seen'] = time.time()
        # Primera vez que vemos este topic — imprimir
        elapsed = time.time() - start_time
        n_args = len(args)
        # Formatear valores compactamente
        vals_str = ', '.join(_fmt(v) for v in args[:6])
        if n_args > 6:
            vals_str += f', ... (+{n_args - 6})'
        print(f"  [+{elapsed:5.1f}s] 🆕 {address}")
        print(f"             {n_args} arg{'s' if n_args != 1 else ''}: ({vals_str})")


def _fmt(v):
    """Formato compacto para imprimir valores"""
    if isinstance(v, float):
        return f"{v:.3f}"
    return str(v)


def print_summary():
    """Resumen de todo lo recibido, agrupado por categoría"""
    elapsed = time.time() - start_time
    print("\n" + "=" * 75)
    print(f"📊 RESUMEN — {total_messages} mensajes en {elapsed:.1f}s ({total_messages/elapsed:.1f} msg/s)")
    print(f"   {len(topics)} topics OSC únicos")
    print("=" * 75)
    
    if not topics:
        print("\n❌ NO se recibió ningún mensaje OSC en el puerto 5001.")
        print("\nPosibles causas:")
        print("  • Mind Monitor no está streamando (verifica que diga 'OSC Streaming to...')")
        print("  • IP destino mal configurada en Mind Monitor (debe ser la IP de este Mac)")
        print("  • Mac y teléfono en redes WiFi distintas")
        print("  • Firewall de macOS bloqueando UDP 5001")
        return
    
    # Agrupar por categoría
    categories = defaultdict(list)
    for addr in sorted(topics.keys()):
        if '/eeg' in addr and 'elements' not in addr:
            categories['RAW EEG (lo que AYANAMI necesita)'].append(addr)
        elif '/elements/' in addr:
            categories['ELEMENTS (bandas pre-calculadas + eventos)'].append(addr)
        elif '/acc' in addr:
            categories['ACELERÓMETRO'].append(addr)
        elif '/gyro' in addr:
            categories['GIRÓSCOPO'].append(addr)
        elif '/ppg' in addr:
            categories['PPG (heartbeat)'].append(addr)
        elif '/batt' in addr:
            categories['BATERÍA'].append(addr)
        else:
            categories['OTROS'].append(addr)
    
    for cat, addrs in categories.items():
        print(f"\n🔹 {cat}")
        for addr in addrs:
            info = topics[addr]
            rate = info['count'] / max(0.1, info['last_seen'] - info['first_seen'])
            vals = info['last_value']
            vals_str = ', '.join(_fmt(v) for v in vals[:5])
            if len(vals) > 5:
                vals_str += f', ... ({len(vals)} args total)'
            print(f"   {addr}")
            print(f"      {info['count']:6d} msg ({rate:5.1f} Hz, {info['n_args']} args)  →  ({vals_str})")
    
    # Veredicto sobre raw EEG
    has_raw_eeg = any('/eeg' in a and 'elements' not in a for a in topics.keys())
    has_elements = any('/elements/' in a for a in topics.keys())
    
    print("\n" + "=" * 75)
    print("🩺 DIAGNÓSTICO")
    print("=" * 75)
    if has_raw_eeg:
        print("✅ Mind Monitor SÍ envía raw EEG. AYANAMI debería poder procesarlo.")
        print("   Si igual no anda, revisa que el modo (average/individual) esté bien")
        print("   y que el sensor tenga buen contacto (HSI verdes en Mind Monitor).")
    else:
        print("❌ Mind Monitor NO envía raw EEG en /muse/eeg.")
        if has_elements:
            print("✅ Pero SÍ envía bandas pre-calculadas en /muse/elements/*")
            print("\nTienes dos opciones:")
            print("   A) Habilitar 'Stream Raw EEG' en Mind Monitor (busca el toggle")
            print("      en Settings, debajo de OSC Stream Brainwaves)")
            print("   B) Modificar AYANAMI para usar las bandas pre-calculadas")
            print("      (sin filtros butter, más simple, alineado con Mind Monitor)")
        else:
            print("❌ Tampoco hay /muse/elements/* — algo está mal con el stream.")


def main():
    print("=" * 75)
    print("  🔍 SNIFFER OSC — Mind Monitor Diagnóstico")
    print(f"     Escuchando en puerto {PORT} (todas las interfaces)")
    print("=" * 75)
    print("\n¿AYANAMI está cerrado? Si no, vas a tener un conflicto de puerto.")
    print("\nPasos:")
    print("  1. Asegúrate que Muse esté conectado a Mind Monitor")
    print("  2. Verifica que Mind Monitor diga 'OSC Streaming to <tu_ip>:5001'")
    print("  3. Espera unos 10-20 segundos — los topics aparecen acá abajo")
    print("  4. Ctrl+C para terminar y ver el resumen final\n")
    print("-" * 75)
    print("📡 Esperando OSC...\n")
    
    dispatcher = Dispatcher()
    dispatcher.set_default_handler(handle)
    
    try:
        server = BlockingOSCUDPServer(("0.0.0.0", PORT), dispatcher)
    except OSError as e:
        print(f"\n❌ No pude abrir el puerto {PORT}: {e}")
        print("   Probablemente AYANAMI sigue corriendo. Ciérralo y vuelve a intentar.")
        sys.exit(1)
    
    try:
        last_status = time.time()
        while True:
            server.handle_request()
            # Status cada 5s
            now = time.time()
            if now - last_status >= 5.0:
                last_status = now
                if total_messages > 0:
                    print(f"  ⏱  +{now - start_time:.0f}s: {total_messages} msg, {len(topics)} topics únicos")
                else:
                    print(f"  ⏱  +{now - start_time:.0f}s: aún nada... ¿Mind Monitor está streamando?")
    except KeyboardInterrupt:
        print("\n\n⏹  Detenido.")
        print_summary()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print_summary()


if __name__ == "__main__":
    main()
