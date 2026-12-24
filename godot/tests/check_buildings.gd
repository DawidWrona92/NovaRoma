extends SceneTree
# Loads every building GLB named by data/buildings.json and compares it with the manifest.
#   godot --headless --path godot --script res://tests/check_buildings.gd [-- shot.png]
# A screenshot of the gallery needs a display (not --headless).


func _initialize() -> void:
	call_deferred("_check")


func _check() -> void:
	var manifest: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://data/buildings.json"))
	if not manifest is Dictionary:
		print("data/buildings.json nie jest poprawnym JSON-em")
		quit(1)
		return
	var gallery: GDScript = load("res://view/buildings_gallery.gd")
	var problems: Array[String] = []
	var count := 0
	var triangles := 0
	for nation in manifest["nations"]:
		for id in manifest["nations"][nation]:
			var record: Dictionary = manifest["nations"][nation][id]
			var name := "%s/%s" % [nation, id]
			var model: Node3D = gallery.load_glb("res://" + str(record["glb"]))
			if model == null:
				problems.append(name + ": GLB się nie wczytał")
				continue
			root.add_child(model)
			var box := AABB()
			var first := true
			for node in model.find_children("*", "MeshInstance3D", true, false):
				var part: AABB = node.global_transform * node.mesh.get_aabb()
				box = part if first else box.merge(part)
				first = false
				for surface in node.mesh.get_surface_count():
					var indices: PackedInt32Array = node.mesh.surface_get_arrays(surface)[Mesh.ARRAY_INDEX]
					triangles += indices.size() / 3
					var material := node.mesh.surface_get_material(surface) as StandardMaterial3D
					if material == null:
						problems.append(name + ": powierzchnia bez materiału")
			var size: Array = record["size_m"]
			if first:
				problems.append(name + ": brak siatek")
			elif absf(box.size.x - size[0]) > 0.35 or absf(box.size.y - size[1]) > 0.35 or absf(box.size.z - size[2]) > 0.35:
				problems.append("%s: rozmiar %s, manifest %s" % [name, box.size, size])
			count += 1
			root.remove_child(model)
			model.free()
	print("wczytano %d modeli, %d trójkątów, problemów: %d" % [count, triangles, problems.size()])
	for line in problems.slice(0, 40):
		print("  " + line)

	var args := OS.get_cmdline_user_args()
	if not args.is_empty() and DisplayServer.get_name() != "headless":
		var scene := (load("res://view/buildings_gallery.tscn") as PackedScene).instantiate()
		root.add_child(scene)
		for i in 4:
			await process_frame
		var camera := root.get_camera_3d()
		var shots := args.size()
		for i in shots:
			scene._jump(i)
			await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png(args[i])
	quit(1 if problems else 0)
