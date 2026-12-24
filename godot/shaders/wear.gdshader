// Life on a building's surface, computed in the engine (no extra textures): sun and dirt, damp feet of walls, rain streaks,
// moss, cracks; in a desert sand instead of green. World space, so two huts of one model weather differently.
// `wear`: 0 new, 0.5 lived in, 1 neglected (view/building_state.gd swaps materials by level); each building also gets a
// little more or less by where it stands. Not an instance uniform: those run out after a few hundred meshes.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_burley, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform vec4 albedo : source_color = vec4(1.0);
uniform float roughness_value = 0.85;
uniform int kind = 0;                 // 0 stone, 1 plaster and mud, 2 wood, 3 roof, 4 thatch
uniform bool dry = false;             // desert: no moss, drifted sand
uniform bool fresh = false;           // just mended
uniform vec3 moss_colour : source_color = vec3(0.22, 0.29, 0.10);
uniform vec3 sand_colour : source_color = vec3(0.80, 0.66, 0.42);
uniform float wear : hint_range(0.0, 1.0) = 0.5;

varying vec3 at;
varying vec3 facing;
varying flat float own;

float hash(vec3 p) {
	p = fract(p * 0.3183099 + vec3(0.11, 0.23, 0.37));
	p *= 17.0;
	return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float noise(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
			mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

float fbm(vec3 p) {
	return noise(p) * 0.55 + noise(p * 2.3) * 0.3 + noise(p * 5.7) * 0.15;
}

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	facing = normalize(mat3(MODEL_MATRIX) * NORMAL);
	own = fract(sin(dot(floor(MODEL_MATRIX[3].xz * 2.0), vec2(12.9898, 78.233))) * 43758.5453) - 0.5;
}

void fragment() {
	vec3 tint = COLOR.rgb;
	if (!OUTPUT_IS_SRGB) {
		tint = mix(pow((tint + vec3(0.055)) / 1.055, vec3(2.4)), tint / 12.92, lessThan(tint, vec3(0.04045)));
	}
	vec3 c = texture(albedo_tex, UV).rgb * albedo.rgb * tint;

	float w = wear <= 0.0 ? 0.0 : clamp(wear + own * 0.3, 0.0, 1.0);
	w = fresh ? w * 0.12 : w;
	float up = clamp(facing.y, 0.0, 1.0);
	float side = 1.0 - abs(facing.y);
	float north = clamp(-facing.z, 0.0, 1.0);
	float fine = noise(at * 9.0);

	c *= mix(1.0, 0.72 + 0.5 * fbm(at * 0.6), w);                        // bleached and grimy fields
	c = mix(c, c * vec3(1.02, 0.97, 0.88), w);                           // nothing stays clean white

	float damp = smoothstep(1.1, 0.05, at.y + (noise(at * 1.7) - 0.5) * 0.9) * side * w;
	c = mix(c, c * vec3(0.48, 0.47, 0.38), damp);
	float run = noise(vec3(at.x * 4.2, at.y * 0.5, at.z * 4.2)) * 0.72 + noise(at * 1.3) * 0.28;
	c *= 1.0 - 0.46 * smoothstep(0.52, 0.74, run) * (1.0 - up * 0.6) * w;
	if (kind == 4) {                                                     // old straw turns grey-brown
		float rot = 0.55 + 0.45 * smoothstep(0.35, 0.7, fbm(at * 1.1 + vec3(3.0)));
		c = mix(c, vec3(0.27, 0.22, 0.13) * (0.8 + 0.5 * fine), clamp(rot * w * 1.05, 0.0, 0.85));
	}

	if (dry) {
		float drift = smoothstep(0.6, 0.03, at.y + (noise(at * 2.1) - 0.5) * 0.7) * side;
		float dust = up * smoothstep(0.5, 0.78, fbm(at * 1.4));
		c = mix(c, sand_colour * (0.85 + 0.3 * fine), max(drift, dust) * w * 0.7);
		float stain = smoothstep(0.5, 0.68, fbm(at * vec3(1.1, 0.8, 1.1) + vec3(5.0)));      // old render, patched by the sun
		c *= mix(vec3(1.0), vec3(0.80, 0.70, 0.58), stain * w * (kind < 2 ? 0.9 : 0.4));
	} else {
		float clump = noise(at * 14.0);                                  // moss grows in tufts, not in flat spots
		float field = fbm(at * 1.5 + vec3(7.3, 1.1, 3.7)) + 0.3 * (fine - 0.5) + 0.22 * (clump - 0.5);
		float likes = clamp(up * (kind >= 3 ? 0.85 : 0.6) + north * 0.7 + damp * 0.8 + 0.1, 0.0, 1.0);
		float moss = smoothstep(0.64 - 0.17 * w, 0.78 - 0.14 * w, field) * likes * smoothstep(0.05, 0.45, w);
		c = mix(c, moss_colour * (0.55 + 0.9 * clump), moss * 0.85);
	}
	if (kind < 2) {
		float line = 1.0 - smoothstep(0.0, 0.022, abs(noise(at * vec3(3.1, 2.3, 3.1)) - 0.5));
		c *= 1.0 - 0.42 * line * smoothstep(0.52, 0.72, noise(at * 0.8 + vec3(11.0))) * w;
	}
	if (kind == 2 || kind == 3) {
		float aged = smoothstep(0.55, 0.7, noise(at * vec3(1.7, 2.6, 1.7) + vec3(19.0)));
		c = mix(c, vec3(dot(c, vec3(0.33, 0.5, 0.17))) * 0.82, aged * w * 0.6);     // greyed by the weather
	}
	ALBEDO = c;
	ROUGHNESS = roughness_value;
}
