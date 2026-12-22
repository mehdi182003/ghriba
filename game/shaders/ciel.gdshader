shader_type sky;
uniform vec3 lune = vec3(0.62, 0.45, 0.20);
uniform sampler2D bruit : filter_linear_mipmap, repeat_enable;

void sky() {
	vec3 d = EYEDIR;
	float a = atan(d.x, -d.z) / 6.2831;
	float crest = 0.10 + 0.10 * texture(bruit, vec2(a * 1.0, 0.31)).g + 0.03 * texture(bruit, vec2(a * 6.0, 0.7)).r;
	vec2 c = d.xz / max(d.y + 0.12, 0.05);
	float cl = texture(bruit, c * 0.05 + TIME * 0.0012).g * 0.6 + texture(bruit, c * 0.17 - TIME * 0.0015).r * 0.4;
	float m = max(dot(d, normalize(lune)), 0.0);
	vec3 col = vec3(0.010, 0.015, 0.028) + vec3(0.05, 0.07, 0.11) * pow(m, 5.0) * (0.35 + cl) + vec3(0.8, 0.9, 1.0) * smoothstep(0.9993, 0.9996, m) * (1.0 - smoothstep(0.35, 0.75, cl)) * 3.0;
	col = mix(col, vec3(0.003, 0.004, 0.008), smoothstep(crest + 0.004, crest - 0.004, d.y));
	COLOR = col;
}
