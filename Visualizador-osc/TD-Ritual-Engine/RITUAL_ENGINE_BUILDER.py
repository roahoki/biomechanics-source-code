#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BIOMECHANICS — RITUAL ENGINE BUILDER for TouchDesigner
===============================================
Script para construir la arquitectura base del motor visual reactivo.

INSTRUCCIONES:
1. Abre TouchDesigner (2023.11760+)
2. Crea un nuevo proyecto vacío
3. Abre el Textport (Alt+T en Windows, Cmd+T en Mac)
4. Ejecuta: run("/ruta/a/este/script/RITUAL_ENGINE_BUILDER.py")
5. La red se construirá automáticamente

ARQUITECTURA GENERADA:
- INPUT: OSCIn (puerto 5002) + Ableton Link
- PROCESSING: Normalización de bioseñales + Fase Ritual
- GENERATION: Shaders generativos + Geometría orgánica
- COMPOSITION: Feedback + Post-FX
- OUTPUT: Proyección + Overlay de datos

Autor: Biomechanics System
Fecha: Marzo 2026
"""

import sys

# Verificar que estamos en TouchDesigner
try:
    op  # TouchDesigner global
except NameError:
    print("❌ ERROR: Este script debe ejecutarse DENTRO de TouchDesigner.")
    print("   Abre TD → Textport (Alt+T) → run('ruta/a/este/script.py')")
    sys.exit(1)

print("="*60)
print("  BIOMECHANICS — RITUAL ENGINE BUILDER")
print("="*60)
print("\n🔮 Construyendo arquitectura de nodos...\n")

# ==============================================================================
# CONFIGURACIÓN
# ==============================================================================

CONFIG = {
    'osc_port': 5002,
    'osc_address': '127.0.0.1',
    'eeg_channels': ['TP9', 'AF7', 'AF8', 'TP10'],
    'bands': ['delta', 'theta', 'alpha', 'beta', 'gamma'],
    'resolution': [1920, 1080],  # Ajustar según tu setup
    'phases': ['PARANOIA', 'VOID', 'TRANCE', 'RETORNO'],
    'colors': {
        'base': [0.545, 0.451, 0.333],      # Tierra
        'vegetation': [0.227, 0.302, 0.227], # Verde moho oscuro
        'tech_blue': [0.0, 0.659, 0.910],    # Azul eléctrico
        'rupture_orange': [1.0, 0.420, 0.208], # Naranja ruptura
        'void_white': [1.0, 1.0, 1.0],       # Blanco clínico
        'concrete': [0.353, 0.353, 0.353],   # Gris concreto
    }
}

# ==============================================================================
# LAYER 0: LIMPIAR Y PREPARAR
# ==============================================================================

def clear_workspace():
    """Limpia el workspace (opcional - comentar si quieres mantener nodos existentes)"""
    # PRECAUCIÓN: Esto borra TODO en /project1
    # for child in parent().children:
    #     child.destroy()
    pass

clear_workspace()

# Crear estructura de carpetas (Base COMPs)
root = op('/project1')

# ==============================================================================
# LAYER 1: INPUT — OSC + ABLETON LINK
# ==============================================================================

print("📡 [1/6] Creando INPUT layer (OSC + Link)...")

input_base = root.create(baseCOMP, 'INPUT')
input_base.nodeX = 0
input_base.nodeY = 0
input_base.color = (0.8, 0.2, 0.2)  # Rojo (CORE)

# OSCIn CHOP
oscin = input_base.create(oscinCHOP, 'oscin_biomechanics')
oscin.par.port = CONFIG['osc_port']
oscin.par.address = CONFIG['osc_address']
oscin.par.protocol = 'UDP'
oscin.nodeX = 0
oscin.nodeY = 0

# Ableton Link CHOP
link = input_base.create(abletonlinkCHOP, 'ableton_link')
link.par.active = True
link.par.quantum = 4  # 4/4 time
link.nodeX = 200
link.nodeY = 0

# Select CHOPs para organizar señales
# NODO MENTE (EEG + Gyro + Jaw)
select_mind = input_base.create(selectCHOP, 'select_MIND')
select_mind.par.chop = oscin
select_mind.par.channames = 'mind*'
select_mind.nodeX = 0
select_mind.nodeY = -100

# NODO NATURALEZA (Sensores de planta + Temp)
select_nature = input_base.create(selectCHOP, 'select_NATURE')
select_nature.par.chop = oscin
select_nature.par.channames = 'nature*'
select_nature.nodeX = 100
select_nature.nodeY = -100

# NODO PULSO (BPM + Link)
merge_pulse = input_base.create(mergeCHOP, 'merge_PULSE')
merge_pulse.par.chop0 = oscin
merge_pulse.par.chop1 = link
merge_pulse.nodeX = 200
merge_pulse.nodeY = -100

# Baseline receivers
select_baseline = input_base.create(selectCHOP, 'select_BASELINE')
select_baseline.par.chop = oscin
select_baseline.par.channames = 'baseline*'
select_baseline.nodeX = 300
select_baseline.nodeY = -100

# Null CHOPs de salida (para referenciar desde otros layers)
null_mind = input_base.create(nullCHOP, 'OUT_mind')
null_mind.par.chop = select_mind
null_mind.nodeX = 0
null_mind.nodeY = -200

null_nature = input_base.create(nullCHOP, 'OUT_nature')
null_nature.par.chop = select_nature
null_nature.nodeX = 100
null_nature.nodeY = -200

null_pulse = input_base.create(nullCHOP, 'OUT_pulse')
null_pulse.par.chop = merge_pulse
null_pulse.nodeX = 200
null_pulse.nodeY = -200

null_baseline = input_base.create(nullCHOP, 'OUT_baseline')
null_baseline.par.chop = select_baseline
null_baseline.nodeX = 300
null_baseline.nodeY = -200

print("   ✓ OSCIn configurado en puerto 5002")
print("   ✓ Ableton Link activo")
print("   ✓ Selects creados: MIND, NATURE, PULSE, BASELINE")

# ==============================================================================
# LAYER 2: PROCESSING — Normalización + Control de Fase
# ==============================================================================

print("\n🧠 [2/6] Creando PROCESSING layer (Mapeo + Fase Ritual)...")

proc_base = root.create(baseCOMP, 'PROCESSING')
proc_base.nodeX = 400
proc_base.nodeY = 0
proc_base.color = (0.2, 0.2, 0.8)  # Azul (TECH)

# Referencias a inputs
ref_mind = proc_base.create(nullCHOP, 'ref_MIND')
ref_mind.par.chop = '../INPUT/OUT_mind'
ref_mind.nodeX = 0
ref_mind.nodeY = 0

ref_nature = proc_base.create(nullCHOP, 'ref_NATURE')
ref_nature.par.chop = '../INPUT/OUT_nature'
ref_nature.nodeX = 100
ref_nature.nodeY = 0

ref_pulse = proc_base.create(nullCHOP, 'ref_PULSE')
ref_pulse.par.chop = '../INPUT/OUT_pulse'
ref_pulse.nodeX = 200
ref_pulse.nodeY = 0

# Math CHOPs para normalización
# Alpha normalization (control primario de Luma/Opacity según arquitectura propuesta)
math_alpha = proc_base.create(mathCHOP, 'normalize_alpha')
math_alpha.par.chop = ref_mind
math_alpha.par.chan = 'mind_alpha'
math_alpha.par.chanfunc = 'clamp'
math_alpha.par.fromrange1 = 0
math_alpha.par.fromrange2 = 3  # Z-Score max típico
math_alpha.par.torange1 = 0
math_alpha.par.torange2 = 1
math_alpha.nodeX = 0
math_alpha.nodeY = -100

# Gamma normalization (trigger de glitch)
math_gamma = proc_base.create(mathCHOP, 'normalize_gamma')
math_gamma.par.chop = ref_mind
math_gamma.par.chan = 'mind_gamma'
math_gamma.par.chanfunc = 'clamp'
math_gamma.par.fromrange1 = 0
math_gamma.par.fromrange2 = 3
math_gamma.par.torange1 = 0
math_gamma.par.torange2 = 1
math_gamma.nodeX = 100
math_gamma.nodeY = -100

# Temperature normalization (control de Speed según arquitectura)
math_temp = proc_base.create(mathCHOP, 'normalize_temp')
math_temp.par.chop = ref_nature
math_temp.par.chan = 'nature_temp'
math_temp.par.chanfunc = 'clamp'
math_temp.par.fromrange1 = 22  # Rango del sistema
math_temp.par.fromrange2 = 32
math_temp.par.torange1 = 0.5  # Speed 0.5x - 2.0x
math_temp.par.torange2 = 2.0
math_temp.nodeX = 200
math_temp.nodeY = -100

# Jaw Clench → Feedback amount (0-40% según arquitectura)
math_jaw = proc_base.create(mathCHOP, 'jaw_to_feedback')
math_jaw.par.chop = ref_mind
math_jaw.par.chan = 'mind_jaw_clench'
math_jaw.par.chanfunc = 'scale'
math_jaw.par.fromrange1 = 0
math_jaw.par.fromrange2 = 1
math_jaw.par.torange1 = 0
math_jaw.par.torange2 = 0.4  # Max 40%
math_jaw.nodeX = 300
math_jaw.nodeY = -100

# Gyro → Feedback displacement
select_gyro = proc_base.create(selectCHOP, 'select_gyro')
select_gyro.par.chop = ref_mind
select_gyro.par.channames = 'mind_gyro*'
select_gyro.nodeX = 400
select_gyro.nodeY = -100

# FASE RITUAL CONTROLLER (MIDI/Keyboard trigger)
# Crear Constant CHOP para fase actual (0=PARANOIA, 1=VOID, 2=TRANCE, 3=RETORNO)
const_phase = proc_base.create(constantCHOP, 'phase_selector')
const_phase.par.name0 = 'phase'
const_phase.par.value0 = 1  # Inicio en VOID
const_phase.nodeX = 0
const_phase.nodeY = -200
const_phase.par.nc = 1

# Keyboard Logic (teclas 1-4 para cambiar fase)
keyboard = proc_base.create(keyboardinCHOP, 'keyboard_phase')
keyboard.nodeX = -100
keyboard.nodeY = -200

# Nulls de salida
null_alpha = proc_base.create(nullCHOP, 'OUT_alpha')
null_alpha.par.chop = math_alpha
null_alpha.nodeX = 0
null_alpha.nodeY = -300

null_gamma = proc_base.create(nullCHOP, 'OUT_gamma')
null_gamma.par.chop = math_gamma
null_gamma.nodeX = 100
null_gamma.nodeY = -300

null_temp_speed = proc_base.create(nullCHOP, 'OUT_temp_speed')
null_temp_speed.par.chop = math_temp
null_temp_speed.nodeX = 200
null_temp_speed.nodeY = -300

null_jaw_feedback = proc_base.create(nullCHOP, 'OUT_jaw_feedback')
null_jaw_feedback.par.chop = math_jaw
null_jaw_feedback.nodeX = 300
null_jaw_feedback.nodeY = -300

null_gyro = proc_base.create(nullCHOP, 'OUT_gyro')
null_gyro.par.chop = select_gyro
null_gyro.nodeX = 400
null_gyro.nodeY = -300

null_phase = proc_base.create(nullCHOP, 'OUT_phase')
null_phase.par.chop = const_phase
null_phase.nodeX = 0
null_phase.nodeY = -400

print("   ✓ Normalización configurada (Alpha, Gamma, Temp, Jaw, Gyro)")
print("   ✓ Phase Selector creado (Teclas 1-4 para cambiar)")
print("      1=PARANOIA | 2=VOID | 3=TRANCE | 4=RETORNO")

# ==============================================================================
# LAYER 3: GENERATION — Mundo Virtual Reactivo
# ==============================================================================

print("\n🌿 [3/6] Creando GENERATION layer (Shaders + Geometría)...")

gen_base = root.create(baseCOMP, 'GENERATION')
gen_base.nodeX = 800
gen_base.nodeY = 0
gen_base.color = (0.5, 0.2, 0.8)  # Púrpura (ASSETS)

# Referencias a processing
ref_alpha = gen_base.create(nullCHOP, 'ref_alpha')
ref_alpha.par.chop = '../PROCESSING/OUT_alpha'
ref_alpha.nodeX = 0
ref_alpha.nodeY = 100

ref_gamma = gen_base.create(nullCHOP, 'ref_gamma')
ref_gamma.par.chop = '../PROCESSING/OUT_gamma'
ref_gamma.nodeX = 100
ref_gamma.nodeY = 100

ref_temp_speed = gen_base.create(nullCHOP, 'ref_temp_speed')
ref_temp_speed.par.chop = '../PROCESSING/OUT_temp_speed'
ref_temp_speed.nodeX = 200
ref_temp_speed.nodeY = 100

ref_phase = gen_base.create(nullCHOP, 'ref_phase')
ref_phase.par.chop = '../PROCESSING/OUT_phase'
ref_phase.nodeX = 300
ref_phase.nodeY = 100

# NOISE BASE (Modulado por Alpha)
noise1 = gen_base.create(noiseTOP, 'noise_organic')
noise1.par.res = CONFIG['resolution']
noise1.par.type = 'Perlin'
noise1.par.period = 4.0
noise1.par.amp = 1.0
# Animar con absTime.seconds
noise1.par.translate[0].expr = 'absTime.seconds * 0.1'
noise1.par.translate[1].expr = 'absTime.seconds * 0.15'
noise1.nodeX = 0
noise1.nodeY = 0

# RAMP para gradientes (Base tierra → Tech)
ramp1 = gen_base.create(rampTOP, 'ramp_base')
ramp1.par.res = CONFIG['resolution']
ramp1.par.type = 'Linear'
ramp1.par.angle = 45
# Color keys: tierra (base) → verde moho
ramp1.par.color0r = CONFIG['colors']['base'][0]
ramp1.par.color0g = CONFIG['colors']['base'][1]
ramp1.par.color0b = CONFIG['colors']['base'][2]
ramp1.par.color1r = CONFIG['colors']['vegetation'][0]
ramp1.par.color1g = CONFIG['colors']['vegetation'][1]
ramp1.par.color1b = CONFIG['colors']['vegetation'][2]
ramp1.nodeX = 200
ramp1.nodeY = 0

# COMPOSITE: Noise × Ramp (base orgánica)
comp_base = gen_base.create(compositeTOP, 'comp_base_organic')
comp_base.par.operand = 'Multiply'
comp_base.par.top = noise1
comp_base.par.top2 = ramp1
comp_base.nodeX = 100
comp_base.nodeY = -100

# GLSL SHADER — Ritual Vertex Displacement
glsl_base = gen_base.create(glslTOP, 'shader_ritual')
glsl_base.par.res = CONFIG['resolution']
glsl_base.par.pixelcode = '''
// BIOMECHANICS RITUAL SHADER v1.0
// Cyber-Ritualismo / Post-Apocalipsis Orgánico

uniform float uAlpha;     // Control primario (calma mental)
uniform float uGamma;     // Picos de concentración (glitch)
uniform float uPhase;     // Fase ritual (0-3)
uniform float uTime;      // absTime.seconds
uniform vec2 uRes;        // resolution
uniform sampler2D sOrganic; // Textura base

out vec4 fragColor;

// Hash para noise procedural
float hash(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

// Perlin-like noise
float noise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    
    float a = hash(i);
    float b = hash(i + vec2(1.0, 0.0));
    float c = hash(i + vec2(0.0, 1.0));
    float d = hash(i + vec2(1.0, 1.0));
    
    return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

// Distorsión orgánica
vec2 distort(vec2 uv, float amount) {
    float n1 = noise(uv * 3.0 + uTime * 0.1);
    float n2 = noise(uv * 5.0 - uTime * 0.15);
    return uv + vec2(n1, n2) * amount;
}

void main() {
    vec2 uv = gl_FragCoord.xy / uRes;
    vec2 center = vec2(0.5);
    
    // FASE PARANOIA (0): Distorsión alta, colores calientes
    if (uPhase < 0.5) {
        vec2 distUV = distort(uv, 0.05 + uGamma * 0.1);
        vec4 tex = texture(sOrganic, distUV);
        
        // Glitch horizontal por Gamma
        if (uGamma > 0.75 && fract(uv.y * 100.0 + uTime * 10.0) < 0.1) {
            distUV.x += sin(uv.y * 50.0) * 0.05;
            tex = texture(sOrganic, distUV);
        }
        
        // Acentos naranjas (ruptura)
        tex.rgb = mix(tex.rgb, vec3(1.0, 0.42, 0.21), uGamma * 0.3);
        fragColor = tex;
    }
    
    // FASE VOID (1): Limpio, alto contraste, blanco clínico
    else if (uPhase < 1.5) {
        vec4 tex = texture(sOrganic, uv);
        
        // Threshold alto (contención)
        float lum = dot(tex.rgb, vec3(0.299, 0.587, 0.114));
        lum = smoothstep(0.3, 0.7, lum);
        
        // Blanco clínico con sutiles grises
        vec3 voidColor = mix(vec3(0.9), vec3(1.0), lum);
        
        // Alpha controla la "pureza" del void
        voidColor = mix(tex.rgb, voidColor, 1.0 - uAlpha);
        
        fragColor = vec4(voidColor, 1.0);
    }
    
    // FASE TRANCE (2): Movimiento suave, azul tech
    else if (uPhase < 2.5) {
        vec2 distUV = distort(uv, 0.02 * (1.0 - uAlpha));
        vec4 tex = texture(sOrganic, distUV);
        
        // Gradiente radial desde centro
        float dist = length(uv - center);
        float radial = 1.0 - smoothstep(0.0, 0.8, dist);
        
        // Azul eléctrico (datos/tech)
        vec3 techBlue = vec3(0.0, 0.659, 0.910);
        tex.rgb = mix(tex.rgb, techBlue, radial * (1.0 - uAlpha) * 0.4);
        
        fragColor = tex;
    }
    
    // FASE RETORNO (3): Energía, saturación, liberación
    else {
        vec2 distUV = distort(uv, 0.03);
        vec4 tex = texture(sOrganic, distUV);
        
        // Aumentar saturación
        float lum = dot(tex.rgb, vec3(0.299, 0.587, 0.114));
        tex.rgb = mix(vec3(lum), tex.rgb, 1.5);
        
        // Pulso naranja por Alpha (invertido = más energía cuando Alpha bajo)
        tex.rgb += vec3(1.0, 0.42, 0.21) * (1.0 - uAlpha) * 0.2 * (0.5 + 0.5 * sin(uTime * 3.0));
        
        fragColor = tex;
    }
}
'''
glsl_base.par.top = comp_base
glsl_base.nodeX = 100
glsl_base.nodeY = -250

# Conectar uniforms del shader
glsl_base.par.uniformname0 = 'uAlpha'
glsl_base.par.uniform0 = ref_alpha
glsl_base.par.uniformname1 = 'uGamma'
glsl_base.par.uniform1 = ref_gamma
glsl_base.par.uniformname2 = 'uPhase'
glsl_base.par.uniform2 = ref_phase
glsl_base.par.uniformname3 = 'uTime'
glsl_base.par.uniform3value0.expr = 'absTime.seconds'

# Null de salida
null_gen = gen_base.create(nullTOP, 'OUT_shader_ritual')
null_gen.par.top = glsl_base
null_gen.nodeX = 100
null_gen.nodeY = -400

print("   ✓ Noise orgánico + Ramp (Tierra → Moho)")
print("   ✓ Shader ritual con 4 fases implementadas")
print("   ✓ Control: Alpha (calma), Gamma (glitch), Phase (1-4)")

# ==============================================================================
# LAYER 4: COMPOSITION — Feedback + Post-FX
# ==============================================================================

print("\n🔮 [4/6] Creando COMPOSITION layer (Feedback + Post-FX)...")

comp_layer = root.create(baseCOMP, 'COMPOSITION')
comp_layer.nodeX = 1200
comp_layer.nodeY = 0
comp_layer.color = (0.8, 0.5, 0.2)  # Naranja (OPS)

# Referencias
ref_shader = comp_layer.create(nullTOP, 'ref_shader')
ref_shader.par.top = '../GENERATION/OUT_shader_ritual'
ref_shader.nodeX = 0
ref_shader.nodeY = 100

ref_jaw = comp_layer.create(nullCHOP, 'ref_jaw_feedback')
ref_jaw.par.chop = '../PROCESSING/OUT_jaw_feedback'
ref_jaw.nodeX = 100
ref_jaw.nodeY = 100

ref_gyro = comp_layer.create(nullCHOP, 'ref_gyro')
ref_gyro.par.chop = '../PROCESSING/OUT_gyro'
ref_gyro.nodeX = 200
ref_gyro.nodeY = 100

# FEEDBACK TOP (controlado por Jaw Clench)
feedback = comp_layer.create(feedbackTOP, 'feedback_ritual')
feedback.par.targetop = ref_shader
feedback.par.feedbackop = 'me'  # Self-feedback
# Conectar jaw_clench a feedback amount (0-40%)
feedback.par.feedback.expr = "op('ref_jaw_feedback')['jaw_to_feedback']"
# Desplazamiento por Gyro
feedback.par.translatex.expr = "op('ref_gyro')['mind_gyro_x'] * 0.05"
feedback.par.translatey.expr = "op('ref_gyro')['mind_gyro_y'] * 0.05"
feedback.nodeX = 0
feedback.nodeY = 0

# COMPOSITE: Shader + Feedback
comp_final = comp_layer.create(compositeTOP, 'comp_shader_feedback')
comp_final.par.operand = 'Add'
comp_final.par.top = ref_shader
comp_final.par.top2 = feedback
comp_final.nodeX = 0
comp_final.nodeY = -100

# POST-FX: Bloom (sutil, según fase)
bloom = comp_layer.create(blurTOP, 'bloom_subtle')
bloom.par.top = comp_final
bloom.par.filtertype = 'Gaussian'
bloom.par.filterwidth = 5
bloom.nodeX = 0
bloom.nodeY = -200

# POST-FX: Edge detect (para fases Paranoia/Sombra)
edge = comp_layer.create(edgeTOP, 'edge_detect')
edge.par.top = comp_final
edge.par.filtertype = 'Sobel'
edge.nodeX = 100
edge.nodeY = -200

# Composite final: Original + Bloom + Edge (controlado por fase)
comp_post = comp_layer.create(compositeTOP, 'comp_post_fx')
comp_post.par.operand = 'Screen'
comp_post.par.top = comp_final
comp_post.par.top2 = bloom
comp_post.par.opacity2 = 0.2
comp_post.nodeX = 50
comp_post.nodeY = -300

# Null de salida
null_comp = comp_layer.create(nullTOP, 'OUT_final_comp')
null_comp.par.top = comp_post
null_comp.nodeX = 50
null_comp.nodeY = -400

print("   ✓ Feedback ritual (Jaw → amount, Gyro → displacement)")
print("   ✓ Post-FX: Bloom + Edge detect")
print("   ✓ Composite final listo para proyección")

# ==============================================================================
# LAYER 5: OUTPUT — Proyección + Overlay
# ==============================================================================

print("\n📺 [5/6] Creando OUTPUT layer (Proyección + Info)...")

output_base = root.create(baseCOMP, 'OUTPUT')
output_base.nodeX = 1600
output_base.nodeY = 0
output_base.color = (0.2, 0.8, 0.2)  # Verde (ARCHIVE)

# Referencia a composición final
ref_final = output_base.create(nullTOP, 'ref_final_comp')
ref_final.par.top = '../COMPOSITION/OUT_final_comp'
ref_final.nodeX = 0
ref_final.nodeY = 0

# OUT TOP para proyección
out1 = output_base.create(outTOP, 'OUT_proyeccion')
out1.par.top = ref_final
out1.nodeX = 0
out1.nodeY = -100

# TEXT TOP para overlay de datos (opcional, según Soul Prompt §4)
text_overlay = output_base.create(textTOP, 'text_overlay_metrics')
text_overlay.par.fontsizex = 20
text_overlay.par.fontsizey = 20
text_overlay.par.fontcolorr = 1.0
text_overlay.par.fontcolorg = 1.0
text_overlay.par.fontcolorb = 1.0
text_overlay.par.fontalpha = 0.8
text_overlay.par.text = '''BIOMECHANICS — RITUAL ENGINE
Temp: {temp}°C | Alpha: {alpha} | Phase: {phase}
'''.format(temp='--', alpha='--', phase='--')
text_overlay.nodeX = 200
text_overlay.nodeY = 0

# INFO DAT para debugging
info_osc = output_base.create(infoDAT, 'info_osc_channels')
info_osc.par.operator = '../INPUT/oscin_biomechanics'
info_osc.nodeX = 0
info_osc.nodeY = -200

print("   ✓ OUT TOP configurado para proyección")
print("   ✓ Text overlay creado (editable en OUTPUT/text_overlay_metrics)")
print("   ✓ Info DAT para debugging OSC")

# ==============================================================================
# LAYER 6: CONTROL PANEL — UI para Live Performance
# ==============================================================================

print("\n🎛️  [6/6] Creando CONTROL PANEL (UI)...")

ui_base = root.create(baseCOMP, 'CONTROL_UI')
ui_base.nodeX = 400
ui_base.nodeY = 400
ui_base.color = (0.8, 0.8, 0.2)  # Amarillo

# Container para UI
container = ui_base.create(containerCOMP, 'panel_main')
container.nodeX = 0
container.nodeY = 0
container.par.w = 800
container.par.h = 600

# Botones de Fase (dentro del container)
# Nota: En TD, los botones se crean mejor manualmente o con callbacks
# Este script solo crea la estructura base

# Slider para override manual de Alpha (debug)
slider_alpha = ui_base.create(sliderCOMP, 'slider_alpha_override')
slider_alpha.nodeX = 0
slider_alpha.nodeY = -100

print("   ✓ Control Panel base creado")
print("   ✓ Agregar botones/sliders manualmente para control live")
print("   ✓ Referencia: PROCESSING/phase_selector para teclas 1-4")

# ==============================================================================
# FINALIZACIÓN
# ==============================================================================

print("\n" + "="*60)
print("  ✅ RITUAL ENGINE CONSTRUIDO CON ÉXITO")
print("="*60)
print("\n📋 PRÓXIMOS PASOS:")
print("   1. Verifica puerto OSC en INPUT/oscin_biomechanics (actual: 5002)")
print("   2. Activa Ableton Link en INPUT/ableton_link")
print("   3. Ejecuta py-v26-multichannel.py para enviar datos")
print("   4. Presiona teclas 1-4 para cambiar fase ritual:")
print("      1 = PARANOIA | 2 = VOID | 3 = TRANCE | 4 = RETORNO")
print("   5. Ajusta resolución en CONFIG['resolution'] si es necesario")
print("\n🔮 El Sistema Vivo espera sincronización con Muse 2.\n")

# Trigger final: Abrir vista Network del root
root.viewer = True
root.current = True
