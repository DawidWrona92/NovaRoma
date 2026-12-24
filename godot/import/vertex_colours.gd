@tool
extends EditorScenePostImport
## glTF stores vertex colours linear; the Compatibility renderer shows them as they are (too dark). Store them as sRGB and say so on
## the material: then both renderers draw them right. Walls, timber and roofs then get res://shaders/wear.gdshader (moss, streaks,
## dirt; see view/building_state.gd). Set as the default import script of scenes in project.godot.

const WEAR := preload("res://shaders/wear.gdshader")
# start of a material's name -> kind of surface in the shader; anything else (hides, cloth, plants, ground) stays as it is
const KINDS := {"stone": 0, "brick": 1, "plaster": 1, "mud": 1, "wood": 2, "plank": 2, "log": 2, "stake": 2, "wicker": 2, "door": 2,
		"shingle": 3, "roof": 3, "straw": 4, "thatch": 4}


func _post_import(scene: Node) -> Object:
	_convert(scene, {})
	_weather(scene, {}, get_source_file().contains("/saracens/"))
	return scene


func _weather(node: Node, made: Dictionary, dry: bool) -> void:
	if node is MeshInstance3D and node.mesh is ArrayMesh:
		var mesh: ArrayMesh = node.mesh
		var fresh := str(node.name).contains("layer_repair")
		for i in mesh.get_surface_count():
			var material := mesh.surface_get_material(i) as StandardMaterial3D
			var kind := _kind(material)
			if kind < 0:
				continue
			var key := [material, fresh]
			if not made.has(key):
				var shaded := ShaderMaterial.new()
				shaded.resource_name = material.resource_name
				shaded.shader = WEAR
				if material.albedo_texture != null:
					shaded.set_shader_parameter("albedo_tex", material.albedo_texture)
				shaded.set_shader_parameter("albedo", material.albedo_color)
				shaded.set_shader_parameter("roughness_value", material.roughness)
				shaded.set_shader_parameter("kind", kind)
				shaded.set_shader_parameter("dry", dry)
				shaded.set_shader_parameter("fresh", fresh)
				made[key] = shaded
			mesh.surface_set_material(i, made[key])
	for child in node.get_children():
		_weather(child, made, dry)


func _kind(material: StandardMaterial3D) -> int:
	if material == null or material.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED or material.emission_enabled \
			or material.metallic > 0.0 or not material.vertex_color_use_as_albedo:
		return -1
	for start in KINDS:
		if material.resource_name.begins_with(start):
			return KINDS[start]
	return -1


func _convert(node: Node, done: Dictionary) -> void:
	if node is MeshInstance3D or node is ImporterMeshInstance3D:
		var mesh = node.mesh
		if mesh != null and not done.has(mesh):
			done[mesh] = true
			_convert_mesh(mesh)
	for child in node.get_children():
		_convert(child, done)


func _convert_mesh(mesh) -> void:
	var importer := mesh is ImporterMesh
	var surfaces := []
	for i in mesh.get_surface_count():
		var arrays: Array = mesh.get_surface_arrays(i) if importer else mesh.surface_get_arrays(i)
		var material: Material = mesh.get_surface_material(i) if importer else mesh.surface_get_material(i)
		var colours = arrays[Mesh.ARRAY_COLOR]
		if colours != null and material is BaseMaterial3D and material.vertex_color_use_as_albedo:
			for j in colours.size():
				colours[j] = colours[j].linear_to_srgb()
			arrays[Mesh.ARRAY_COLOR] = colours
			material.vertex_color_is_srgb = true
		var title: String = mesh.get_surface_name(i) if importer else mesh.surface_get_name(i)
		surfaces.append([arrays, material, title])
	if importer:
		mesh.clear()
		for s in surfaces:
			mesh.add_surface(Mesh.PRIMITIVE_TRIANGLES, s[0], [], {}, s[1], s[2])
	else:
		# The shadow mesh the importer built belongs to the compressed surfaces we are about to replace; left in place it casts
		# only scraps of shadow. Without it the shadow pass draws the mesh itself.
		mesh.shadow_mesh = null
		mesh.clear_surfaces()
		for s in surfaces:
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, s[0])
			mesh.surface_set_material(mesh.get_surface_count() - 1, s[1])
			mesh.surface_set_name(mesh.get_surface_count() - 1, s[2])
