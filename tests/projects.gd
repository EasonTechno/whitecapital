extends SceneTree
## 快速回归测试。真实建厂和生产见 production.gd。
## godot --headless --path . --script res://tests/projects.gd
const C = preload("res://sim/catalog.gd")
const Factory = preload("res://sim/factory.gd")
const Planner = preload("res://sim/planner.gd")
const FAMILIES = [
	"jawcrusher vibrascreen conebreaker ballmill classifier magnet flotation thickener filterpress pelletizer sinterbelt cokeoven arcsteel ladle caster forgehamm extruder railbend galvanizer cutbench shotblast",
	"lathe planer drillpress broach hobber grinder boringmill slotter threader springcoil turret shear wheelform stampline welder robohand balancer cmm cranebay bogie locomotive",
	"clarifier aerator membraneplant crystallizer centrifuge dryer mixer pulverizer glassmelt floatbath fiberdraw kneader calendar vulcanizer injection blowmold loom braider papermill printer packer",
	"dynbench transformer porcelain capacitor spotweld puller wiresaw lapping stepper bonder pickplace reflow pcbtest lensgrind vacuumcoater spectro interferometer heliostat tracker planetarium airship"
]
var errors := 0


func check(ok: bool, reason: String) -> void:
	if not ok:
		errors += 1
		printerr("Project check: ", reason)


func replay(stage: Array, family: PackedStringArray, final: bool) -> void:
	var chapter: int = stage[1]
	var targets: Dictionary = stage[2]
	var plan := Planner.plan(targets)
	var bag := {}
	var used := {}
	check(plan.missing.is_empty() and not plan.steps.is_empty(), stage[0] + " unproducible")
	for id in plan.steps:
		var r: Array = C.RECIPES[id]
		check(C.BUILD[r[0]][3] <= chapter and r[5] <= chapter, stage[0] + " locked: " + id)
		check(r[0] in family or C.BUILD.keys().find(r[0]) < 21, stage[0] + " cross-project dependency")
		for k in r[2]:
			bag[k] = bag.get(k, 0) - r[2][k]
			check(bag[k] >= 0, "%s insufficient %s" % [id, k])
		for k in r[3]:
			bag[k] = bag.get(k, 0) + r[3][k]
		used[r[0]] = true
	for k in targets:
		check(bag.get(k, 0) >= targets[k] and targets[k] > 0, "shortfall " + k)
	if final:
		for kind in family:
			check(used.has(kind), stage[0] + " never uses " + kind)
	print("%s: %d recipes, %d batches, %.0f machine-s" % [
		stage[0], plan.batches.size(), plan.steps.size(), plan.seconds])


func check_catalog() -> void:
	check(C.BUILD.size() == 105 and C.PROJECTS.size() == 4, "catalog size")
	for i in FAMILIES.size():
		var family := String(FAMILIES[i]).split(" ")
		var base := 21 * (i + 1)
		check(C.BUILD.keys().slice(base, base + 21) == Array(family), "building order")
		var stages: Array = C.PROJECTS[i][2]
		check(stages.size() == 4, "stage count")
		var prior := -1
		for j in stages.size():
			var stage: Array = stages[j]
			check(stage[1] > prior and stage[1] < C.CHAPTERS.size(), "stage order")
			prior = stage[1]
			replay(stage, family, j == stages.size() - 1)
	for id in C.RECIPES:
		var r: Array = C.RECIPES[id]
		check(r[4] > 0 and r[5] >= C.BUILD[r[0]][3], "recipe timing: " + id)
		for k in r[2]:
			var source := Planner.recipe_for(k)
			check(source != "" and C.RECIPES[source][5] <= r[5], "late ingredient: " + id)
	# 主线仍能用旧厂区完成，专机替代工艺只供手动选用。
	for chapter in C.CHAPTERS:
		for id in Planner.plan(chapter[2], {}, false).batches:
			check(C.BUILD.keys().find(C.RECIPES[id][0]) < 21, "main route changed: " + id)


func check_bonus(f, i: int) -> void:
	var mine := {"r": "iron", "k": "mine", "dist": 6, "lv": 0}
	var pump := {"r": "oil", "k": "pump", "dist": 6, "lv": 0}
	var smelter := {"r": "pig", "k": "smelter", "dist": 6, "lv": 0}
	var transit := 0.5 if i == 1 else 1.0
	var extraction := 1.25 if i == 0 else 1.0
	check(is_equal_approx(f.duration(mine), 6.0 / extraction + transit), "mine bonus")
	check(is_equal_approx(f.duration(pump), 9.0 / extraction + transit), "pump bonus")
	check(is_equal_approx(f.duration(smelter), 8.0 + transit), "rail bonus")
	check(f.unit_price("copper_bar") == (6 if i == 2 else 5), "price bonus")
	check(f.wind_kw() == (180 if i == 3 else 120), "wind bonus")


func settlements() -> void:
	for i in FAMILIES.size():
		var f := Factory.new()
		check(not f.handover(-1) and not f.handover(4), "invalid project")
		for j in 4:
			var stage: Array = C.PROJECTS[i][2][j]
			check(f.milestone(i) == stage, "wrong stage")
			f.chapter = stage[1]
			f.stock = {}
			check(not f.handover(i), "empty warehouse")
			f.transfer(stage[2], 1)
			f.chapter -= 1
			var budget := f.money
			check(not f.handover(i) and f.have(stage[2]) and f.money == budget, "early reward")
			f.chapter += 1
			check(f.handover(i) and f.projects[i] == j + 1, "handover " + stage[0])
			check(f.money == budget + stage[3] and not f.have(stage[2]), "wrong payment")
			check_bonus(f, i if j == 3 else -1)
		var paid := f.money
		f.transfer(C.PROJECTS[i][2][-1][2], 1)
		check(not f.handover(i) and f.milestone(i).is_empty() and paid == f.money, "paid twice")
		if i == 2:
			f.stock = {"copper_bar": 3}
			f.reserves = {"copper_bar": 1}
			f.advance(1.0)
			check(f.money == paid + 12 and f.sell("copper_bar", 1) == 6, "sale bonus")
		if i == 3:
			f.upgrades.append(5)
			f.tick()
			check(f.wind_kw() == 270 and is_equal_approx(f.supply, 270.0), "wind research")


func saves() -> void:
	var file := "user://projects-%d.wcs" % OS.get_process_id()
	var f := Factory.new()
	f.advance(3.5)
	# v0.1 存档版本号为 1，不含 projects，恢复后仍要继续进行中的生产。
	var old := f.export_data()
	old.erase("projects")
	var out := FileAccess.open(file, FileAccess.WRITE)
	if not out:
		check(false, "save path unavailable")
		return
	out.store_buffer(var_to_bytes(old))
	out.close()
	var restored = Factory.read_from(file)
	check(restored != null and restored.projects == [0, 0, 0, 0], "migration")
	if restored:
		f.advance(44.0)
		restored.advance(44.0)
		check(f.stock == restored.stock and f.made == restored.made, "legacy resume")
		restored.projects = [1, 4, 2, 3]
		check(restored.save_to(file), "project save")
		var reopened = Factory.read_from(file)
		check(reopened != null and reopened.projects == [1, 4, 2, 3], "project progress")
		if reopened:
			check_bonus(reopened, 1)
	for path in [file, file + ".bak", file + ".tmp"]:
		if FileAccess.file_exists(path):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(path))


func _init() -> void:
	check_catalog()
	settlements()
	saves()
	print("Projects: %d failures" % errors)
	quit(0 if errors == 0 else 1)
