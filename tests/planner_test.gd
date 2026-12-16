extends SceneTree
## 运行：godot --headless --path . --script res://tests/planner_test.gd
const C = preload("res://sim/catalog.gd")
const P = preload("res://sim/planner.gd")

var errors := 0


func check(passed: bool, reason: String) -> void:
	if not passed:
		errors += 1
		printerr("FAIL: ", reason)


# 独立逐批回放，先扣输入再收产出，任何时点都不可透支。
func replay(targets: Dictionary, chapter: int, stock: Dictionary = {}) -> Dictionary:
	var start := stock.duplicate()
	var order := targets.duplicate()
	var plan := P.plan(targets, stock)
	check(stock == start and targets == order, "inputs mutated")
	check(plan.missing.is_empty(), "unreachable %s" % plan.missing)
	var inventory := stock.duplicate()
	var seconds := 0.0
	var energy := 0.0
	var counts := {}
	var extracted := {}
	var runs := []
	var last := ""
	for id in plan.steps:
		var r: Array = C.RECIPES[id]
		check(r[5] <= chapter and C.BUILD[r[0]][3] <= chapter, "locked: " + id)
		if id != last:
			runs.append([id, 0])
			last = id
		runs[-1][1] += 1
		counts[id] = counts.get(id, 0) + 1
		seconds += r[4]
		energy += r[4] * C.BUILD[r[0]][2]
		for item in r[2]:
			inventory[item] = inventory.get(item, 0) - r[2][item]
			check(inventory[item] >= 0, id + ": overdraw " + item)
		for item in r[3]:
			inventory[item] = inventory.get(item, 0) + r[3][item]
			if r[2].is_empty():
				extracted[item] = extracted.get(item, 0) + r[3][item]
	for item in targets:
		inventory[item] = inventory.get(item, 0) - targets[item]
		check(inventory[item] >= 0, "delivery shortage: " + item)
	for item in inventory.keys():
		if inventory[item] == 0:
			inventory.erase(item)
	check(plan.surplus == inventory, "inventory mismatch")
	check(plan.batches == counts and plan.runs == runs, "batch totals")
	check(plan.raw == extracted, "extraction totals")
	check(plan.seconds == seconds and plan.power == energy, "machine time or energy")
	return plan


func _init() -> void:
	check(C.CHAPTERS.size() == 12, "chapter count")
	var carry := {}
	for i in C.CHAPTERS.size():
		var chapter: Array = C.CHAPTERS[i]
		var report := replay(chapter[2], i)
		print("%02d %s: %d recipes, %d batches, %.0f machine-s" % [
			i + 1, chapter[0], report.batches.size(), report.steps.size(), report.seconds])
		carry = replay(chapter[2], i, carry).surplus

	for item in C.GOODS:
		var earliest := C.CHAPTERS.size()
		for r in C.RECIPES.values():
			if r[3].has(item):
				earliest = mini(earliest, maxi(r[5], C.BUILD[r[0]][3]))
		check(P.recipe_for(item) != "", "no source for " + item)
		replay({item: 1}, earliest)
	check(P.recipe_for("unknown") == "", "unknown producer")
	check(P.plan({"unknown": 6}, {"unknown": 2}).missing == {"unknown": 4}, "missing")
	check(replay({"pig": 12}, 0, {"pig": 12, "coal": 6}).steps.is_empty(), "ready stock")
	var early := replay({"pig": 12}, 0, {"iron": 4, "pig": 4})
	check(early.batches == {"iron": 2, "pig": 3}, "rounding and stock")
	check(early.surplus == {"pig": 1}, "leftover pig")
	check(early.raw == {"iron": 8}, "new extraction")
	var oil := replay({"heavy": 5, "naphtha": 8}, 4)
	check(oil.batches.distill == 3, "shared distillation")
	check(oil.surplus == {"heavy": 1, "naphtha": 1}, "shared outputs")
	var slag := replay({"slag": 1, "copper_bar": 3}, 3)
	check(not slag.batches.has("steel"), "use copper slag first")
	var gravel := replay({"concrete": 10, "iron_conc": 4}, 2)
	check(gravel.batches.gravel == 1, "wet screening byproduct")
	var tower := replay({"tower": 1}, 11)
	print("Single tower: %d recipes, %d batches, %.0f machine-s, %.0f kJ, %s" % [
		tower.batches.size(), tower.steps.size(), tower.seconds, tower.power, tower.raw])
	check(tower.batches.size() > 50, "tower dependency depth")
	var compact := P.plan({"tower": 1}, {}, false)
	check(compact.steps.is_empty() and compact.runs == tower.runs, "compact mode")
	print("Planner tests: %d failures" % errors)
	quit(0 if errors == 0 else 1)
