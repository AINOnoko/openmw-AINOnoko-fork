#ifndef LIB_LIGHT_GI
#define LIB_LIGHT_GI

// GI-lite: cheap global illumination approximation applied to the sun's ambient term.
//  - Hemispherical ambient: surfaces facing the sky get more ambient light than surfaces facing the ground.
//  - Shadowed ambient: ambient light is reduced in shadowed areas, approximating light that never reaches
//    occluded surfaces through bounces.
// Both strengths are 0 when the feature is disabled, which makes these functions no-ops.

uniform vec3 giUp; // world up (+Z) in view space
uniform float giHemisphereStrength; // [0, 1]
uniform float giShadowStrength; // [0, 1]

// Returns a multiplier with an average of 1.0 over the sphere of normals, so overall brightness is preserved.
// viewNormal must be unit length. All callers pass a normal from normalize() or normalToView(), which normalizes.
float giHemisphereFactor(vec3 viewNormal) {
    float sky = dot(viewNormal, giUp) * 0.5 + 0.5; // 0 = facing down, 1 = facing up
    return mix(1.0 - giHemisphereStrength, 1.0 + giHemisphereStrength, sky);
}

// shadowing: 1.0 = fully lit, 0.0 = fully shadowed
float giShadowFactor(float shadowing) {
    return mix(1.0, shadowing, giShadowStrength);
}

#endif
