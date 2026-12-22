shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
// Dress and hair: alpha-scissored, moved by a slow draught.
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float seuil = 0.5;
uniform float vent = 0.02;
uniform float bas = 1.0;          // height below which the cloth starts to move
uniform vec4 tint : source_color = vec4(1.0);
uniform float specular = 0.3;
uniform float backlight = 0.0;
uniform vec3 ambient = vec3(0.0);

void vertex() {
	float k = clamp((bas - VERTEX.y) / bas, 0.0, 1.0);
	k *= k;
	float t = TIME * 0.9;
	VERTEX.x += (sin(t + VERTEX.y * 4.0 + VERTEX.z * 5.0) + 0.5 * sin(t * 2.3 + VERTEX.y * 9.0)) * vent * k;
	VERTEX.z += (cos(t * 0.8 + VERTEX.y * 5.0 + VERTEX.x * 6.0)) * vent * k;
}

void fragment() {
	vec4 a = texture(albedo_tex, UV);
	if (!FRONT_FACING) { NORMAL = -NORMAL; }
	ALBEDO = a.rgb * tint.rgb;
	ALPHA = a.a;
	ALPHA_SCISSOR_THRESHOLD = seuil;
	NORMAL_MAP = texture(normal_tex, UV).rgb;
	vec3 orm = texture(orm_tex, UV).rgb;
	ROUGHNESS = orm.g;
	SPECULAR = specular;
	BACKLIGHT = vec3(backlight) * a.rgb;
	EMISSION = ALBEDO * ambient;
}
