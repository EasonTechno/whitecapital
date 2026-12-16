extends SceneTree
## Graphical end-to-end interaction test. Run only with an isolated XDG_DATA_HOME.
var errors=0
var game
func _initialize():
	if OS.get_environment("WHITE_CAPITAL_TEST")!="isolated":
		printerr("Set WHITE_CAPITAL_TEST=isolated in a throwaway profile.")
		quit(2)
		return
	_run.call_deferred()

func check(ok,label):
	if not ok:
		printerr("Check failed: ",label)
		errors+=1

func click(p:Vector2):
	var motion=InputEventMouseMotion.new()
	motion.position=p
	game._input(motion)
	for down in [true,false]:
		var e=InputEventMouseButton.new()
		e.button_index=MOUSE_BUTTON_LEFT
		e.position=p
		e.pressed=down
		game._input(e)
	await process_frame
	await process_frame

func control(id:String):
	for index in range(game.hud.hits.size()-1,-1,-1):
		var rec=game.hud.hits[index]
		if rec[1]==id:
			await click(rec[0].get_center())
			return
	check(false,"No button: "+id)

func _run():
	game=preload("res://main.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await process_frame
	await control("gallery_open")
	check(game.panel=="gallery","title actions")
	await control("gallery:1")
	await control("back")
	await control("start")
	check(not game.w.title,"district")
	if game.w.title:
		quit(1)
		return
	await control("build")
	await control("tool:mine")
	var cell=Vector2i(2,-1)
	var point=game.w.cam.unproject_position(game.w.position_at(cell))
	check(game.w.cell_at(point)==cell,"ortho projection")
	await click(point)
	check(game.s.sites.has(cell),"mine")
	await control("deselect")
	await control("build")
	await control("prints")
	await control("capture")
	await click(game.w.cam.unproject_position(Vector3(-4,0,-4)))
	await click(game.w.cam.unproject_position(Vector3(0,0,0)))
	check(game.s.prints.size()==1 and game.s.prints.front().size()==4,"capture")
	await control("back")
	game.s.advance(38.0)
	await process_frame
	await process_frame
	await control("deliver")
	check(game.s.chapter==1,"chapter delivery")
	await control("book")
	game.hud.input_box.text="钢"
	game.hud.input_box.text_changed.emit("钢")
	await process_frame
	await process_frame
	await control("detail:steel")
	await control("source:pig")
	check(game.recipe=="pig","trace materials")
	await control("back")
	await control("make:steel")
	await click(game.w.cam.unproject_position(Vector3(4,0,-4)))
	check(game.s.sites.has(Vector2i(1,-1)) and game.s.sites[Vector2i(1,-1)].r=="steel","place with recipe")
	await control("save")
	await control("menu")
	await control("title")
	await control("resume")
	check(game.s.chapter==1 and game.s.prints.size()==1 and game.s.sites.has(cell),"save/resume")
	print("Interaction failures: ",errors)
	quit(0 if errors==0 else 1)
