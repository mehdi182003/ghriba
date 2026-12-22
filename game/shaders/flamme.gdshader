shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
uniform float force : hint_range(0.0, 1.5) = 1.0;
uniform float graine = 0.0;
uniform float finesse = 0.0;      // 0 = log fire, 1 = candle
uniform sampler2D bruit : filter_linear_mipmap, repeat_enable;

void vertex() {                   // turn around the vertical axis only
	vec3 c = MODEL_MATRIX[3].xyz;
	vec3 to = INV_VIEW_MATRIX[3].xyz - c;
	vec3 x = normalize(cross(vec3(0.0, 1.0, 0.0), vec3(to.x, 0.0, to.z) + vec3(1e-4)));
	float s = length(MODEL_MATRIX[0].xyz);
	vec3 w = c + x * VERTEX.x * s + vec3(0.0, 1.0, 0.0) * VERTEX.y * length(MODEL_MATRIX[1].xyz);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
}

void fragment() {
	vec2 p = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y);
	float t = TIME * mix(1.0, 0.45, finesse) + graine * 13.7;
	float n1 = texture(bruit, vec2(p.x * 0.22 + graine, p.y * 0.30 - t * 0.55)).r;
	float n2 = texture(bruit, vec2(p.x * 0.55 - graine, p.y * 0.62 - t * 1.05)).g;
	float n = n1 * 0.65 + n2 * 0.35;
	float h;
	vec3 col;
	if (finesse > 0.5) {
		p.x += (n - 0.5) * 0.30 * p.y;
		float w = 0.34 * pow(clamp(p.y * 3.2, 0.0, 1.0), 0.6) * pow(clamp(1.0 - p.y, 0.0, 1.0), 0.75);
		h = smoothstep(w, w * 0.25, abs(p.x)) * step(0.01, w);
		col = mix(vec3(0.10, 0.22, 0.9) * 0.4, vec3(1.0, 0.62, 0.22), smoothstep(0.02, 0.30, p.y));
		col *= 3.2;
	} else {
		p.x += (n1 - 0.5) * 1.1 * p.y;
		float body = 1.0 - smoothstep(0.0, 0.82 * (1.0 - p.y * 0.75), abs(p.x));
		h = body * smoothstep(0.0, 0.10, p.y);
		h = clamp(h * 1.75 - (1.0 - n) * (0.75 + p.y * 2.0), 0.0, 1.0);
		col = mix(vec3(0.55, 0.05, 0.004), vec3(1.0, 0.30, 0.03), smoothstep(0.0, 0.45, h));
		col = mix(col, vec3(1.0, 0.62, 0.18), smoothstep(0.45, 1.0, h)) * 1.15;
	}
	ALBEDO = col * h * force;
	ALPHA = 1.0;
}
