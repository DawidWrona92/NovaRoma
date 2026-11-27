extends SceneTree


func _initialize() -> void:
	call_deferred("_check")


func _check() -> void:
	var scene := preload("res://view/painted_reference.tscn").instantiate()
	root.add_child(scene)
	await process_frame

	var textured := 0
	var ground_textures := 0
	for mesh_node in scene.get_node("Assets").find_children("*", "MeshInstance3D", true, false):
		for surface in mesh_node.mesh.get_surface_count():
			var material := mesh_node.mesh.surface_get_material(surface) as StandardMaterial3D
			if material != null and material.albedo_texture != null:
				textured += 1
				if str(mesh_node.name).begins_with("terrain_"):
					ground_textures += 1
	if textured < 6 or ground_textures < 1:
		push_error("Brak wymaganych tekstur albedo GLB.")
		quit(1)
		return

	var args := OS.get_cmdline_user_args()
	if not args.is_empty():
		await RenderingServer.frame_post_draw
		var image := root.get_texture().get_image()
		if image == null or image.is_empty() or image.save_png(args[0]) != OK:
			push_error("Nie można zapisać renderu Painted RTS.")
			quit(1)
			return
	print("Painted RTS: %d powierzchni z teksturami, w tym %d terenu" % [textured, ground_textures])
	quit()
