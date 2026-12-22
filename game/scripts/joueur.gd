class_name Joueur
extends CharacterBody3D
## First-person body: slow, heavy, always a little out of breath.

signal pas(terre: bool)

const MARCHE := 1.55
const COURSE := 3.1
const OEIL := 1.60
const PUISSANCE := 3.2

var cam: Camera3D
var lampe: SpotLight3D
var rebond: OmniLight3D
var actif := false
var lampe_ok := true
var lampe_on := true
var peur := 0.0
var regard_force := Vector3.INF      # the story can pull the head towards something
var _yaw := 0.0
var _pitch := 0.0
var _phase := 0.0
var _t := 0.0
var _main := Basis.IDENTITY
var _scint := 0.0
var _pupille := 1.0                  # the eye adapts when the beam hits something close


func _ready() -> void:
	var cs := CollisionShape3D.new()
	var c := CapsuleShape3D.new()
	c.radius = .24
	c.height = 1.7
	cs.shape = c
	cs.position.y = .85
	add_child(cs)
	floor_max_angle = deg_to_rad(50)
	floor_snap_length = .3
	cam = Camera3D.new()
	cam.fov = 68
	cam.near = .03
	cam.far = 80
	cam.position.y = OEIL
	add_child(cam)
	lampe = SpotLight3D.new()
	lampe.top_level = true
	lampe.spot_range = 16
	lampe.spot_angle = 30
	lampe.spot_attenuation = 1.0
	lampe.spot_angle_attenuation = .35
	lampe.light_color = Color(1.0, .90, .74)
	lampe.light_energy = PUISSANCE
	lampe.light_size = .012
	lampe.light_projector = Matieres.faisceau()
	lampe.shadow_enabled = true
	lampe.shadow_bias = .02
	lampe.shadow_normal_bias = .6
	lampe.light_volumetric_fog_energy = .35
	add_child(lampe)
	rebond = OmniLight3D.new()           # fake bounce: light that comes back from what the torch hits
	rebond.top_level = true
	rebond.omni_range = 5.0
	rebond.omni_attenuation = 1.2
	rebond.light_color = Color(1.0, .84, .64)
	rebond.light_specular = 0.0
	rebond.light_volumetric_fog_energy = 0.0
	add_child(rebond)
	_main = cam.global_basis


func viser(dir_yaw: float, pitch := 0.0) -> void:
	_yaw = dir_yaw
	_pitch = pitch
	rotation.y = _yaw
	cam.rotation = Vector3(_pitch, 0, 0)
	_main = cam.global_basis


func _unhandled_input(e: InputEvent) -> void:
	if not actif:
		return
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_yaw -= e.relative.x * .0019
		_pitch = clampf(_pitch - e.relative.y * .0019, -1.45, 1.45)
	elif e.is_action_pressed("lampe") and lampe_ok:
		lampe_on = not lampe_on


static func eblouissement(d: float) -> float:
	return clampf(pow(d / 3.0, 1.5), .08, 1.0)


func scintiller(duree: float) -> void:
	_scint = maxf(_scint, duree)


func _physics_process(dt: float) -> void:
	_t += dt
	var v := Vector2.ZERO
	if actif:
		v = Input.get_vector("gauche", "droite", "avancer", "reculer")
		var j := Input.get_vector("regard_g", "regard_d", "regard_h", "regard_b")
		_yaw -= j.x * dt * 2.4
		_pitch = clampf(_pitch - j.y * dt * 1.9, -1.45, 1.45)
	if regard_force != Vector3.INF:
		var d := regard_force - cam.global_position
		_yaw = lerp_angle(_yaw, atan2(-d.x, -d.z), 1.0 - exp(-dt * 7.0))
		_pitch = lerpf(_pitch, atan2(d.y, Vector2(d.x, d.z).length()), 1.0 - exp(-dt * 7.0))
	rotation.y = _yaw
	var speed := COURSE if Input.is_action_pressed("courir") and actif else MARCHE
	var w := (global_basis * Vector3(v.x, 0, v.y)) * speed
	velocity.x = lerpf(velocity.x, w.x, 1.0 - exp(-dt * 8.0))
	velocity.z = lerpf(velocity.z, w.z, 1.0 - exp(-dt * 8.0))
	velocity.y = 0.0 if is_on_floor() else velocity.y - 9.8 * dt
	move_and_slide()
	var s := Vector2(velocity.x, velocity.z).length()
	if s > .25:
		var avant := _phase
		_phase += dt * (1.05 + s * .52) * PI
		if floorf(avant / PI) != floorf(_phase / PI):
			pas.emit(global_position.z < -11.0)
	_camera(dt, s)


func _camera(dt: float, s: float) -> void:
	var k := clampf(s / MARCHE, 0, 1.5)
	var souffle := sin(_t * (1.5 + peur * 2.2)) * (.004 + peur * .006)
	cam.position = Vector3(cos(_phase) * .014 * k, OEIL + souffle - absf(sin(_phase)) * .026 * k, 0)
	cam.rotation = Vector3(_pitch + sin(_t * .9) * .002 + peur * .004 * sin(_t * 13.0), 0, -cos(_phase) * .0045 * k + sin(_t * .55) * .0025)
	_scint = maxf(0, _scint - dt)
	var on := lampe_on and lampe_ok
	var f := 1.0
	if _scint > 0:
		f = 0.0 if fmod(sin(floorf(_t * 22.0) * 91.7) * 437.5, 1.0) > -.15 else .8
	f *= 1.0 + .02 * sin(_t * 31.0)
	# the hand lags behind the eyes
	_main = _main.orthonormalized().slerp(cam.global_basis.orthonormalized(), 1.0 - exp(-dt * 9.0))
	lampe.global_position = cam.global_position + cam.global_basis * Vector3(.27, -.27, .02)
	var but := cam.global_position - _main.z * 6.0
	lampe.look_at(but + Vector3(sin(_t * 1.3) * .03, cos(_t * 1.7) * .03, 0), Vector3.UP if absf(_main.z.y) < .98 else Vector3.RIGHT)
	lampe.light_energy = PUISSANCE * _pupille * f if on else 0.0
	lampe.visible = on and f > .01
	var q := PhysicsRayQueryParameters3D.create(lampe.global_position, lampe.global_position - lampe.global_basis.z * 12.0, 1 | 2, [get_rid()])
	var h := get_world_3d().direct_space_state.intersect_ray(q)
	rebond.visible = lampe.visible
	if h:
		var dist: float = lampe.global_position.distance_to(h.position)
		_pupille = lerpf(_pupille, eblouissement(dist), 1.0 - exp(-dt * 5.0))
		rebond.global_position = h.position + h.normal * minf(.45, dist * .4) - (h.position - lampe.global_position).normalized() * .15
		rebond.light_energy = .42 * f * minf(1.0, _pupille * _pupille * 3.0) / (1.0 + dist * dist * .10)
	else:
		rebond.light_energy = .02
