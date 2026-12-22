shader_type spatial;
render_mode cull_disabled, ambient_light_disabled;
// Strand ribbons: centre line in VERTEX, strand direction in NORMAL, signed half width (mm) in UV.x, root to tip in UV.y.
// Colour is in COLOR.rgb, self shadowing in COLOR.a.
uniform float vent = 0.010;
uniform float pixel = 0.00045;     // half width per metre of distance below which a strand would flicker
uniform float brillance = 1.0;
uniform vec3 ambient = vec3(0.0);
varying vec3 brin;
varying float couvert;
varying float ombre;

void vertex() {
	float t = TIME * 0.8;
	float k = UV.y * UV.y;
	VERTEX += vec3(sin(t + VERTEX.y * 5.0 + VERTEX.z * 9.0) + 0.4 * sin(t * 2.7 + VERTEX.x * 40.0), 0.0, cos(t * 0.9 + VERTEX.y * 6.0 + VERTEX.x * 9.0)) * vent * k;
	vec3 vp = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	brin = normalize(mat3(MODELVIEW_MATRIX) * NORMAL);
	vec3 cote = normalize(cross(brin, normalize(vp)) + vec3(1e-5));
	float w = abs(UV.x) * 0.0005;
	float mini = pixel * length(vp);
	couvert = clamp(w / mini, 0.0, 1.0);
	vp += cote * sign(UV.x) * max(w, mini);
	ombre = COLOR.a;
	VERTEX = (inverse(MODELVIEW_MATRIX) * vec4(vp, 1.0)).xyz;
}

void fragment() {
	if (fract(52.9829189 * fract(dot(FRAGCOORD.xy + float(int(TIME * 60.0) % 32) * 5.588238, vec2(0.06711056, 0.00583715)))) > mix(0.2, 1.0, couvert)) {
		discard;
	}
	NORMAL = normalize(VIEW - brin * dot(VIEW, brin));
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.45;
	EMISSION = COLOR.rgb * COLOR.a * ambient;
}

// Kajiya-Kay with two shifted lobes: white from the surface, tinted from inside the strand.
void light() {
	vec3 t = normalize(brin);
	float tl = dot(t, LIGHT);
	float diff = sqrt(max(0.0, 1.0 - tl * tl));
	vec3 h = normalize(VIEW + LIGHT);
	float a = dot(normalize(t + NORMAL * 0.09), h);
	float b = dot(normalize(t - NORMAL * 0.14), h);
	float s1 = pow(sqrt(max(0.0, 1.0 - a * a)), 140.0);
	float s2 = pow(sqrt(max(0.0, 1.0 - b * b)), 34.0);
	vec3 l = ATTENUATION * LIGHT_COLOR * ombre;
	DIFFUSE_LIGHT += diff * diff * 0.38 * l / PI;
	SPECULAR_LIGHT += (s1 * 0.028 + s2 * 0.20 * ALBEDO) * diff * brillance * l;
}
