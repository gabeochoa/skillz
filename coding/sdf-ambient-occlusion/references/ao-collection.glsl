// ao-collection.glsl — 9 SDF ambient-occlusion routines + 1 bonus.
// Transcribed from Yusef28, "9 Ways to Make Ambient Occlusion
// (to darken all your crevasses)"
// https://www.youtube.com/watch?v=OZdgFDEg-Zs  (2026-11-22)
//
// Conventions of the video's test rig:
//   map(vec3) returns vec2(distance, material) — .x is the SDF distance.
//   p = surface hit point, n = surface normal. Return value is an AO
//   multiplier: 1.0 = unoccluded, 0.0 = fully occluded.
// If your map() returns float, drop every `.x`.
// All distance constants are in the demo scene's world units — rescale.

// ---------------------------------------------------------------------
// 1. SINGLE — YX, "experimental AO" shader. 1 map() call.
//    One probe at aoMaxDist; normalize clearance by that distance,
//    curve it with pow, remap into [0.5, 1.0] (never fully black).
float experimentalAO_YX(vec3 p, vec3 n){
    float aoMaxDist = 0.5;
    float aoDist = map(p+n*aoMaxDist).x;
        aoDist = max(0.,aoDist);
    return pow(aoDist/aoMaxDist, .7)*.5+.5;
}

// ---------------------------------------------------------------------
// 2. REGULAR — Geoff, "Hall of CG and AO". 25 map() calls.
//    Fixed 0.1 steps; each shortfall weighted by 1/pow(2,k)
//    (inverse-exponential attenuation in the step index).
float AO_GEOFF(vec3 ro, vec3 n){
    int AO_SAMPLES = 25;
    float AO_STRENGTH = 3.0;
    float k = 1.;
    float d = 0.0;
    float occ = 0.0;
    for(int i = 0; i < AO_SAMPLES; i++){
        d = map(ro + 0.1 * k * n).x;
        occ += 1.0 / pow(2.0, k) * (k * 0.1 - d);
        k += 1.0;
    }
    return 1.0 - clamp(AO_STRENGTH * occ, 0.0, 1.0);
}

// ---------------------------------------------------------------------
// 3. REGULAR — GLtracy, "Dodecahedron". 5 map() calls.
//    The minimal regular stepper: fixed step, attenuation halves
//    per sample, sum scaled by ao_scale.
float AO_GLTRACY( vec3 v, vec3 n ) {
    const int   ao_iterations = 5;
    const float ao_step = 0.2;
    const float ao_scale = 1.46;

    float sum = 0.0;
    float att = 1.0;
    float len = ao_step;
    for ( int i = 0; i < ao_iterations; i++ ) {
        sum += ( len - map( v + n * len ).x ) * att;
        len += ao_step;
        att *= 0.5;
    }

    return max( 1.0 - sum * ao_scale, 0.0 );
}

// ---------------------------------------------------------------------
// 4. SINGLE — Deanthecoder, "Ocean Treasure". 1 map() call.
//    The one-liner: shortfall at 0.5, inverted, smoothstepped.
//    Soft / "fluffy" result.
float AO_DEANTHECODER(vec3 p, vec3 n) {
    const float dist = 0.5;
    return smoothstep(0.0, 1.0, 1.0 - (dist - map(p + n * dist).x));
}

// ---------------------------------------------------------------------
// 5. VARIABLE — Shane. 5 map() calls. THE DEFAULT.
//    Step grows with loop index (hr from ~0.135 to ~0.635),
//    attenuation sca starts at 1.1 and decays x0.7 per sample.
float AO_SHANE(vec3 p, vec3 n){
    float sca = 1.1, occ = 0.0;
    for( int i=0; i<5; i++ ){

        float hr = 0.01 + float(i+1)*0.5/4.0;
        float dd = map(n * hr + p).x;
        occ += (hr - dd)*sca;
        sca *= 0.7;
    }
    return clamp( 1.0 - occ, 0.0, 1.0 );
}

// ---------------------------------------------------------------------
// 6. VARIABLE — IQ (Inigo Quilez), as used/tweaked in a Shane shader.
//    5 map() calls. Steps at i/AO_SAMPLES of unit distance
//    (0.2, 0.4, 0.6, 0.8, 1.0), weight halves per sample.
//    Slightly subtler than #5.
float AO_IQ(vec3 p, vec3 n){

    float AO_SAMPLES = 5.0;
    float r = 0.0, w = 1.0, d;

    for (float i=1.0; i<AO_SAMPLES+1.1; i++){
        d = i/AO_SAMPLES;
        r += w*(d - map(p + n*d).x);
        w *= 0.5;
    }

    return 1.0-clamp(r,0.0,1.0);
}

// ---------------------------------------------------------------------
// 7. SINGLE — Evvvvil. 1 map() call. The simplest of all:
//    the raw SDF clearance 0.7 along the normal, clamped to [0,1],
//    used directly as AO. No subtraction, no pow, nothing.
//    Harsh, stylized; better on organic forms than box/plane.
float AO_EVVVVIL(vec3 p, vec3 n){
    return clamp(map(p+n*.7).x,0.,1.);
}

// ---------------------------------------------------------------------
// 8. SINGLE x3, MULTIPLIED — Jeyko. 3 map() calls.
//    Each sample's direction mixes the normal toward a sun direction
//    (straight up here); clearance is normalized by the probe
//    distance a. The three samples MULTIPLY (not sum), then the
//    result is mixed 20% back toward 1.0. Organic, "mossy" look.
//    NOTE: the #define captures p, n, sunDir from enclosing scope.
float AO_JEYKO(vec3 p, vec3 n){
    vec3 sunDir = vec3(0.,1.,0.);
    #define ao(a,b) clamp(map(p + normalize((mix(n, sunDir,b)))*a).x/a,0., 1.)
    return mix(ao(.25,0.5)*ao(1.2,0.5)*ao(.8,0.1),1.,0.2);
}

// ---------------------------------------------------------------------
// 9. ACCUMULATION — XT95, hemispherical SDF AO. `iter` map() calls.
//    Path-tracing style: shoot probes in hashed hemisphere directions
//    at hashed distances, accumulate shortfall normalized by maxDist,
//    average at the end. Smoothest result; watch for flicker.
//    Verbatim from the video EXCEPT the two helpers below, which the
//    video never shows — marked stand-ins, not XT95's originals.

// [STAND-IN — not shown in video] conventional sin hash -> [0,1]
float hash(float n){ return fract(sin(n)*43758.5453123); }

// [STAND-IN — not shown in video] hashed direction in the hemisphere
// around n, seeded by l. Any stable random-unit-vector-then-flip
// does the job; swap in XT95's original for pixel-exactness.
vec3 randomHemisphereDir(vec3 n, float l){
    vec3 v = normalize(vec3(hash(l*1.1), hash(l*2.3), hash(l*3.7))*2.0 - 1.0);
    return v * sign(dot(v, n));
}

float AO_XT95( in vec3 p, in vec3 n, in float maxDist, in float falloff, in float iter)
{
    int nbIte = int(iter);
    float nbIteInv = 1./float(nbIte);
    float rad = 1.-nbIteInv; //Hemispherical factor (self occlusion correction)

    float ao = 0.0;

    for( int i=0; i<nbIte; i++ )
    {
        float l = hash(float(i))*maxDist;
        vec3 rd = normalize(n+randomHemisphereDir(n, l )*rad)*l; // mix direction with the normal
                                                                 // for self occlusion problems!
        ao += (l - max(map( p + rd ).x,0.)) / maxDist * falloff;
    }

    return clamp( 1.-ao*nbIteInv, 0., 1.);
}

// ---------------------------------------------------------------------
// BONUS. VARIABLE + SCRAMBLED DIRECTION — Shane (calcAO).
//    <=8 map() calls with early-out. Variable step h, but the sample
//    direction is scrambled per step via sin(h*31.31 + vec3(0,2,4))
//    and flipped back into the normal's hemisphere — an cheap
//    approximation of #9's directional spread inside a normal-stepper.
//    (`time` param is in the original signature, unused in the body.)
float calcAO( in vec3 pos, in vec3 nor, in float time )
{
    float occ = 0.0;
    float sca = 1.0;
    for( int i=0; i<8; i++ )
    {
        float h = 0.005 + 0.2*float(i)/8.0;
        vec3 dir = normalize( nor + 0.85*sin(h*31.31+vec3(0,2,4)));
        dir *= sign(dot(dir,nor));
        float d = map( pos+h*dir ).x;
        occ += max(h-d,0.0)*sca;
        sca *= 0.75;
        if( occ>1.0/1.5 ) break;
    }
    return clamp( 1.0 - 1.5*occ, 0.0, 1.0 );
}
