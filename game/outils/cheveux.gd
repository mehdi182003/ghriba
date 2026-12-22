extends SceneTree
## godot --headless --path game -s res://outils/cheveux.gd
## Turns build/cheveux.bin (strand centre lines) into a skinned ArrayMesh bound to Teryel's skeleton.

const OSSATURE := ["head", "neck", "chest", "spine", "hips"]


func _init() -> void:
	var f := FileAccess.open("res://../build/cheveux.bin", FileAccess.READ)
	var ns := f.get_32()
	var sg := f.get_32()
	var a := f.get_buffer(ns * sg * 13 * 4).to_float32_array()
	var corps := (load("res://assets/models/teryel.glb") as PackedScene).instantiate()
	var bind := {}
	var peau: Skin
	for mi: MeshInstance3D in corps.find_children("*", "MeshInstance3D", true, false):
		if mi.skin and mi.skin.get_bind_count() > 5:
			peau = mi.skin
	var sq: Skeleton3D = corps.find_children("*", "Skeleton3D", true, false)[0]
	for i in peau.get_bind_count():
		var n := peau.get_bind_name(i)
		if n == &"":
			n = sq.get_bone_name(peau.get_bind_bone(i))
		bind[String(n)] = i
	var idx: Array[int] = []
	for o: String in OSSATURE:
		assert(o in bind)
		idx.append(bind[o])
	var v := PackedVector3Array(); var nr := PackedVector3Array(); var uv := PackedVector2Array(); var col := PackedColorArray()
	var bo := PackedInt32Array(); var we := PackedFloat32Array(); var tri := PackedInt32Array()
	var n2 := ns * sg * 2
	v.resize(n2); nr.resize(n2); uv.resize(n2); col.resize(n2); bo.resize(n2 * 4); we.resize(n2 * 4); tri.resize(ns * (sg - 1) * 6)
	var p := func(k: int) -> Vector3: return Vector3(a[k * 13], a[k * 13 + 2], -a[k * 13 + 1])      # Z up to Y up
	var w := 0
	for s in ns:
		for j in sg:
			var k := s * sg + j
			var t: Vector3 = (p.call(s * sg + mini(j + 1, sg - 1)) - p.call(s * sg + maxi(j - 1, 0))).normalized()
			var b := k * 13
			var ordre := [0, 1, 2, 3, 4]
			ordre.sort_custom(func(x: int, y: int) -> bool: return a[b + 8 + x] > a[b + 8 + y])
			var tot := 0.0
			for q in 4:
				tot += a[b + 8 + ordre[q]]
			for c in 2:
				var i := k * 2 + c
				v[i] = p.call(k); nr[i] = t                    # the normal slot carries the strand direction, so that skinning turns it
				uv[i] = Vector2((c * 2 - 1) * a[b + 3] * 1000.0, float(j) / (sg - 1))
				col[i] = Color(a[b + 4], a[b + 5], a[b + 6], a[b + 7])
				for q in 4:
					bo[i * 4 + q] = idx[ordre[q]]; we[i * 4 + q] = a[b + 8 + ordre[q]] / tot
			if j < sg - 1:
				for e: int in [0, 1, 2, 1, 3, 2]:
					tri[w] = k * 2 + e; w += 1
	var ar := []
	ar.resize(Mesh.ARRAY_MAX)
	ar[Mesh.ARRAY_VERTEX] = v; ar[Mesh.ARRAY_NORMAL] = nr; ar[Mesh.ARRAY_TEX_UV] = uv; ar[Mesh.ARRAY_COLOR] = col
	ar[Mesh.ARRAY_BONES] = bo; ar[Mesh.ARRAY_WEIGHTS] = we; ar[Mesh.ARRAY_INDEX] = tri
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar)
	m.surface_set_name(0, "cheveux")
	print("cheveux ", ns, " x ", sg, " -> ", error_string(ResourceSaver.save(m, "res://assets/models/cheveux.res", ResourceSaver.FLAG_COMPRESS)))
	corps.free()
	quit()
