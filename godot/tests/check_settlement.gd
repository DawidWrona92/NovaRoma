extends SceneTree


func _initialize() -> void:
	call_deferred("_check")


func _check() -> void:
	var scene := load(ProjectSettings.get_setting("application/run/main_scene")) as PackedScene
	var settlement := scene.instantiate()
	root.add_child(settlement)
	await process_frame

	var meshes := settlement.get_node("Assets").find_children("*", "MeshInstance3D", true, false)
	var camera := root.get_camera_3d()
	if meshes.is_empty() or camera == null or camera.projection != Camera3D.PROJECTION_ORTHOGONAL:
		_fail("Brak siatek GLB lub kamery ortograficznej.")
		return

	var ground_materials := {}
	for mesh_node in meshes:
		for surface in mesh_node.mesh.get_surface_count():
			var material := mesh_node.mesh.surface_get_material(surface) as StandardMaterial3D
			if material != null and material.resource_name.begins_with("nova_ground_"):
				if not material.vertex_color_use_as_albedo:
					_fail("Godot nie używa kolorów terenu z GLB.")
					return
				ground_materials[material.resource_name] = true
	if ground_materials.size() < 2:
		_fail("Brakuje wariantów materiału terenu i drogi.")
		return

	var initial_position := camera.global_position
	var rig := camera.get_parent() as Node3D
	var initial_rig_position := rig.position
	Input.action_press("ui_right")
	# Wait for a complete process tick after pressing the action.
	await process_frame
	await process_frame
	Input.action_release("ui_right")
	if camera.global_position.is_equal_approx(initial_position):
		_fail("Sterowanie nie przesunęło kamery.")
		return

	var initial_zoom := camera.size
	var wheel := InputEventMouseButton.new()
	wheel.button_index = MOUSE_BUTTON_WHEEL_UP
	wheel.pressed = true
	Input.parse_input_event(wheel)
	await process_frame
	if camera.size >= initial_zoom:
		_fail("Rolka nie przybliżyła kamery.")
		return

	var args := OS.get_cmdline_user_args()
	if not args.is_empty():
		rig.position = initial_rig_position
		camera.size = initial_zoom
		await process_frame
		await RenderingServer.frame_post_draw
		var image := root.get_texture().get_image()
		if image == null or image.is_empty() or image.save_png(args[0]) != OK:
			_fail("Nie udało się zapisać obrazu osady.")
			return

	print("OK: %d instancji siatki, kamera ortograficzna, przesuwanie i zbliżenie." % meshes.size())
	quit()


func _fail(message: String) -> void:
	push_error(message)
	quit(1)
