# Handoff rapido - TouchDesigner segmentos + MIDI + ESP32

## 1) Objetivo actual
Controlar segmentos LED en vivo sin mouse, usando Launchpad + Komplete Kontrol M32, publicando por MQTT hacia ESP32.

Estado funcional esperado:
- Controladores MIDI modifican estado de segmentos en constant1.
- Rama de segmentos normaliza/clampa y publica cambios por MQTT.
- ESP32 recibe topics de segmentos + audio/fx y renderiza.

## 2) Archivos clave (correlacion directa)

- Launchpad (chopexec2):
  - biomechanics-source-code/Visualizador-osc/TouchDesigner-live-control/chopexec_launchpad_segments.py
  - Rol: acciones discretas, seleccion de target, bordes start/end por pasos, direccion, enable, snapshots, fx.

- M32 (chopexec1):
  - biomechanics-source-code/Visualizador-osc/TouchDesigner-live-control/chopexec_m32_segments.py
  - Rol: control continuo (master/reaction/speed/hue/sat/val), start/end con knobs, y algunas notas para toggles/fx.

- Publicador segmentos (chopexec3):
  - biomechanics-source-code/Visualizador-osc/TouchDesigner-live-control/chopexec3_segments_publisher.py
  - Rol: escucha null_segments_out y publica topics de segmentos solo cuando cambian.

- Publicador audio (chop_exec_audio_publish) — CREADO 2026-06-20:
  - biomechanics-source-code/Visualizador-osc/TouchDesigner-live-control/chopexec_audio_publish.py
  - Rol: escucha null_features y publica rms/low/mid/high/onset por MQTT local.
  - Canales esperados en null_features: rms, low, mid, high, onset
  - MQTT DAT: mqttclient_audio
  - IMPORTANTE: en v1.8.toe este DAT tenia el template vacio — pegar el script manualmente.

- ESP32 receptor — firmware activo:
  - biomechanics-source-code/ESP32-base/ESP32_Bioplant_59-250-led-touch-ayanami-3-local-broker/ESP32_Bioplant_59-250-led-touch-ayanami-3-local-broker.ino
  - Rol: consume topics de segmentos/audio/midi/fx y renderiza tiras.
  - NOTA: la carpeta fue renombrada (2026-06-20) para cumplir regla de Arduino IDE (carpeta = nombre del .ino).
  - Los otros sketches estan como .ino.bak en la misma carpeta.

## 3) Mapa de nodos en TouchDesigner (wiring exacto)

Rama de estado/segmentos:
1. constant1
2. select_idx -> limit_idx
3. select_flags -> clamp_flags
4. select_dir -> expression_dir
5. merge_segments
6. null_segments_out
7. chopexec3 (CHOP Execute DAT) conectado a null_segments_out

Entradas MIDI:
1. midiin_launchpad -> chopexec2 (script launchpad)
2. midi_komplete -> chopexec1 (script m32)

Rama audio:
1. audiodev -> select -> math_to_mono -> analyze_rms -> slope_onset -> math_onset_rectify
2. filter_low/mid/high -> analyze -> limit -> merge_features1 -> limit1 -> null_features
3. null_features -> chop_exec_audio_publish (script audio publish)

Regla importante:
- chopexec1 y chopexec2 no necesitan cable desde constant1.
- Ambos escriben/readen constant1 por ruta interna (op).

## 4) Config de CHOP Execute (critico)

Para chopexec1, chopexec2, chopexec3 y chop_exec_audio_publish:
- Active: On
- Value Change: On
- Off to On: Off
- While On: Off
- On to Off: Off
- While Off: Off

Si activas triggers sin callback implementado, aparece error tipo:
- Cannot find function named onOnToOff
- Cannot find function named onValueChange

## 5) Config de rutas internas (scripts)

En los tres scripts revisar:
- STATE_CHOP_PATH
- MQTT_DAT_PATH
- PROJECT_PATH

Valor actual esperado:
- STATE_CHOP_PATH = constant1
- MQTT_DAT_PATH = mqttclient_audio
- PROJECT_PATH = /project1

Si los OPs estan en otra ruta, usar rutas absolutas.

## 6) Canales obligatorios en constant1

Deben existir estos 9 nombres:
- seg_enable
- l_start
- l_end
- l_dir
- l_enable
- r_start
- r_end
- r_dir
- r_enable

Rangos:
- start/end: 0..299
- dir: 1 o -1
- enable: 0 o 1

Los scripts ya tienen fallback para Constant CHOP tipo name0/value0.

## 7) Topics MQTT de segmentos (chopexec3)

Publicados desde chopexec3:
- /casa/taller/lights/segments/enabled
- /casa/taller/lights/segments/left/start
- /casa/taller/lights/segments/left/end
- /casa/taller/lights/segments/left/dir
- /casa/taller/lights/segments/left/enabled
- /casa/taller/lights/segments/right/start
- /casa/taller/lights/segments/right/end
- /casa/taller/lights/segments/right/dir
- /casa/taller/lights/segments/right/enabled

## 7b) Topics MQTT de audio (chop_exec_audio_publish)

Publicados desde chop_exec_audio_publish hacia broker local:
- /casa/taller/audio/rms
- /casa/taller/audio/low
- /casa/taller/audio/mid
- /casa/taller/audio/high
- /casa/taller/audio/onset

## 8) Mapeo Launchpad vigente (chopexec2)

El script usa coordenadas XY (1..8) y convierte a notas via cuadrantes 4x4.

Validacion empirica usada:
- bottom-left local (1,4) = ch1n48
- bottom-right local (1,4) = ch1n80
- top-left local (1,4) = ch1n64
- top-right local (1,4) = ch1n96

Funciones principales por XY:
- y=8: global/select/snapshot
- y=7: mover start/end, dir, enable, full/center range
- y=6: step size y presets
- y=5: fx (center blast / spots)

## 9) Mapeo M32 vigente (chopexec1)

CC knobs:
- 14 master
- 15 reaction
- 16 speed
- 17 hue
- 18 sat
- 19 val
- 20 start
- 21 end

Notas (formato TouchDesigner: ch1n41, octava default del M32):
- 41 select left       (C)
- 43 select right      (D)
- 45 toggle edit both  (E)
- 46 toggle dir        (F)
- 48 toggle target enable (G)
- 50 toggle seg_enable (A)
- 52/53/55/57 fx       (B C D E)

## 10) Brokers MQTT

Broker local (audio/MIDI/segmentos, baja latencia):
- Host: IP de la Mac en red local (DHCP, puede cambiar)
- Puerto: 1883
- Sin autenticacion (allow_anonymous true)
- Verificar IP actual: `ipconfig getifaddr en0`
- Verificar servicio: `brew services list | grep mosquitto`
- Config: /opt/homebrew/etc/mosquitto/mosquitto.conf

Broker cloud (brain/EEG desde AYANAMI):
- Host: biomechanics-home.cloud.shiftr.io
- User: biomechanics-home / Pass: du8bKKeWl3mLh3pZ
- cloudEnabled = true (activo por defecto desde 2026-06-20)

Actualizar IP del broker local SIN recompilar el ESP32:
```
mosquitto_pub -h biomechanics-home.cloud.shiftr.io \
  -u biomechanics-home -P du8bKKeWl3mLh3pZ \
  -t /casa/taller/system/mqtt/local/host -m "192.168.100.XXX"

mosquitto_pub -h biomechanics-home.cloud.shiftr.io \
  -u biomechanics-home -P du8bKKeWl3mLh3pZ \
  -t /casa/taller/system/mqtt/apply -m "1"
```

## 11) Checklist de inicio de sesion (2 minutos)

1. Verificar IP de la Mac: `ipconfig getifaddr en0`
2. Verificar Mosquitto: `brew services list | grep mosquitto`
3. Conectar ESP32 por USB, abrir Serial Monitor (115200 baud)
4. ESP32 debe mostrar al boot:
   - `[NET] IP del ESP32: 192.168.100.XXX`
   - `Conectando Shiftr... OK`
   - `¡Broker local OK!`
5. Si broker local falla: actualizar IP via cloud (ver seccion 10)
6. Abrir TouchDesigner v1.8.toe
7. Confirmar que chop_exec_audio_publish tiene el script (no el template vacio)
8. Verificar que mqttclient_audio apunta a IP correcta de la Mac

## 12) Problemas que ya aparecieron y solucion

1. Error callback faltante en CHOP Execute:
- Causa: trigger activo sin funcion implementada.
- Solucion: dejar solo Value Change en On.

2. Error SyntaxError en chopexec3:
- Causa: indentacion incorrecta en try/except o en onValueChange.
- Solucion: usar archivo corregido chopexec3_segments_publisher.py.

3. Launchpad disparaba FX pero no cambiaba constant1:
- Causa: escritura a constant1 no robusta por formato de parametros.
- Solucion: fallback nameN/valueN ya agregado en chopexec1 y chopexec2.

4. ESP32 se quedaba estatico/no respondia (2026-06-20):
- Causa: reconexion MQTT bloqueante (while loop con delay en connect()).
  Si el broker caia, el loop entero se congelaba.
- Solucion: reconexion no-bloqueante con throttle 5s (local) y 3s (cloud).

5. Multiples .ino en misma carpeta — error de compilacion (2026-06-20):
- Causa: Arduino IDE concatena todos los .ino de una carpeta.
- Solucion: renombrar inactivos a .ino.bak. Carpeta renombrada para coincidir
  con el sketch activo (regla obligatoria de Arduino IDE).

6. IP del broker local cambia con DHCP (2026-06-20):
- Causa: IP hardcodeada en firmware, Mac obtiene IP distinta del router.
- Solucion: mecanismo de config remota via Shiftr (ver seccion 10).
  Asignar IP estatica a la Mac en el router es la solucion permanente.

7. cloudEnabled = false — ESP32 no recibia datos de AYANAMI (2026-06-20):
- Causa: flag desactivado por defecto, Shiftr nunca se conectaba.
- Solucion: cloudEnabled = true. Topics de config tambien suscritos en cloud
  para permitir actualizacion remota de IP sin recompilar.

8. chop_exec_audio_publish sin script en v1.8.toe (2026-06-20):
- Causa: DAT tenia solo el template vacio al migrar a v1.8.
- Solucion: script creado en chopexec_audio_publish.py. Pegar manualmente en el DAT.

## 13) Checklist de prueba rapida (60-90 segundos)

1. Launchpad:
- Presionar pad de fx (x=1,y=5): debe salir fx.
- Presionar toggle global (x=1,y=8): debe cambiar seg_enable en constant1.

2. M32:
- Mover knob 20/21: deben moverse start/end del target.
- Mover knob 14/15/16: deben publicarse master/reaction/speed.

3. Publicador segmentos:
- Cambiar cualquier canal en constant1 y ver salida en chopexec3 debug.
- Confirmar topics en mqttclient_audio.

4. Audio:
- Reproducir audio en la Mac, ver que null_features tiene valores > 0.
- Confirmar que chop_exec_audio_publish dispara (Value Change activo).

5. ESP32:
- Confirmar reaccion visual a start/end/dir/enable.
- Confirmar reaccion a audio (LEDs deben pulsar con la musica).

## 14) Ejemplos practicos live (uso real)

1. Apertura suave:
- seg_enable=1, l/r_enable=1, dir=1.
- K1 bajo, K6 medio-bajo.
- Segmentos medianos (125..175) y crecer progresivamente.

2. Build-up ritmico:
- Aumentar K2 reaction.
- Abrir end con step 10/25.
- Disparar center_blast en drops.

3. Contraste espacial:
- Seleccionar right y toggle dir para opuesto a left.
- Mantener misma longitud en ambos.

4. Respiro visual de seguridad:
- Reducir brillo (K6), bajar master (K1).
- Desactivar temporalmente una tira con l_enable/r_enable.

5. Cierre ritual:
- Activar edit_both.
- Cerrar start/end hacia rango central.
- Snapshot final para recall rapido.

## 15) Proximas mejoras recomendadas

1. IP estatica en la Mac:
- System Settings -> Network -> Wi-Fi -> Details -> TCP/IP -> Configure IP: Manually
- Elimina el problema de IP cambiante con DHCP.

2. Autocalibracion Launchpad:
- Aprender notas reales al pulsar pads guia, guardar mapa.

3. Feedback LED al Launchpad:
- Iluminar pads segun target, step, modo, estado enable.

4. Snapshots multiples:
- 1..8 con recall por fila dedicada.

5. Guardado persistente:
- Exportar estado actual a JSON para recuperar al reiniciar TD.

6. Modo performance bloqueado:
- Evitar ediciones criticas accidentales durante show.
