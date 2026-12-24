class_name BuildingState
extends RefCounted
# How lived-in a building looks. `wear` (0 new .. 1 neglected) drives the surface shader; `condition` shows the layers the bake
# leaves in the model: a storm takes tiles and a stretch of fence until somebody mends it.

enum Condition { WHOLE, DAMAGED, MENDED }

const STEP := 0.25                          # wear levels; buildings of one level share materials

static var _levels: Dictionary = {}         # [material, level] -> ShaderMaterial


static func apply(model: Node, wear: float, condition: Condition = Condition.WHOLE) -> void:
	var level := clampi(roundi(wear / STEP), 0, roundi(1.0 / STEP))
	for node in model.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		for surface in mesh.mesh.get_surface_count():
			var base := mesh.mesh.surface_get_material(surface) as ShaderMaterial
			if base != null:
				mesh.set_surface_override_material(surface, _at_level(base, level))
		var title := str(mesh.name)
		if title.contains("layer_intact"):
			mesh.visible = condition != Condition.DAMAGED
		elif title.contains("layer_damage"):
			mesh.visible = condition == Condition.DAMAGED
		elif title.contains("layer_repair"):
			mesh.visible = condition == Condition.MENDED


static func _at_level(base: ShaderMaterial, level: int) -> ShaderMaterial:
	var key := [base, level]
	if not _levels.has(key):
		var material := base.duplicate() as ShaderMaterial
		material.set_shader_parameter("wear", level * STEP)
		_levels[key] = material
	return _levels[key]

