shader_type canvas_item;
// Last pass: slight lens distortion, colour fringing, vignette, grain.
uniform sampler2D ecran : hint_screen_texture, filter_linear, repeat_disable;
uniform float grain = 0.035;
uniform float vignette = 0.55;
uniform float peur = 0.0;
uniform float noir = 0.0;

float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }

void fragment() {
	vec2 c = SCREEN_UV - 0.5;
	float r2 = dot(c, c);
	c *= 1.0 - 0.035 + r2 * 0.07 + peur * (0.02 * sin(TIME * 9.0) * r2);
	vec2 u = c + 0.5;
	vec2 o = c * r2 * (0.007 + peur * 0.03);
	vec3 col = vec3(texture(ecran, u + o).r, texture(ecran, u).g, texture(ecran, u - o).b);
	float l = dot(col, vec3(0.3, 0.6, 0.1));
	col = mix(col, vec3(l), 0.10 + peur * 0.35);
	float g = h(floor(FRAGCOORD.xy / 1.4) + fract(TIME) * 91.7) - 0.5;
	col += g * grain * (1.15 - l) * (0.35 + smoothstep(0.0, 0.25, l));
	col *= 1.0 - smoothstep(0.12, 0.62, r2 * (1.0 + peur)) * vignette;
	COLOR = vec4(col * (1.0 - noir), 1.0);
}
