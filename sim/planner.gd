extends RefCounted
## 按整批倒排计划。机器秒和净耗电量按基础工艺计算，未计入并行、改良和运输。
const C = preload("res://sim/catalog.gd")

static var _producer: Dictionary = {}
static var _order: Array[String] = []


static func recipe_for(item: String) -> String:
	if _order.is_empty():
		_compile()
	return _producer.get(item, "")


# 先选最早能用的工艺，同章优先主产物，再按图册顺序。回收线不会顶替原生线。
static func _compile() -> void:
	var rank := {}
	for id in C.RECIPES:
		var r: Array = C.RECIPES[id]
		var priority := 2 * maxi(r[5], C.BUILD[r[0]][3])
		for item in r[3]:
			if not rank.has(item) or priority < rank[item]:
				_producer[item] = id
				rank[item] = priority
			priority = priority | 1

	# 同一物料还可能来自另一条线的副产物（例如湿选的骨料）。
	# 尽量将其安排在消耗方之前，以便倒排时抵扣；不能因副产物形成循环。
	var pending := {}
	var sources := {}
	for id in _producer.values():
		if pending.has(id):
			continue
		pending[id] = true
		for item in C.RECIPES[id][3]:
			if not sources.has(item):
				sources[item] = []
			sources[item].append(id)
	while not pending.is_empty():
		var previous := pending.size()
		for id in pending.keys():
			if _ready(id, pending, sources):
				_order.append(id)
				pending.erase(id)
		if previous == pending.size():
			for id in pending:
				if _ready(id, pending, {}):
					_order.append(id)
					pending.erase(id)
					break
			if previous == pending.size():
				# 主工艺自身有环时，剩余需求由 missing 报告。
				break


static func _ready(id: String, pending: Dictionary, sources: Dictionary) -> bool:
	for item in C.RECIPES[id][2]:
		if pending.has(_producer.get(item, "")):
			return false
		for source in sources.get(item, []):
			if pending.has(source):
				return false
	return true


static func _positive(items: Dictionary) -> Dictionary:
	var result := {}
	for key in items:
		var amount := int(items[key])
		if amount > 0:
			result[key] = amount
	return result


## steps 中每批出现一次。大量订单的界面可传 false，仅用合并后的 runs 和 batches。
static func plan(targets: Dictionary, stock: Dictionary = {}, expand: bool = true) -> Dictionary:
	if _order.is_empty():
		_compile()
	var need := _positive(targets)
	var counts := {}
	# 倒排每一步开始前的库存下限。联产品按最紧的缺口开批，不能分别相加。
	for index in range(_order.size() - 1, -1, -1):
		var id := _order[index]
		var r: Array = C.RECIPES[id]
		var count := 0
		for item in r[3]:
			if _producer[item] != id:
				continue
			var gap := int(need.get(item, 0)) - int(stock.get(item, 0))
			if gap > 0:
				count = maxi(count, ceili(float(gap) / int(r[3][item])))
		if count == 0:
			continue
		counts[id] = count
		for item in r[3]:
			need[item] = maxi(0, need.get(item, 0) - count * r[3][item])
		for item in r[2]:
			need[item] = need.get(item, 0) + count * r[2][item]

	var inventory := _positive(stock)
	var result := {
		"steps": [], "runs": [], "batches": {}, "seconds": 0.0, "power": 0.0,
		"missing": {}, "raw": {}, "surplus": {}
	}
	for item in need:
		var gap := int(need[item]) - int(inventory.get(item, 0))
		if gap > 0:
			result.missing[item] = gap

	for id in _order:
		if not counts.has(id):
			continue
		var count: int = counts[id]
		var r: Array = C.RECIPES[id]
		var seconds := float(r[4]) * count
		result.batches[id] = count
		result.runs.append([id, count])
		if expand:
			for batch in count:
				result.steps.append(id)
		result.seconds += seconds
		result.power += seconds * C.BUILD[r[0]][2]
		for item in r[2]:
			inventory[item] = inventory.get(item, 0) - count * r[2][item]
		for item in r[3]:
			var amount: int = count * r[3][item]
			inventory[item] = inventory.get(item, 0) + amount
			if r[2].is_empty():
				result.raw[item] = result.raw.get(item, 0) + amount
	for item in targets:
		inventory[item] = inventory.get(item, 0) - maxi(0, int(targets[item]))
	result.surplus = _positive(inventory)
	return result
