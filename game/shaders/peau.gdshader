shader_type spatial;
render_mode cull_disabled;
// Skin, teeth, eyes of Teryel: vertex colour carries the paint, texture carries the pores.
uniform sampler2D albedo_tex : source_color, hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float rough = 1.0;
uniform float sss = 0.35;
uniform float retro = 0.0;       // eyes throw the torch back, like an animal's
uniform float relief = 1.3;
uniform float peint = 1.0;       // 1 when the mesh carries vertex colours
uniform vec4 tint : source_color = vec4(1.0);
uniform vec3 ambient = vec3(0.0);

void fragment() {
	vec3 orm = texture(orm_tex, UV).rgb;
	vec3 c = mix(vec3(1.0), COLOR.rgb, peint);
	ALBEDO = texture(albedo_tex, UV).rgb * c * tint.rgb;
	NORMAL_MAP = texture(normal_tex, UV).rgb;
	NORMAL_MAP_DEPTH = relief;
	ROUGHNESS = clamp(orm.g * rough, 0.04, 1.0);
	SSS_STRENGTH = sss;
	ALBEDO *= mix(1.0, orm.r, 0.35);
	AO = orm.r;
	EMISSION = ALBEDO * orm.r * ambient;
}

void light() {
	float ndl = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	float wrap = clamp((dot(NORMAL, LIGHT) + 0.18 * sss) / (1.0 + 0.18 * sss), 0.0, 1.0);
	DIFFUSE_LIGHT += mix(vec3(ndl), vec3(wrap, ndl, ndl), sss) * ATTENUATION * LIGHT_COLOR / PI;
	vec3 h = normalize(VIEW + LIGHT);
	float a = ROUGHNESS * ROUGHNESS;
	float nh = clamp(dot(NORMAL, h), 0.0, 1.0);
	float d = nh * nh * (a * a - 1.0) + 1.0;
	SPECULAR_LIGHT += ndl * min(a * a / (PI * d * d), 40.0) * 0.045 * ATTENUATION * LIGHT_COLOR;
	float back = pow(clamp(dot(VIEW, LIGHT), 0.0, 1.0), 60.0) * smoothstep(0.80, 0.97, dot(NORMAL, VIEW));
	DIFFUSE_LIGHT += retro * back * vec3(1.0, 0.92, 0.70) * ATTENUATION * LIGHT_COLOR;
}
