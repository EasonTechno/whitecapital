extends RefCounted
## 每件记录为 [相对格坐标, 设施 ID, 工艺 ID, 四分之一转角]。预制图以货站为原点。
const C = preload("res://sim/catalog.gd")

const CITY_PRESETS = [
	["风炉小站", 0, "送入铁矿，独立供电炼出生铁。左右留有扩线口。", [
		[Vector2i(0, 0), "depot", "", 0],
		[Vector2i(0, -1), "smelter", "pig", 0],
		[Vector2i(-1, 0), "rail", "", 0],
		[Vector2i(1, 0), "rail", "", 0],
		[Vector2i(-1, 1), "turbine", "", 0],
	]],
	["双炉轧钢线", 1, "铁矿与原煤入炉。两路钢坯分流到钢板、重轨和齿轮。", [
		[Vector2i(0, 0), "depot", "", 0],
		[Vector2i(-2, -1), "smelter", "pig", 0],
		[Vector2i(-1, -1), "smelter", "steel", 0],
		[Vector2i(0, -1), "turbine", "", 0],
		[Vector2i(1, -1), "smelter", "steel", 0],
		[Vector2i(2, -1), "smelter", "pig", 0],
		[Vector2i(-2, 0), "rail", "", 0],
		[Vector2i(-1, 0), "rail", "", 0],
		[Vector2i(1, 0), "rail", "", 0],
		[Vector2i(2, 0), "rail", "", 0],
		[Vector2i(-2, 1), "mill", "plate", 2],
		[Vector2i(-1, 1), "press", "gear", 2],
		[Vector2i(0, 1), "turbine", "", 0],
		[Vector2i(1, 1), "mill", "rail_stock", 2],
	]],
	["石灰搅拌场", 2, "从仓库取石灰石、原煤和原水，破碎、烧结后拌成混凝土。", [
		[Vector2i(0, 0), "depot", "", 0],
		[Vector2i(-1, -1), "washer", "gravel", 1],
		[Vector2i(0, -1), "rail", "", 0],
		[Vector2i(1, -1), "turbine", "", 0],
		[Vector2i(-1, 0), "kiln", "cement", 1],
		[Vector2i(1, 0), "assembler", "concrete", 3],
		[Vector2i(0, 1), "rail", "", 0],
		[Vector2i(1, 1), "assembler", "concrete", 3],
	]],
	["铜线研究所", 3, "用铜矿拉丝，一路绕线，一路搭配库存齿轮产出研究点。", [
		[Vector2i(0, 0), "depot", "", 0],
		[Vector2i(-1, -1), "smelter", "copper_bar", 0],
		[Vector2i(0, -1), "wire", "wire", 0],
		[Vector2i(1, -1), "turbine", "", 0],
		[Vector2i(-1, 0), "rail", "", 0],
		[Vector2i(1, 0), "rail", "", 0],
		[Vector2i(-1, 1), "wire", "coil", 2],
		[Vector2i(0, 1), "wire", "wire", 2],
		[Vector2i(1, 1), "lab", "science", 2],
	]],
	["主轴装配所", 4, "备齐钢坯、线圈、齿轮、钢板、轴承和润滑油，合装电机。", [
		[Vector2i(0, 0), "depot", "", 0],
		[Vector2i(-1, -1), "turbine", "", 0],
		[Vector2i(0, -1), "press", "shaft", 0],
		[Vector2i(1, -1), "motor", "rotor", 0],
		[Vector2i(-1, 0), "rail", "", 0],
		[Vector2i(1, 0), "rail", "", 0],
		[Vector2i(-1, 1), "motor", "stator", 2],
		[Vector2i(0, 1), "motor", "motor", 2],
		[Vector2i(1, 1), "turbine", "", 0],
	]],
	["分馏与绝缘", 5, "送入原油、原水、原煤与铜丝，制电缆并回收余头。另需石灰石制润滑油。", [
		[Vector2i(0, 0), "depot", "", 0],
		[Vector2i(-1, -2), "refinery", "distill", 1],
		[Vector2i(0, -2), "rail", "", 0],
		[Vector2i(1, -2), "turbine", "", 0],
		[Vector2i(-1, -1), "refinery", "lube", 0],
		[Vector2i(0, -1), "rail", "", 0],
		[Vector2i(1, -1), "chemical", "rubber", 0],
		[Vector2i(2, -1), "refinery", "distill", 0],
		[Vector2i(-1, 0), "rail", "", 0],
		[Vector2i(1, 0), "rail", "", 0],
		[Vector2i(2, 0), "rail", "", 0],
		[Vector2i(-1, 1), "refinery", "crack", 2],
		[Vector2i(0, 1), "turbine", "", 0],
		[Vector2i(1, 1), "wire", "cable", 2],
		[Vector2i(2, 1), "recycler", "rewind", 2],
	]],
	["晶圆电路街", 6, "备晶硅、纯水、层压板、电解铜、树脂、塑料、原煤、铜丝和玻璃，制作电路板。", [
		[Vector2i(0, 0), "depot", "", 0],
		[Vector2i(-2, -1), "turbine", "", 0],
		[Vector2i(-1, -1), "circuit", "wafer", 0],
		[Vector2i(0, -1), "circuit", "chip", 0],
		[Vector2i(1, -1), "turbine", "", 0],
		[Vector2i(2, -1), "circuit", "pcb", 0],
		[Vector2i(3, -1), "turbine", "", 0],
		[Vector2i(-2, 0), "rail", "", 0],
		[Vector2i(-1, 0), "rail", "", 0],
		[Vector2i(1, 0), "rail", "", 0],
		[Vector2i(2, 0), "rail", "", 0],
		[Vector2i(3, 0), "rail", "", 0],
		[Vector2i(-2, 1), "mill", "foil", 2],
		[Vector2i(-1, 1), "circuit", "resistor", 2],
		[Vector2i(0, 1), "circuit", "capacitor", 2],
		[Vector2i(1, 1), "circuit", "board", 2],
		[Vector2i(2, 1), "recycler", "metal_return", 2],
	]],
	["储能环线", 7, "原煤、树脂、纯水与铜箔制电芯。补入防护壳和电路板合装电池组。", [
		[Vector2i(0, 0), "depot", "", 0],
		[Vector2i(-1, -1), "turbine", "", 0],
		[Vector2i(0, -1), "kiln", "graphite", 0],
		[Vector2i(1, -1), "chemical", "electrolyte", 0],
		[Vector2i(2, -1), "turbine", "", 0],
		[Vector2i(-1, 0), "rail", "", 0],
		[Vector2i(1, 0), "rail", "", 0],
		[Vector2i(2, 0), "rail", "", 0],
		[Vector2i(-1, 1), "circuit", "cell", 2],
		[Vector2i(0, 1), "battery", "", 2],
		[Vector2i(1, 1), "recycler", "black_mass", 2],
		[Vector2i(2, 1), "assembler", "pack", 2],
	]],
	["天眼观测段", 8, "由石英和纯水磨制镜片，配合芯片、防护壳、晶圆、铜箔和电路板制传感器。", [
		[Vector2i(0, 0), "depot", "", 0],
		[Vector2i(-1, -1), "kiln", "optical", 0],
		[Vector2i(0, -1), "washer", "lens", 0],
		[Vector2i(1, -1), "turbine", "", 0],
		[Vector2i(-1, 0), "rail", "", 0],
		[Vector2i(1, 0), "rail", "", 0],
		[Vector2i(-1, 1), "assembler", "optic", 1],
		[Vector2i(0, 1), "rail", "", 0],
		[Vector2i(1, 1), "circuit", "transducer", 2],
		[Vector2i(-1, 2), "turbine", "", 0],
		[Vector2i(0, 2), "rail", "", 0],
		[Vector2i(1, 2), "circuit", "sensor", 3],
	]],
	["霜线冷机厂", 9, "装配散热排、阀组与换热器。需另送铜丝、钢管、铝材、机电件与传感器。", [
		[Vector2i(0, 0), "depot", "", 0],
		[Vector2i(-2, -1), "turbine", "", 0],
		[Vector2i(-1, -1), "mill", "fin", 0],
		[Vector2i(0, -1), "assembler", "radiator", 0],
		[Vector2i(1, -1), "press", "valve", 0],
		[Vector2i(2, -1), "turbine", "", 0],
		[Vector2i(-2, 0), "rail", "", 0],
		[Vector2i(-1, 0), "rail", "", 0],
		[Vector2i(1, 0), "rail", "", 0],
		[Vector2i(2, 0), "rail", "", 0],
		[Vector2i(-2, 1), "chemical", "refrigerant", 2],
		[Vector2i(-1, 1), "motor", "compressor", 2],
		[Vector2i(0, 1), "assembler", "exchanger", 2],
		[Vector2i(1, 1), "assembler", "cooler", 2],
	]],
	["云井总装坞", 10, "送入塔桅、风道、冷凝阵列的零部件及阀组和扫描仪，吊装云井。", [
		[Vector2i(0, 0), "depot", "", 0],
		[Vector2i(-1, -1), "turbine", "", 0],
		[Vector2i(0, -1), "shipyard", "mast", 0],
		[Vector2i(1, -1), "turbine", "", 0],
		[Vector2i(-1, 0), "rail", "", 0],
		[Vector2i(1, 0), "rail", "", 0],
		[Vector2i(2, 0), "rail", "", 0],
		[Vector2i(-1, 1), "shipyard", "condenser", 1],
		[Vector2i(0, 1), "rail", "", 0],
		[Vector2i(1, 1), "shipyard", "collector", 2],
		[Vector2i(2, 1), "turbine", "", 0],
		[Vector2i(-1, 2), "shipyard", "cyclone", 1],
		[Vector2i(0, 2), "rail", "", 0],
		[Vector2i(1, 2), "shipyard", "well", 3],
		[Vector2i(2, -1), "turbine", "", 0],
	]],
	["白都封顶台", 11, "连接上游生产区，研究所反演气象模型，五处船坞合拢气候塔。", [
		[Vector2i(0, 0), "depot", "", 0],
		[Vector2i(-1, -1), "turbine", "", 0],
		[Vector2i(0, -1), "lab", "forecast", 0],
		[Vector2i(1, -1), "shipyard", "core", 0],
		[Vector2i(2, -1), "turbine", "", 0],
		[Vector2i(-1, 0), "rail", "", 0],
		[Vector2i(1, 0), "rail", "", 0],
		[Vector2i(2, 0), "rail", "", 0],
		[Vector2i(-1, 1), "shipyard", "grid", 1],
		[Vector2i(0, 1), "rail", "", 0],
		[Vector2i(1, 1), "shipyard", "spine", 0],
		[Vector2i(2, 1), "shipyard", "tower", 0],
		[Vector2i(-1, 2), "turbine", "", 0],
		[Vector2i(0, 2), "rail", "", 0],
		[Vector2i(1, 2), "rail", "", 0],
		[Vector2i(2, 2), "rail", "", 0],
		[Vector2i(0, 3), "shipyard", "foundation", 2],
		[Vector2i(1, 3), "turbine", "", 0],
	]],
]


## Each side project includes a production module for each of its deliveries.
## Turn the recipe list into a two-sided yard and size wind power for peak load.
static var PRESETS := _all_plans()

static func _all_plans() -> Array:
	var result := CITY_PRESETS.duplicate()
	var kinds := C.BUILD.keys()
	var transitions := [0,3,9,15,21]
	var extras := [["zinc","steel_portal"],[],["bottle","roller"],["gasbag"]]
	for family in C.PROJECTS.size():
		var project: Array = C.PROJECTS[family]
		for stage_id in 4:
			var stage: Array = project[2][stage_id]
			var jobs := []
			for i in range(transitions[stage_id],transitions[stage_id+1]):
				var kind: String = kinds[(family+1)*21+i]
				for id in C.RECIPES:
					if C.RECIPES[id][0]==kind:
						jobs.append(id)
						break
			if stage_id==3:
				jobs.append_array(extras[family])
			var components := []
			var load_kw := 0
			for id in jobs:
				var kind: String = C.RECIPES[id][0]
				components.append([kind,id])
				load_kw += C.BUILD[kind][2]
			for i in ceili(float(load_kw)/abs(C.BUILD.turbine[2])):
				components.append(["turbine",""])
			var plan := [[Vector2i.ZERO,"depot","",0]]
			for j in components.size():
				var row := -1 if j%2==0 else 1
				# Place successive pairs on opposite sides of the common track.
				var col := floori(j*.5)-floori(components.size()*.25)
				if col!=0 and j%2==0:
					plan.append([Vector2i(col,0),"rail","",0])
				plan.append([Vector2i(col,row),components[j][0],components[j][1],0 if row==-1 else 2])
			var label := "%s  %02d" % [project[0],stage_id+1]
			result.append([label,stage[1],stage[0]+"。"+stage[4],plan])
	return result


## 包含首尾两格。倒向框选时同样保留第一次点击的锚点。
static func capture(sim, a: Vector2i, b: Vector2i) -> Array:
	var result := []
	var low := a.min(b)
	var high := a.max(b)
	for pos in sim.sites:
		if pos.clamp(low, high) == pos:
			var site: Dictionary = sim.sites[pos]
			result.append([pos - a, site.k, site.r, site.rot])
	return result


static func transform(plan: Array, rot: int) -> Array:
	var result := []
	var turns := posmod(rot, 4)
	for entry in plan:
		var pos: Vector2i = entry[0]
		for i in turns:
			pos = Vector2i(pos.y, -pos.x)
		result.append([pos, entry[1], entry[2], posmod(entry[3] + turns, 4)])
	return result


static func price(plan: Array) -> int:
	var total := 0
	for entry in plan:
		if entry is Array and entry.size() == 4 and C.BUILD.has(entry[1]):
			total += C.BUILD[entry[1]][1]
	return total


static func issue(sim, plan: Array, p: Vector2i) -> String:
	if plan.is_empty():
		return "图纸内没有设施"
	var occupied := {}
	for entry in plan:
		if not (entry is Array and entry.size() == 4 and entry[0] is Vector2i
				and entry[1] is String and entry[2] is String and entry[3] is int
				and entry[3] >= 0 and entry[3] < 4 and C.BUILD.has(entry[1])):
			return "图纸数据无效"
		var tile: Vector2i = p + entry[0]
		if occupied.has(tile):
			return "图纸内有设施重叠"
		occupied[tile] = true
		var kind: String = entry[1]
		var rid: String = entry[2]
		if not rid.is_empty() and not C.RECIPES.has(rid):
			return "图纸含未知工艺"
		var message: String = sim.allowed(kind, tile, rid)
		if not message.is_empty():
			return "%s %s · %s" % [C.BUILD[kind][0], tile, message]
	var cost := price(plan)
	if sim.money < cost:
		return "资金不足，还差 %d" % (cost - sim.money)
	return ""


## 先校验整张图纸，再一次扣款和重建路网。新机器不复制库存、进度或升级。
static func stamp(sim, plan: Array, p: Vector2i) -> String:
	var reason := issue(sim, plan, p)
	if not reason.is_empty():
		return reason
	for entry in plan:
		var tile: Vector2i = p + entry[0]
		var kind: String = entry[1]
		var rid: String = entry[2]
		if sim.is_extractor(kind):
			rid = sim.deposits[tile]
		elif rid.is_empty():
			var options: Array = sim.recipes(kind)
			if not options.is_empty():
				rid = options[0]
		sim._add(kind, tile, rid, entry[3])
	sim.money -= price(plan)
	sim.network()
	return ""
