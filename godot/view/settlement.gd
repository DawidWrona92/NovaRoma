extends Node3D

const PAN_LIMIT := 12.0
const MIN_ZOOM := 9.0
const MAX_ZOOM := 27.0

@export_file("*.glb") var asset_path := "res://generated/settlement.glb"

@onready var camera: Camera3D = $CameraRig/Camera
@onready var camera_rig: Node3D = $CameraRig


func _ready() -> void:
	if ResourceLoader.exists(asset_path, "PackedScene"):
		var settlement := load(asset_path) as PackedScene
		if settlement != null:
			var model := settlement.instantiate()
			for mesh_node in model.find_children("*", "MeshInstance3D", true, false):
				for surface in mesh_node.mesh.get_surface_count():
					var material := mesh_node.mesh.surface_get_material(surface) as StandardMaterial3D
					if material != null and material.resource_name.begins_with("nova_ground_"):
						material.vertex_color_use_as_albedo = true
			$Assets.add_child(model)
			return

	var message := "Brakuje osady. Wygeneruj i zaimportuj GLB według README_PC.md."
	$Interface/Controls.text = message
	push_error(message)


func _process(delta: float) -> void:
	var input := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	if input.is_zero_approx():
		return

	var right := camera.global_transform.basis.x
	var back := camera.global_transform.basis.z
	back.y = 0.0
	var movement := right * input.x + back.normalized() * input.y
	camera_rig.position += movement * camera.size * 0.65 * delta
	camera_rig.position.x = clampf(camera_rig.position.x, -PAN_LIMIT, PAN_LIMIT)
	camera_rig.position.z = clampf(camera_rig.position.z, -PAN_LIMIT, PAN_LIMIT)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed:
		match event.button_index:
			MOUSE_BUTTON_WHEEL_UP:
				camera.size = maxf(MIN_ZOOM, camera.size / 1.12)
			MOUSE_BUTTON_WHEEL_DOWN:
				camera.size = minf(MAX_ZOOM, camera.size * 1.12)
