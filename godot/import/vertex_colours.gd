@tool
extends EditorScenePostImport
## glTF stores vertex colours linear; the Compatibility renderer shows them as they are (too dark). Store them as sRGB and say so on
## the material: then both renderers draw them right. Set as the default import script of scenes in project.godot.


func _post_import(scene: Node) -> Object:
	_convert(scene, {})
	return scene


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
