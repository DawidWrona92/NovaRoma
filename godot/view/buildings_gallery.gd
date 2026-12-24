extends Node3D
# Gallery of every baked building (data/buildings.json + generated/buildings/). One row block per nation.
# Arrows: camera, wheel: zoom, keys 1-4: jump to a nation. Z: new / lived in / neglected, B: storm damage, N: mended.

const COLUMNS := 6
const CELL := 15.0
const BLOCK_GAP := 12.0

@onready var camera: Camera3D = $CameraRig/Camera
@onready var camera_rig: Node3D = $CameraRig

var anchors: Array[Vector3] = []
var shown: Array[Dictionary] = []          # {model, hash}
var wear_step := 1                         # 0 new, 1 lived in, 2 neglected
var condition := -1                        # -1: some buildings damaged, else BuildingState.Condition for all


static func load_glb(path: String) -> Node3D:
	# The imported scene, as the game uses it: shared textures once, colours fixed by res://import/vertex_colours.gd.
	if not ResourceLoader.exists(path):
		return null
	var scene := load(path) as PackedScene
	return null if scene == null else scene.instantiate() as Node3D


func _ready() -> void:
	var manifest: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/buildings.json"))
	var missing := 0
	var top := 0.0
	for nation in manifest["nations"]:
		var models: Dictionary = manifest["nations"][nation]
		var index := 0
		anchors.append(Vector3(CELL * (COLUMNS - 1) * 0.5, 0.0, top + CELL))
		for id in models:
			var record: Dictionary = models[id]
			var at := Vector3((index % COLUMNS) * CELL, 0.0, top + (index / COLUMNS) * CELL)
			index += 1
			var model := load_glb("res://" + str(record["glb"]))
			if model == null:
				missing += 1
				continue
			model.position = at
			$Assets.add_child(model)
			shown.append({"model": model, "hash": absi(hash("%s/%s" % [nation, id]))})
			var label := Label3D.new()
			label.text = "%s · %s" % [record["name"], id]
			label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			label.pixel_size = 0.02
			label.position = at + Vector3(0.0, 0.3, float(record["tiles"][1]) * float(manifest["tile_m"]) * 0.5 + 0.6)
			$Assets.add_child(label)
		top += ceilf(float(models.size()) / COLUMNS) * CELL + BLOCK_GAP
	if missing > 0:
		$Interface/Controls.text = "Brak %d modeli GLB: python tools/painted-rts/buildings.py --glb --jobs 4, potem godot --headless --path godot --import" % missing
	_show_state()
	_jump(0)


func _show_state() -> void:
	for entry in shown:
		var mixed: int = entry["hash"]
		var wear: float = [0.0, [0.25, 0.5, 0.75][mixed % 3], 1.0][wear_step]
		var state := condition
		if state < 0:
			state = BuildingState.Condition.DAMAGED if mixed % 3 == 0 else BuildingState.Condition.WHOLE
		BuildingState.apply(entry["model"], wear, state)


func _jump(nation: int) -> void:
	if nation < anchors.size():
		camera_rig.position = anchors[nation]


func _process(delta: float) -> void:
	var input := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	if input.is_zero_approx():
		return
	var right := camera.global_transform.basis.x
	var back := camera.global_transform.basis.z
	back.y = 0.0
	camera_rig.position += (right * input.x + back.normalized() * input.y) * camera.size * 0.65 * delta


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and event.keycode >= KEY_1 and event.keycode <= KEY_4:
		_jump(event.keycode - KEY_1)
	elif event is InputEventKey and event.pressed and event.keycode == KEY_Z:
		wear_step = (wear_step + 1) % 3
		_show_state()
	elif event is InputEventKey and event.pressed and (event.keycode == KEY_B or event.keycode == KEY_N):
		var wanted := BuildingState.Condition.DAMAGED if event.keycode == KEY_B else BuildingState.Condition.MENDED
		condition = -1 if condition == wanted else wanted
		_show_state()
	elif event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			camera.size = maxf(8.0, camera.size / 1.12)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			camera.size = minf(200.0, camera.size * 1.12)
