extends SceneTree
const Factory=preload("res://sim/factory.gd")
const Catalog=preload("res://sim/catalog.gd")
const Planner=preload("res://sim/planner.gd")
const Models=preload("res://scripts/machines.gd")
var faults=0
func check(ok,message):
	if not ok:
		printerr("Failed: ",message)
		faults+=1

func _initialize():
	run.call_deferred()

func run():
	var f=Factory.new()
	var smelter=Vector2i(0,-1)
	var rail=Vector2i(0,0)
	var coal=Vector2i(2,-1)
	var s=f.sites[smelter]
	check(f.build("lab",Vector2i(8,2))!="","chapter lock")
	check(f.build("mine",Vector2i(0,2))!="","ore constraint")
	check(f.remove(Vector2i(0,1))!="","last station")
	f.advance(1.0)
	check(s.busy and s.t>0,"batch reservation")
	var progress=s.t
	check(f.remove(rail)=="","rail removal")
	f.advance(8.0)
	check(s.dist<0 and s.t==progress,"interrupted route")
	check(f.build("rail",rail)=="","rail replacement")
	f.advance(35.0)
	check(f.have({"pig":12}) and f.deliver(),"first shipment")
	check(f.build("mine",coal)=="","coal mine")
	check(f.build("smelter",Vector2i(1,-1),"steel")=="","steel furnace")
	f.advance(26.0)
	check(f.stock.get("steel",0)>=4,"steel production")
	var budget=f.money
	var slot=Vector2i(-1,1)
	f.build("mill",slot,"plate")
	f.advance(.5)
	var locked=f.stock.get("steel",0)+3*int(f.sites[slot].busy)
	f.remove(slot)
	check(f.money==budget and f.stock.get("steel",0)==locked,"refund")
	check(f.remove(Vector2i(-1,-1))=="","disconnect power")
	f.advance(1.0)
	check(f.demand>0 and f.factor==0,"blackout")
	f.build("turbine",Vector2i(-1,-1))
	f.advance(1.0)
	check(f.factor==1.0,"power restored")
	var path="user://smoketest_tmp.wcs"
	check(f.save_to(path),"save")
	check(f.save_to(path),"backup")
	var copy=Factory.read_from(path)
	check(copy and copy.deposits==f.deposits and copy.stock==f.stock and copy.sites[smelter].qty==s.qty,"load")
	if copy:
		copy.advance(12.0)
		f.advance(12.0)
		check(copy.stock==f.stock and copy.finished==f.finished,"fixed step resume")
	for file in [path,path+".bak"]:DirAccess.remove_absolute(ProjectSettings.globalize_path(file))
	var p=Planner.plan({"tower":1})
	check(p.batches.size()>=90 and p.missing.is_empty(),"tower routing")
	var models=Models.new()
	for key in Catalog.BUILD.keys()+["foundation","freight","ore","pool","railz","switch","cursor","invalid","monument"]:
		var parts=models.load_model("railx" if key=="rail" else key)
		check(not parts.is_empty(),"model "+key)
		for part in parts:check(part[0].get_surface_count()==1,"mesh "+key)
	var game=preload("res://main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.init_game(Factory.new())
	game.act("build")
	game.act("tool:mine")
	game.place(coal)
	check(game.s.sites.has(coal),"tool placement")
	game.act("source:pig")
	check(game.recipe=="pig" and game.panel=="detail","encyclopedia")
	game.act("custom_plan:steel")
	check(game.goal_override.has("steel"),"planning target")
	game.act("plan")
	game.act("schedule")
	game.s.advance(50.0)
	check(game.s.have({"pig":12}),"scheduled batch UI")
	game.act("close")
	await process_frame
	game.queue_free()
	await process_frame
	print("Smoke test failures: ",faults)
	quit(0 if faults==0 else 1)
