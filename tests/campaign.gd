extends SceneTree
## 用真实铁路、资金、矿层、委托排程和固定时间步完成整场游戏。
## godot --headless --path . --script res://tests/campaign.gd
const Factory = preload("res://sim/factory.gd")
const Planner = preload("res://sim/planner.gd")
const C = preload("res://sim/catalog.gd")
const LOAD_PER_MACHINE = [100, 180, 180, 180, 500, 420, 600, 800, 1100, 1200, 2200, 3600]
const UPGRADE_AT = {3: [0, 1], 4: [2], 5: [3], 7: [5, 6], 9: [7]}

var sim := Factory.new()
var plots: Array[Vector2i] = []
var failed := false


func fail(reason: String) -> void:
	failed = true
	printerr("Chapter %d at %.1fs: %s" % [sim.chapter + 1, sim.elapsed, reason])


func place(kind: String, tile: Vector2i, recipe := "") -> void:
	if failed:
		return
	var err := sim.build(kind, tile, recipe)
	if not err.is_empty():
		fail("build %s %s %s: %s, cash=%d" % [kind, recipe, tile, err, sim.money])


func add_plant(kind: String) -> void:
	if plots.is_empty():
		fail("no space")
		return
	place(kind, plots.pop_back())


func build_rail_yard() -> void:
	# 在既有车站旁接一条南北货线，支线两边预留生产用地。
	for y in range(-5, 18):
		place("rail", Vector2i(-6, y))
	for y in [0, -2, 2, -5, 5, 8, 11, 14, 17]:
		for x in range(-5, 11):
			var p := Vector2i(x, y)
			if not sim.sites.has(p):
				place("rail", p)
	for y in range(-6, 19):
		for x in range(-5, 11):
			var p := Vector2i(x, y)
			if sim.sites.has(p) or sim.deposits.has(p):
				continue
			var distance := 100
			for d in Factory.D:
				if sim.sites.has(p + d) and sim.sites[p + d].k == "rail":
					distance = mini(distance, sim.sites[p + d].dist)
			if distance < 100:
				plots.append(p)
	plots.sort_custom(func(a, b): return a.length_squared() > b.length_squared())


func expand_factory(chapter: int) -> void:
	if chapter == 1:
		build_rail_yard()
	# 每种资源从地图的已勘探矿层开采，禁止测试注入任何原料。
	for p in [Vector2i(2, -1), Vector2i(-3, 1), Vector2i(0, 3), Vector2i(3, 1),
			Vector2i(-2, -3), Vector2i(3, -3), Vector2i(4, 3)]:
		var ore: String = sim.deposits[p]
		var r: Array = C.RECIPES[ore]
		if r[5] <= chapter and not sim.sites.has(p):
			place(r[0], p, ore)

	# 用计划的基础机时决定并行规模，扩建费全部来自初始资金和已结算的主线报酬。
	var plan := Planner.plan(sim.goal()[2], sim.stock, false)
	var load_by_kind := {}
	for run in plan.runs:
		var r: Array = C.RECIPES[run[0]]
		if not sim.is_extractor(r[0]):
			load_by_kind[r[0]] = load_by_kind.get(r[0], 0) + run[1] * r[4]
	for kind in load_by_kind:
		var desired := ceili(float(load_by_kind[kind]) / LOAD_PER_MACHINE[chapter])
		for i in range(sim.count_kind(kind), desired):
			add_plant(kind)
	var peak := 0
	for building in sim.sites.values():
		peak += maxi(0, C.BUILD[building.k][2])
	var turbine_kw := 180 if 5 in sim.upgrades else 120
	for i in range(sim.count_kind("turbine"), ceili(float(peak) / turbine_kw)):
		add_plant("turbine")
	if sim.money < 0 or sim.offline != 0:
		fail("invalid network or debt")


func produce(targets: Dictionary) -> void:
	if failed:
		return
	var plan := Planner.plan(targets, sim.stock, false)
	if not plan.missing.is_empty():
		fail("missing: %s" % plan.missing)
		return
	sim.schedule(plan.batches)
	var start := sim.elapsed
	while not sim.have(targets):
		sim.advance(5.0)
		if sim.elapsed - start > 12000:
			fail("deadlock: targets=%s order=%s stock=%s" % [targets, sim.order, sim.stock])
			return
	if not sim.order.is_empty():
		fail("unassigned batches: %s" % sim.order)


func _init() -> void:
	var wall := Time.get_ticks_msec()
	for chapter in C.CHAPTERS.size():
		var start := sim.elapsed
		expand_factory(chapter)
		for i in UPGRADE_AT.get(chapter, []):
			produce(Factory.UPGRADES[i][2])
			if failed or not sim.research(i):
				fail("research %d" % i)
				break
		produce(sim.goal()[2])
		if failed or not sim.deliver() or sim.chapter != chapter + 1:
			fail("delivery")
			break
		print("%02d %s: %.0fs, sites %d, cash %d, wall %.2fs" % [
			chapter + 1, C.CHAPTERS[chapter][0], sim.elapsed - start, sim.sites.size(),
			sim.money, (Time.get_ticks_msec() - wall) * .001])
	var towers: int = C.CHAPTERS[-1][2].tower
	if sim.made.get("tower", 0) != towers or sim.chapter != C.CHAPTERS.size() or sim.deliver():
		fail("incomplete campaign or duplicate reward")
	print("Campaign: %d towers in %.0f simulation seconds" % [sim.made.get("tower", 0), sim.elapsed])
	quit(1 if failed else 0)
