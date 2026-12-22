shader_type spatial;
// 80s wall: gloss oil paint below, limewash above, both flaking off the bare render.
uniform sampler2D bas_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D bas_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D bas_o : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D haut_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D haut_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D haut_o : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D nu_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D nu_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ecaille : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D lightmap : hint_default_black, filter_linear, repeat_disable;
uniform vec4 teinte_bas : source_color = vec4(1.0);
uniform float hauteur = 1.35;
uniform float usure = 0.0;
uniform vec3 foyer_humide = vec3(0.0, 0.0, -100.0);   // where the damp comes from
uniform vec3 lm_a = vec3(0.0);
uniform vec3 lm_b = vec3(0.0);
uniform vec3 lm_c = vec3(0.0);
varying vec3 wp;

void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

float champ(vec2 uv) { return texture(ecaille, uv * 0.61).r * 0.8 + texture(ecaille, uv * 2.3).r * 0.2; }

void fragment() {
	vec3 slow = texture(ecaille, UV * 0.37).rgb;
	float line = hauteur + (slow.g - 0.5) * 0.012;
	float low = 1.0 - smoothstep(line - 0.002, line + 0.002, wp.y);
	float band = smoothstep(line - 0.034, line - 0.031, wp.y) * low;

	float damp = exp(-distance(wp, foyer_humide) * 0.42);
	float thr = mix(0.90, 0.80, low) - usure * 0.12 - damp * 0.42 - (slow.g - 0.5) * 0.20;
	thr -= 0.20 * exp(-wp.y * 7.0) + 0.10 * exp(-abs(wp.y - hauteur) * 14.0) * slow.b;
	float f = champ(UV);
	float bare = smoothstep(thr, thr + 0.012, f);
	float lift = smoothstep(thr - 0.05, thr, f) * (1.0 - bare);          // curled rim around each flake
	float e = 0.0016;
	vec2 grad = vec2(champ(UV + vec2(e, 0.0)) - f, champ(UV + vec2(0.0, e)) - f) / e;
	float rim = smoothstep(thr - 0.035, thr, f) * (1.0 - smoothstep(thr + 0.012, thr + 0.05, f));

	vec3 col = mix(texture(haut_a, UV).rgb, texture(bas_a, UV).rgb * teinte_bas.rgb, low);
	col = mix(col, vec3(0.055, 0.032, 0.022), band * 0.9);
	vec3 o = mix(texture(haut_o, UV).rgb, texture(bas_o, UV).rgb, low);
	vec3 n = mix(texture(haut_n, UV).rgb, texture(bas_n, UV).rgb, low);
	col *= 1.0 + lift * 0.35;
	vec3 raw = texture(nu_a, UV * 1.3).rgb;
	raw *= mix(1.0, 0.55, smoothstep(0.03, 0.0, f - thr));               // contact shadow under the flakes
	col = mix(col, raw, bare);
	n = mix(n, texture(nu_n, UV * 1.3).rgb, bare);
	n.xy += clamp(grad * vec2(-1.0, 1.0) * 0.010, vec2(-0.32), vec2(0.32)) * rim;

	float runs = smoothstep(0.55, 0.95, slow.b) * smoothstep(0.6, 2.6, wp.y + slow.r);
	col = mix(col, col * vec3(0.42, 0.34, 0.25), clamp(runs * 0.55 + damp * 0.8, 0.0, 0.85));
	col *= mix(0.45, 1.0, smoothstep(0.0, 0.45, wp.y + slow.r * 0.12));
	col *= mix(0.60, 1.0, smoothstep(2.86, 2.35, wp.y + slow.g * 0.2));

	ALBEDO = col;
	NORMAL_MAP = n;
	NORMAL_MAP_DEPTH = 1.0;
	ROUGHNESS = clamp(mix(o.g, 0.93, bare) - damp * 0.30 * (1.0 - bare), 0.05, 1.0);
	SPECULAR = mix(0.5, 0.25, bare);
	vec3 lm = texture(lightmap, UV2).rgb;
	EMISSION = col * (lm.r * lm_a + lm.g * lm_b + lm.b * lm_c) * mix(1.0, 0.75, rim);
	AO = 1.0 - rim * 0.4;
	AO_LIGHT_AFFECT = 0.4;
}
