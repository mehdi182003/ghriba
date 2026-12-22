shader_type spatial;
// Every static prop: tiling PBR set + baked indirect light, one light group per channel so each group can flicker.
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D lightmap : hint_default_black, filter_linear, repeat_disable;
uniform vec4 tint : source_color = vec4(1.0);
uniform float roughness_mul = 1.0;
uniform float metallic_add = 0.0;
uniform float normal_depth = 1.0;
uniform float specular = 0.5;
uniform vec3 lm_a = vec3(0.0);
uniform vec3 lm_b = vec3(0.0);
uniform vec3 lm_c = vec3(0.0);
uniform vec3 ambient = vec3(0.0);
uniform vec3 glow = vec3(0.0);

void fragment() {
	vec3 orm = texture(orm_tex, UV).rgb;
	ALBEDO = texture(albedo_tex, UV).rgb * tint.rgb;
	NORMAL_MAP = texture(normal_tex, UV).rgb;
	NORMAL_MAP_DEPTH = normal_depth;
	ROUGHNESS = clamp(orm.g * roughness_mul, 0.03, 1.0);
	METALLIC = clamp(orm.b + metallic_add, 0.0, 1.0);
	SPECULAR = specular;
	vec3 lm = texture(lightmap, UV2).rgb;
	vec3 ind = lm.r * lm_a + lm.g * lm_b + lm.b * lm_c + ambient;
	EMISSION = ALBEDO * ind * orm.r * mix(1.0, 0.35, METALLIC) + glow;
	AO = orm.r;
	AO_LIGHT_AFFECT = 0.35;
}
