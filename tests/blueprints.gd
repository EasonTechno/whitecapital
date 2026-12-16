extends SceneTree

const F = preload("res://sim/factory.gd")
const B = preload("res://sim/blueprints.gd")
const C = preload("res://sim/catalog.gd")
const AT = Vector2i(20, 20)
var errors := 0


func check(ok: bool, why: String) -> void:
	if not ok:
		printerr("FAIL: ", why)
		errors += 1


func reject(sim, plan: Array, tile: Vector2i) -> void:
	var snapshot := var_to_bytes(sim.export_data())
	var revision: int = sim.revision
	check(not B.issue(sim, plan, tile).is_empty(), "validation missed invalid plan")
	check(not B.stamp(sim, plan, tile).is_empty(), "accepted invalid plan")
	check(sim.revision == revision and var_to_bytes(sim.export_data()) == snapshot, "partial stamp")


func test_preset(preset: Array, rot: int) -> void:
	var sim := F.new()
	var plan := B.transform(preset[3], rot)
	var cost := B.price(plan)
	check(B.transform(plan, -rot) == preset[3], "lossy rotation")
	if preset[1] > 0:
		sim.chapter = preset[1] - 1
		sim.money = 99999
		reject(sim, plan, AT)
	sim.chapter = preset[1]
	sim.money = cost - 1
	reject(sim, plan, AT)
	sim.money = cost
	var revision: int = sim.revision
	var err := B.stamp(sim, plan, AT)
	check(err.is_empty(), preset[0] + ": " + err)
	if not err.is_empty():
		return
	check(sim.money == 0 and sim.revision == revision + 1, "payment or graph rebuild")
	check(sim.offline == 0 and sim.sites[AT].k == "depot", preset[0] + " disconnected")
	var net := 0
	var external_inputs := {}
	for item in plan:
		var built: Dictionary = sim.sites[AT + item[0]]
		check(built.k == item[1] and built.r == item[2] and built.rot == item[3], "stamp mismatch")
		check(not sim.is_extractor(built.k), "preset depends on map")
		net += C.BUILD[built.k][2]
		if built.r != "":
			for key in C.RECIPES[built.r][2]:
				external_inputs[key] = 1000
	check(net <= 0, preset[0] + " underpowered")
	# 只补给外部物资，图纸内部的中间品必须由图上的机器自行供应。
	for item in plan:
		if item[2] != "" and item[1] != "recycler":
			for key in C.RECIPES[item[2]][3]:
				external_inputs.erase(key)
	sim.stock = external_inputs
	sim.advance(400)
	for item in plan:
		if item[2] != "":
			check(sim.sites[AT + item[0]].qty > 0, preset[0] + " blocked: " + item[2])
	sim.money = cost
	reject(sim, plan, AT)


func _init() -> void:
	for preset in B.PRESETS:
		for rot in 4:
			test_preset(preset, rot)
	var sim := F.new()
	var mine := B.capture(sim, Vector2i(-2, -1), Vector2i(-2, -1))
	check(mine == [[Vector2i.ZERO, "mine", "iron", 0]], "single-cell capture")
	var pair := B.capture(sim, Vector2i(-1, -1), Vector2i(-2, -1))
	check(pair.size() == 2 and pair.has([Vector2i.LEFT, "mine", "iron", 0]), "reverse capture")
	check(B.transform(pair, 1).has([Vector2i.DOWN, "mine", "iron", 1]), "quarter turn")
	reject(sim, mine, Vector2i(2, -1))
	reject(sim, pair, Vector2i(39, -40))
	reject(sim, B.PRESETS[0][3], Vector2i(-40, 0))
	reject(sim, [], AT)
	reject(sim, [null], AT)
	reject(sim, [[Vector2i.ZERO, "mine", "bogus", 0]], Vector2i(2, -1))
	var rail := [Vector2i.ZERO, "rail", "", 0]
	reject(sim, [rail, rail], AT)
	reject(sim, [rail, [Vector2i.LEFT, "rail", "", 0]], Vector2i(3, 0))
	check(B.stamp(sim, mine, Vector2i(2, 3)).is_empty(), "matching deposit")
	print("Blueprints: %d layouts × 4 orientations, %d failures" % [B.PRESETS.size(), errors])
	quit(0 if errors == 0 else 1)
