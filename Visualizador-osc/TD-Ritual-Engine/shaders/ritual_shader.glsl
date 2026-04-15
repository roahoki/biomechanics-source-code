// ===============================================
// BIOMECHANICS — RITUAL SHADER v1.0
// ===============================================
// Cyber-Ritualismo / Post-Apocalipsis Orgánico
// 
// UNIFORMS (conectar desde CHOPs en TD):
// - uAlpha: Control primario (calma mental, 0-1)
// - uGamma: Picos de concentración (glitch trigger, 0-1)
// - uPhase: Fase ritual (0=Paranoia, 1=Void, 2=Trance, 3=Retorno)
// - uTime: absTime.seconds
// - uRes: resolution
// - sOrganic: Textura base (Noise × Ramp)
// ===============================================

uniform float uAlpha;
uniform float uGamma;
uniform float uPhase;
uniform float uTime;
uniform vec2 uRes;
uniform sampler2D sOrganic;

out vec4 fragColor;

// ===============================================
// UTILIDADES
// ===============================================

// Hash functions para noise procedural
float hash(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float hash13(vec3 p3) {
    p3 = fract(p3 * 0.1031);
    p3 += dot(p3, p3.zyx + 31.32);
    return fract((p3.x + p3.y) * p3.z);
}

// Perlin-like noise 2D
float noise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);  // Smoothstep
    
    float a = hash(i);
    float b = hash(i + vec2(1.0, 0.0));
    float c = hash(i + vec2(0.0, 1.0));
    float d = hash(i + vec2(1.0, 1.0));
    
    return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

// FBM (Fractional Brownian Motion) para textura orgánica
float fbm(vec2 p) {
    float value = 0.0;
    float amplitude = 0.5;
    float frequency = 1.0;
    
    for (int i = 0; i < 5; i++) {
        value += amplitude * noise(p * frequency);
        frequency *= 2.0;
        amplitude *= 0.5;
    }
    
    return value;
}

// Distorsión orgánica (raíces, cables)
vec2 distort(vec2 uv, float amount) {
    float n1 = noise(uv * 3.0 + uTime * 0.1);
    float n2 = noise(uv * 5.0 - uTime * 0.15);
    return uv + vec2(n1, n2) * amount;
}

// Distorsión por Voronoi (células orgánicas)
vec2 voronoiDistort(vec2 uv, float scale, float amount) {
    vec2 i = floor(uv * scale);
    vec2 f = fract(uv * scale);
    
    float minDist = 1.0;
    vec2 minPoint;
    
    for (int y = -1; y <= 1; y++) {
        for (int x = -1; x <= 1; x++) {
            vec2 neighbor = vec2(float(x), float(y));
            vec2 point = hash(i + neighbor) * vec2(1.0);
            point = 0.5 + 0.5 * sin(uTime * 0.5 + 6.2831 * point);
            vec2 diff = neighbor + point - f;
            float dist = length(diff);
            
            if (dist < minDist) {
                minDist = dist;
                minPoint = diff;
            }
        }
    }
    
    return minPoint * amount;
}

// Glitch horizontal (scan lines)
vec2 glitchScanline(vec2 uv, float intensity) {
    float line = floor(uv.y * 100.0 + uTime * 10.0);
    float glitchAmount = hash(vec2(line, floor(uTime * 5.0))) * intensity;
    
    if (fract(uv.y * 100.0 + uTime * 10.0) < 0.1) {
        uv.x += sin(line * 50.0) * glitchAmount;
    }
    
    return uv;
}

// Chromatic aberration
vec3 chromaticAberration(sampler2D tex, vec2 uv, float amount) {
    vec2 offset = vec2(amount, 0.0);
    float r = texture(tex, uv - offset).r;
    float g = texture(tex, uv).g;
    float b = texture(tex, uv + offset).b;
    return vec3(r, g, b);
}

// ===============================================
// PALETA BIOMECHANICS (Soul Prompt §2)
// ===============================================

const vec3 COLOR_BASE = vec3(0.545, 0.451, 0.333);        // Tierra
const vec3 COLOR_VEGETATION = vec3(0.227, 0.302, 0.227);  // Verde moho oscuro
const vec3 COLOR_TECH_BLUE = vec3(0.0, 0.659, 0.910);     // Azul eléctrico
const vec3 COLOR_RUPTURE_ORANGE = vec3(1.0, 0.420, 0.208); // Naranja ruptura
const vec3 COLOR_VOID_WHITE = vec3(1.0, 1.0, 1.0);        // Blanco clínico
const vec3 COLOR_CONCRETE = vec3(0.353, 0.353, 0.353);    // Gris concreto
const vec3 COLOR_FLESH = vec3(0.8, 0.6, 0.55);            // Rosa visceral (usar con parsimonia)

// ===============================================
// FASES DEL RITUAL
// ===============================================

// FASE 0: PARANOIA — Ataque a la mente
vec4 phaseParanoia(vec2 uv, vec4 baseColor) {
    // Distorsión alta, aumenta con Gamma
    float distAmount = 0.05 + uGamma * 0.15;
    vec2 distUV = distort(uv, distAmount);
    
    // Glitch horizontal cuando Gamma > 0.75
    if (uGamma > 0.75) {
        distUV = glitchScanline(distUV, uGamma * 0.1);
    }
    
    // Chromatic aberration
    vec3 chromaColor = chromaticAberration(sOrganic, distUV, uGamma * 0.01);
    vec4 tex = vec4(chromaColor, 1.0);
    
    // Ruido adicional (interferencia)
    float noiseVal = fbm(uv * 10.0 + uTime) * 0.3;
    tex.rgb += vec3(noiseVal);
    
    // Acentos naranjas (ruptura) cuando Gamma alto
    tex.rgb = mix(tex.rgb, COLOR_RUPTURE_ORANGE, uGamma * 0.4);
    
    // Vignette agresivo
    float vignette = length(uv - 0.5);
    vignette = 1.0 - smoothstep(0.3, 0.8, vignette);
    tex.rgb *= 0.5 + 0.5 * vignette;
    
    return tex;
}

// FASE 1: VOID — Desconexión clínica
vec4 phaseVoid(vec2 uv, vec4 baseColor) {
    vec4 tex = texture(sOrganic, uv);
    
    // Threshold alto (contención)
    float lum = dot(tex.rgb, vec3(0.299, 0.587, 0.114));
    lum = smoothstep(0.3, 0.7, lum);
    
    // Blanco clínico con sutiles grises
    vec3 voidColor = mix(vec3(0.85), COLOR_VOID_WHITE, lum);
    
    // Grid sutil (estructura clínica)
    float gridX = step(0.98, fract(uv.x * 20.0));
    float gridY = step(0.98, fract(uv.y * 20.0));
    float grid = max(gridX, gridY) * 0.1;
    voidColor += vec3(grid);
    
    // Alpha controla la "pureza" del void
    // Alpha alto (calma) → más limpio
    voidColor = mix(tex.rgb * 0.3, voidColor, 0.7 + uAlpha * 0.3);
    
    // Eliminar colores cálidos (esterilizar)
    voidColor = mix(voidColor, vec3(dot(voidColor, vec3(0.333))), 0.5);
    
    return vec4(voidColor, 1.0);
}

// FASE 2: TRANCE — Gestión mental, hipnosis
vec4 phaseTrance(vec2 uv, vec4 baseColor) {
    // Distorsión suave, menos cuando Alpha alto (calma)
    vec2 distUV = distort(uv, 0.02 * (1.0 - uAlpha));
    
    // Voronoi para células orgánicas
    vec2 voronoiOffset = voronoiDistort(uv, 5.0, 0.01);
    distUV += voronoiOffset;
    
    vec4 tex = texture(sOrganic, distUV);
    
    // Gradiente radial desde centro (foco hipnótico)
    vec2 center = vec2(0.5);
    float dist = length(uv - center);
    float radial = 1.0 - smoothstep(0.0, 0.8, dist);
    
    // Azul eléctrico (datos/tech) emanando del centro
    vec3 techBlue = COLOR_TECH_BLUE;
    tex.rgb = mix(tex.rgb, techBlue, radial * (1.0 - uAlpha) * 0.5);
    
    // Pulso suave desde el centro (breathing)
    float pulse = 0.5 + 0.5 * sin(uTime * 2.0);
    tex.rgb += techBlue * radial * pulse * 0.2;
    
    // Desaturar ligeramente (contención)
    float lum = dot(tex.rgb, vec3(0.299, 0.587, 0.114));
    tex.rgb = mix(tex.rgb, vec3(lum), 0.2);
    
    return tex;
}

// FASE 3: RETORNO — Baile, liberación, gratitud
vec4 phaseRetorno(vec2 uv, vec4 baseColor) {
    vec2 distUV = distort(uv, 0.03);
    vec4 tex = texture(sOrganic, distUV);
    
    // Aumentar saturación (liberación de energía)
    float lum = dot(tex.rgb, vec3(0.299, 0.587, 0.114));
    tex.rgb = mix(vec3(lum), tex.rgb, 1.8);
    
    // Pulso naranja rítmico (Alpha invertido = más energía cuando bajo)
    float pulse = 0.5 + 0.5 * sin(uTime * 4.0);  // Rápido
    vec3 orangePulse = COLOR_RUPTURE_ORANGE * (1.0 - uAlpha) * 0.3 * pulse;
    tex.rgb += orangePulse;
    
    // Ondas concéntricas desde el centro (liberación expandiéndose)
    vec2 center = vec2(0.5);
    float dist = length(uv - center);
    float wave = sin(dist * 20.0 - uTime * 5.0) * 0.5 + 0.5;
    tex.rgb += wave * COLOR_RUPTURE_ORANGE * 0.1;
    
    // Brillo general (plenitud)
    tex.rgb *= 1.2;
    
    return tex;
}

// ===============================================
// MAIN
// ===============================================

void main() {
    vec2 uv = gl_FragCoord.xy / uRes;
    
    // Obtener textura base
    vec4 baseColor = texture(sOrganic, uv);
    
    // Routing de fases (con interpolación suave entre fases)
    vec4 finalColor;
    
    // PARANOIA (0.0 - 0.5)
    if (uPhase < 0.5) {
        finalColor = phaseParanoia(uv, baseColor);
    }
    // VOID (0.5 - 1.5)
    else if (uPhase < 1.5) {
        finalColor = phaseVoid(uv, baseColor);
    }
    // TRANCE (1.5 - 2.5)
    else if (uPhase < 2.5) {
        finalColor = phaseTrance(uv, baseColor);
    }
    // RETORNO (2.5+)
    else {
        finalColor = phaseRetorno(uv, baseColor);
    }
    
    // Output
    fragColor = finalColor;
}
