shader_type spatial;
render_mode specular_schlick_ggx;
uniform float allume = 0.0;
uniform sampler2D silhouette : source_color, filter_linear, repeat_disable;
uniform float visite = 0.0;       // someone walks up to the other side of the screen

float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }

void fragment() {
	vec2 uv = UV;
	float f = floor(TIME * 24.0);
	float row = floor(uv.y * 240.0);
	float roll = smoothstep(0.0, 0.10, abs(fract(uv.y + TIME * 0.13) - 0.5));
	float n = h(vec2(floor(uv.x * 300.0 + h(vec2(row, f)) * 6.0), row + f * 1.7));
	float scan = 0.78 + 0.22 * sin(uv.y * 240.0 * 6.2831);
	float v = n * n * (0.45 + 0.55 * roll) * scan;
	vec2 s = (uv - vec2(0.5, 1.0)) / mix(0.35, 1.7, visite) + vec2(0.5, 1.0);
	float g = texture(silhouette, s).a;
	v *= 1.0 - 0.75 * g * smoothstep(0.05, 0.25, visite);
	ALBEDO = vec3(0.012);
	ROUGHNESS = 0.10;
	EMISSION = vec3(0.62, 0.80, 1.0) * v * 1.7 * allume;
}
