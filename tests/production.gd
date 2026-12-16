extends SceneTree
## 可独立运行的城市工程集成测试。模拟通关后拆回重建的厂区，本金取主线报酬总额。
## 全程使用货轨、矿层、实际开工、供电和交付；不填充原料、半成品或成品库存。
## godot --headless --path . --script res://tests/production.gd
const Factory = preload("res://sim/factory.gd")
const C = preload("res://sim/catalog.gd")
const Planner = preload("res://sim/planner.gd")

var city := Factory.new()
var plots := []
var operated := {}
var failed := false


func check(ok: bool, where: String) -> void:
	if not ok:
		printerr("Production: ", where)
		failed = true


func place(kind: String, p: Vector2i) -> void:
	var issue := city.build(kind, p)
	check(issue == "", "%s at %s: %s" % [kind, p, issue])


func add_workshop(kind: String) -> void:
	if plots.is_empty():
		check(false, "no plot for " + kind)
		return
	place(kind, plots.pop_back())


func build_yard() -> void:
	city.chapter = C.CHAPTERS.size()
	for chapter in C.CHAPTERS:
		city.money += chapter[3]
	for x in range(-8, 10):
		if not city.sites.has(Vector2i(x, 0)):
			place("rail", Vector2i(x, 0))
	for z in range(-5, 15):
		if z != 0:
			place("rail", Vector2i(-8, z))
		if z in [-5, -2, 2, 5, 8, 11, 14]:
			for x in range(-7, 10):
				place("rail", Vector2i(x, z))
	for p in [Vector2i(2, -1), Vector2i(-3, 1), Vector2i(0, 3), Vector2i(3, 1),
			Vector2i(-2, -3), Vector2i(3, -3), Vector2i(4, 3), Vector2i(2, 3)]:
		place(C.RECIPES[city.deposits[p]][0], p)
	for z in range(-6, 16):
		for x in range(-7, 10):
			var p := Vector2i(x, z)
			if city.sites.has(p) or city.deposits.has(p):
				continue
			for d in Factory.D:
				if city.sites.has(p + d) and city.sites[p + d].k == "rail":
					plots.append(p)
					break
	plots.sort_custom(func(a, b): return a.length_squared() > b.length_squared())


func expand(plan: Dictionary) -> void:
	var seconds := {}
	for pair in plan.runs:
		var r: Array = C.RECIPES[pair[0]]
		if not city.is_extractor(r[0]):
			seconds[r[0]] = seconds.get(r[0], 0) + pair[1] * r[4]
	for kind in seconds:
		var wanted := ceili(seconds[kind] / 550.0)
		for i in range(city.count_kind(kind), wanted):
			add_workshop(kind)
	var kw := 0
	for b in city.sites.values():
		kw += maxi(0, C.BUILD[b.k][2])
	for i in range(city.count_kind("turbine"), ceili(float(kw) / city.wind_kw())):
		add_workshop("turbine")
	check(city.offline == 0 and city.money >= 0, "yard not connected or in debt")


func fulfill(i: int) -> void:
	var stage := city.milestone(i)
	var plan := Planner.plan(stage[2], city.stock, false)
	check(plan.missing.is_empty(), stage[0] + " missing input")
	expand(plan)
	if failed:
		return
	city.schedule(plan.batches)
	var start := city.elapsed
	while not city.have(stage[2]):
		city.advance(5.0)
		if city.elapsed - start > 10000:
			check(false, "timeout %s %s" % [stage[0], city.order])
			return
	check(city.order.is_empty(), stage[0] + " pending batches")
	var earned := city.money
	check(city.handover(i), stage[0] + " handover failed")
	check(city.money == earned + stage[3], stage[0] + " settlement")
	check(city.chapter == C.CHAPTERS.size(), "main campaign changed")
	for building in city.sites.values():
		if building.qty > 0:
			operated[building.k] = true
	print("%s / %s: %.0f s, %d sites, %d credits" % [
		C.PROJECTS[i][0], stage[0], city.elapsed - start, city.sites.size(), city.money])


func reclaim(kind_list: Array) -> void:
	# 回收这一组专机，给下一片工区留出靠近货站的地块。
	for tile in city.sites.keys():
		if city.sites[tile].k in kind_list:
			check(city.remove(tile).is_empty(), "plant removal")
			plots.append(tile)


func _init() -> void:
	var wall := Time.get_ticks_msec()
	build_yard()
	for i in C.PROJECTS.size():
		for j in C.PROJECTS[i][2].size():
			fulfill(i)
			if failed:
				quit(1)
				return
		check(city.milestone(i).is_empty() and not city.handover(i), "duplicate project")
		var family := C.BUILD.keys().slice(21 * (i + 1), 21 * (i + 2))
		for kind in family:
			check(operated.has(kind), "never used: " + kind)
		reclaim(family)
	check(city.projects == [4, 4, 4, 4], "incomplete city")
	check(city.made.get("steel_portal") == 48 and city.made.get("express") == 16 and
			city.made.get("press_bundle") == 120 and city.made.get("cloudship") == 12,
			"wrong final quantities")
	print("16 stages, %.0f simulated s, wall %.2f s, failed=%s" % [
			city.elapsed, (Time.get_ticks_msec() - wall) * .001, failed])
	quit(1 if failed else 0)
