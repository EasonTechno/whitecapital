extends SceneTree
## Route real Godot touch/drag events to the controller. Never touch player data.
const C=preload("res://sim/catalog.gd")
var game
var failures=0

func _initialize():
	if OS.get_environment("WHITE_CAPITAL_TEST")!="isolated":
		printerr("Run in a disposable WHITE_CAPITAL_TEST=isolated profile.")
		quit(2)
		return
	run.call_deferred()

func check(ok,reason):
	if not ok:
		printerr("Touch test: ",reason)
		failures+=1

func frames():
	await process_frame
	await process_frame

func touch(i,p,down,cancel=false):
	var ev=InputEventScreenTouch.new()
	ev.index=i
	ev.position=p
	ev.pressed=down
	ev.canceled=cancel
	game._input(ev)

func drag(i,p):
	var ev=InputEventScreenDrag.new()
	ev.index=i
	ev.position=p
	game._input(ev)

func tap(p):
	touch(0,p,true)
	touch(0,p,false)
	await frames()

func control(id):
	for entry in game.hud.hits:
		if entry[1]==id:
			var p=entry[0].get_center()
			check(game.hud.target(p)==id,"occluded "+id)
			check(entry[0].size.y>=64,"short button "+id)
			await tap(p)
			return
	check(false,"missing "+id+" on "+game.panel)

func point(cell):
	return game.w.cam.unproject_position(game.w.position_at(cell))

func run():
	game=preload("res://main.tscn").instantiate()
	root.add_child(game)
	game.mobile=true
	game.touch_mode=true
	await frames()
	await control("gallery_open")
	await control("gallery_line:4")
	check(game.gallery==84,"gallery family")
	await control("gallery:-1")
	await control("back")
	await control("start")
	await control("build")
	await control("family:3")
	var p=game.hud.size*.5
	touch(1,p,true)
	drag(1,p-Vector2(215,0))
	touch(1,p-Vector2(215,0),false)
	await frames()
	check(game.page==1,"page swipe")
	await control("family:0")
	await control("tool:mine")
	var cell=Vector2i(2,-1)
	var a=point(cell)
	var b=a-Vector2(200,0)
	var z=game.w.zoom
	var yaw=game.w.yaw
	touch(0,a,true)
	touch(2,b,true)
	drag(2,b-Vector2(100,56))
	touch(2,b-Vector2(100,56),false)
	touch(0,a,false)
	await frames()
	check(game.w.zoom<z and game.w.yaw!=yaw,"pinch/turn")
	check(game.aim==game.w.NONE and not game.s.sites.has(cell),"pinch lift")
	game.act("home")
	a=point(cell)
	touch(1,a,true)
	touch(1,a,false,true)
	check(game.aim==game.w.NONE,"cancel tap")
	await tap(a)
	check(game.aim==cell and not game.s.sites.has(cell),"preview only")
	await control("rotate")
	await control("commit")
	check(game.s.sites.has(cell) and game.s.sites[cell].rot==1,"confirmed build")
	await control("remove")
	check(game.panel=="confirm" and game.s.sites.has(cell),"safe demolition")
	await control("back")
	await control("deselect")
	touch(0,a,true)
	game.gestures.update(game,.5)
	touch(0,a,false)
	await frames()
	check(game.gestures.radial,"hold opens wheel")
	await control("wheel:copy")
	check(game.w.building=="mine" and game.tool_recipe=="coal" and game.w.rotation_id==1,"copy")
	await control("cancel")
	var money=game.s.money
	await control("tool:rail")
	await tap(point(Vector2i(-2,-2)))
	await tap(point(Vector2i(0,0)))
	game.commit_aim()
	check(game.s.money==money and not game.s.sites.has(Vector2i(-2,-2)),"no partial track")
	await control("retarget")
	await tap(point(Vector2i(2,0)))
	await tap(point(Vector2i(3,1)))
	check(game.rail_path.size()==3,"right angle route")
	await control("bend")
	await control("commit")
	check(game.s.sites.has(Vector2i(2,1)) and game.s.money==money-10,"rail bend and cost")
	await control("cancel")
	var focus=game.w.focus
	touch(0,p,true)
	drag(0,p+Vector2(84,60))
	touch(0,p+Vector2(84,60),false)
	check(game.w.focus!=focus and game.w.selected==game.w.NONE,"pan does not select")
	await control("map")
	await tap(Vector2(game.hud.x+360,game.hud.y+320))
	check(game.panel=="" and absf(game.w.focus.z+72)<1,"touch map pin")
	await control("home")
	await control("projects")
	await control("project:3")
	await control("project_plan")
	check(game.goal_override.has("tested_drive"),"project planning")
	await control("back")
	for id in ["research","stock","trade","stats","plan","book","help","settings"]:
		game.act(id)
		await frames()
		await control("back")
		if game.panel!="":game.back()
		await frames()
	game.s.advance(38)
	await frames()
	await control("deliver")
	game.s.stock.cone_ore=32
	await control("projects")
	await control("project:0")
	await control("project_print")
	check(game.w.building=="stamp" and game.w.preview_plan.size()>=5,"project module")
	await control("cancel")
	await control("projects")
	await control("handover")
	check(game.s.projects[0]==1,"order receipt")
	await control("back")
	await control("menu")
	await control("save")
	await control("title")
	await control("resume")
	check(game.s.projects[0]==1 and game.s.sites.has(cell),"touch resume")
	print("Mobile interaction failures: ",failures)
	quit(1 if failures else 0)
