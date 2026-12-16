extends SceneTree
## Visual review. Invoke with -- title new build prints.
func _initialize():
	run.call_deferred()

func run():
	var obj=preload("res://main.tscn").instantiate()
	root.add_child(obj)
	var path=ProjectSettings.globalize_path("user://proofs")
	DirAccess.make_dir_recursive_absolute(path)
	for i in 5:await process_frame
	var args=OS.get_cmdline_user_args()
	for item in args:
		if item=="--mobile":continue
		if item!="title":obj.act(item)
		for i in 3:await process_frame
		await RenderingServer.frame_post_draw
		var shot=root.get_texture().get_image()
		shot.save_png(path.path_join(item.validate_filename()+".png"))
	print("Saved review frames in ",path)
	quit()
