extends SceneTree
## Record the phone layout at 20:9, using the controller's own preview state.
func _initialize():
	run.call_deferred()
func run():
	root.size=Vector2i(1600,720)
	var obj=preload("res://main.tscn").instantiate()
	root.add_child(obj)
	obj.mobile=true
	obj.touch_mode=true
	obj.mpos=Vector2(-1,-1)
	obj.quality()
	var path=ProjectSettings.globalize_path("user://proofs")
	DirAccess.make_dir_recursive_absolute(path)
	for i in 4:await process_frame
	for id in ["new","wheel","preview","inspect","rail","build","projects","focus","settings"]:
		match id:
			"wheel":
				var e=InputEventScreenTouch.new()
				e.position=obj.w.cam.unproject_position(obj.w.position_at(Vector2i.ZERO))
				e.pressed=true
				obj._input(e)
				obj.gestures.update(obj,.6)
				e.pressed=false
				obj._input(e)
				obj.gestures.pulse=1
			"preview":
				obj.gestures.clear()
				obj.pick_tool("mine")
				obj.set_aim(Vector2i(2,-1))
				obj.toast=""
			"inspect":obj.commit_aim()
			"rail":
				obj.pick_tool("rail")
				obj.set_aim(Vector2i(2,0))
				obj.set_aim(Vector2i(4,2))
				obj.toast=""
			"focus":
				obj.act("close")
				obj.act("cancel")
				obj.act("focus:0,-1")
			_:obj.act(id)
		for i in 4:await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(path.path_join("mobile-"+id+".png"))
	quit()
