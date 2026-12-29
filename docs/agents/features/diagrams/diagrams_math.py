"""Diagrams for the algorithms in ../algorithms-and-math.md (M1-M10). Used by gen.py.

Same format as gen.DIAGRAMS: name -> (title, rows, edges).
"""

MATH_DIAGRAMS = {
    "M1-frustum-culling.svg": ("M1. Frustum culling (algorithms-and-math, section 3)", [
        [("pl", "Frustum planes from P*V (Gribb-Hartmann); normalise each plane", "box", 0)],
        [("it", "Next item: AABB bounds", "box", 0)],
        [("ov", "Positive vertex outside any plane?", "dec", 0), ("cu", "Cull: not drawn", "end", 1)],
        [("kp", "Keep; add to visible list", "box", 0)],
        [("mi", "More items?", "dec", 0)],
        [("out", "Visible list to sorting (A5)", "end", 0)],
    ], [("pl", "it", ""), ("it", "ov", ""), ("ov", "cu", "yes"), ("ov", "kp", "no"), ("cu", "mi", ""),
        ("kp", "mi", ""), ("mi", "it", "yes"), ("mi", "out", "no")]),

    "M2-clustered-lights.svg": ("M2. Clustered light assignment (section 6.1)", [
        [("cf", "Per frame: camera, near, far, light list", "box", 0)],
        [("sl", "Depth slices: slice(z) = floor(N log(z/near) / log(far/near))", "box", 0)],
        [("lb", "Next light: sphere or cone bounds in view space", "box", 0)],
        [("cl", "Find clusters (tile x slice) overlapping the bounds", "box", 0)],
        [("ap", "Append light index to each cluster list", "box", 0),
         ("dr", "Cluster full (32 lights): drop lowest-contribution light; warn", "box", 1)],
        [("mo", "More lights?", "dec", 0)],
        [("wr", "Write cluster grid to GPU buffer (offset, count)", "end", 0)],
    ], [("cf", "sl", ""), ("sl", "lb", ""), ("lb", "cl", ""), ("cl", "ap", ""), ("ap", "mo", ""),
        ("dr", "mo", ""), ("mo", "lb", "yes"), ("mo", "wr", "no")]),

    "M3-taa.svg": ("M3. Temporal anti-aliasing (section 8.2)", [
        [("jt", "Jittered projection (Halton 2,3 sequence)", "box", 0)],
        [("rp", "Reproject history with motion vectors", "box", 0)],
        [("in", "Reprojected position inside the screen?", "dec", 0), ("cs", "Use current sample only", "end", 1)],
        [("nb", "3x3 neighbourhood: min and max in a YCoCg box", "box", 0)],
        [("cl", "Clamp history to the box", "box", 0)],
        [("bl", "history' = lerp(clamped history, current, alpha about 0.1)", "box", 0)],
        [("ou", "Write history for next frame; output resolved colour", "end", 0)],
    ], [("jt", "rp", ""), ("rp", "in", ""), ("in", "nb", "yes"), ("in", "cs", "no"), ("nb", "cl", ""),
        ("cl", "bl", ""), ("bl", "ou", "")]),

    "M4-exposure.svg": ("M4. Auto exposure and tone mapping (section 8.1)", [
        [("lm", "Downsampled HDR luminance buffer", "box", 0)],
        [("la", "Log average: L_avg = exp(mean(log(L + eps)))", "box", 0)],
        [("tg", "Target exposure from L_avg", "box", 0)],
        [("br", "Target brighter than current?", "dec", 0), ("t1", "tau = 1.0 s (brighter)", "box", 1),
         ("t2", "tau = 0.3 s (darker)", "box", 2)],
        [("ea", "E_t = E_{t-1} + (E_target - E_{t-1}) (1 - exp(-dt / tau))", "box", 0)],
        [("tm", "Apply exposure; fitted ACES curve; gamma", "end", 0)],
    ], [("lm", "la", ""), ("la", "tg", ""), ("tg", "br", ""), ("br", "t1", "yes"), ("br", "t2", "no"),
        ("t1", "ea", ""), ("t2", "ea", ""), ("ea", "tm", "")]),

    "M5-volumetric-fog.svg": ("M5. Volumetric fog, froxel pass (section 9.2)", [
        [("fd", "Per froxel: density, emissive, phase g (Henyey-Greenstein)", "box", 0)],
        [("li", "Light each froxel: sun, local lights, ambient probe", "box", 0)],
        [("st", "Store scattering S and extinction sigma_t per froxel", "box", 0)],
        [("co", "For each (x, y) column: T_acc = 1, S_acc = 0", "box", 0)],
        [("ts", "Next slice front to back: T_slice = exp(-sigma_t dz)", "box", 0)],
        [("ac", "S_acc += S T_acc (1 - T_slice) / sigma_t; T_acc *= T_slice", "box", 0)],
        [("mo", "More slices?", "dec", 0)],
        [("cm", "Composite: scene colour x T_acc + S_acc, at each pixel's slice", "end", 0)],
    ], [("fd", "li", ""), ("li", "st", ""), ("st", "co", ""), ("co", "ts", ""), ("ts", "ac", ""),
        ("ac", "mo", ""), ("mo", "ts", "yes"), ("mo", "cm", "no")]),

    "M6-cloud-raymarch.svg": ("M6. Cloud layer raymarch (section 9.3)", [
        [("rv", "Per pixel: view ray from camera", "box", 0)],
        [("sl", "Intersect cloud slab (bottom and top altitude)", "box", 0)],
        [("hs", "Ray hits the slab?", "dec", 0), ("sk", "Sky colour only", "end", 1)],
        [("st", "Next step: 32 outside the layer, 8 near it (proposal)", "box", 0)],
        [("dn", "Sample density: base shape x height gradient, eroded by detail", "box", 0)],
        [("ac", "Accumulate scattering (sun term) and transmittance", "box", 0)],
        [("ex", "Transmittance low or steps used up?", "dec", 0)],
        [("bl", "Blend cloud over sky", "end", 0)],
    ], [("rv", "sl", ""), ("sl", "hs", ""), ("hs", "st", "yes"), ("hs", "sk", "no"), ("st", "dn", ""),
        ("dn", "ac", ""), ("ac", "ex", ""), ("ex", "st", "no"), ("ex", "bl", "yes")]),

    "M7-probe-gi.svg": ("M7. Probe-based GI update (section 10)", [
        [("gr", "Probe grid aligned with the chunk grid (Q24)", "box", 0)],
        [("pk", "Pick probes for this frame (round-robin, within budget)", "box", 0)],
        [("rd", "Sample scene radiance at the probe", "box", 0)],
        [("sh", "Project radiance to SH L2 (9 coefficients per colour channel)", "box", 0)],
        [("tb", "Temporal blend with stored SH", "box", 0)],
        [("mo", "More probes this frame?", "dec", 0)],
        [("sd", "Shade pixel: 4 nearest probes; SH with cosine weights A0, A1, A2", "box", 0)],
        [("ssao", "Add SSAO horizon term for contact shadows", "end", 0)],
    ], [("gr", "pk", ""), ("pk", "rd", ""), ("rd", "sh", ""), ("sh", "tb", ""), ("tb", "mo", ""),
        ("mo", "rd", "yes"), ("mo", "sd", "no"), ("sd", "ssao", "")]),

    "M8-texture-format-choice.svg": ("M8. Texture format choice (texture-compression, texconv tx.15)", [
        [("rl", "Role of the file", "box", 0)],
        [("c1", "Colour role (albedo, emissive)?", "dec", 0), ("f1", "BC7", "box", 1)],
        [("c2", "Normal role?", "dec", 0), ("f2", "BC5 (OpenGL normals)", "box", 1)],
        [("c3", "One-channel role (roughness, metallic, ao, opacity)?", "dec", 0), ("f3", "BC4", "box", 1)],
        [("uk", "Unknown role: error; skip", "end", 2)],
        [("tc", "texcomp (stdin to stdout); exit 1 means error", "box", 0)],
        [("kx", "Write KTX2 container (ktx2 writer)", "box", 0)],
        [("mt", "Write material.toml with the format and size", "end", 0)],
    ], [("rl", "c1", ""), ("c1", "f1", "yes"), ("c1", "c2", "no"), ("c2", "f2", "yes"), ("c2", "c3", "no"),
        ("c3", "f3", "yes"), ("c3", "uk", "no"), ("f1", "tc", ""), ("f2", "tc", ""), ("f3", "tc", ""),
        ("tc", "kx", ""), ("kx", "mt", "")]),

    "M9-ntc-compression-gate.svg": ("M9. NTC compression gate in texconv (texture-compression 3a, tx.17)", [
        [("cl", "texconv --ntc load [--force]", "box", 0)],
        [("nv", "Vendor is NVIDIA (0x10DE)?", "dec", 0), ("rf", "Refuse: device not supported", "end", 1)],
        [("rt", "RTX 30 or newer (compute capability 8.6+)?", "dec", 0), ("fc", "--force given?", "dec", 1)],
        [("dx", "Vulkan 1.3 and driver with cooperative vectors?", "dec", 0),
         ("wf", "Warning on stderr; ntc_forced = true", "box", 1)],
        [("ok", "Compress: NTC data (Inference on Load) next to BCn KTX2", "end", 0)],
    ], [("cl", "nv", ""), ("nv", "rt", "yes"), ("nv", "rf", "no"), ("rt", "dx", "yes"), ("rt", "fc", "no"),
        ("fc", "wf", "yes"), ("fc", "rf", "no"), ("dx", "ok", "yes"), ("dx", "rf", "no"), ("wf", "ok", "")]),

    "M10-ntc-runtime-gate.svg": ("M10. NTC at runtime (texture-compression 3b, ntc.1 and ntc.4)", [
        [("st", "Start: device info and settings", "box", 0)],
        [("g1", "Release gate passes (RTX 30+, Vulkan 1.3, driver)?", "dec", 0), ("nt", "Use NTC data", "end", 1)],
        [("g2", "Debug build and texture.ntc_debug (or --ntc-debug)?", "dec", 0),
         ("nd", "Use NTC; log ntc=debug line", "end", 1)],
        [("bc", "Use BCn KTX2 files", "end", 0)],
    ], [("st", "g1", ""), ("g1", "nt", "yes"), ("g1", "g2", "no"), ("g2", "nd", "yes"), ("g2", "bc", "no")]),
}
