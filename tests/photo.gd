extends SceneTree
func _initialize():
	run.call_deferred()

func run():
	var obj=preload("res://main.tscn").instantiate()
	root.add_child(obj)
	for i in 5:await process_frame
	var args=OS.get_cmdline_user_args()
	for item in args:
		if item!="title":obj.act(item)
		for i in 3:await process_frame
		await RenderingServer.frame_post_draw
		var shot=root.get_texture().get_image()
		shot.save_png(ProjectSettings.globalize_path("res://../tmp/"+item.replace(":","-")+".png"))
	quit()
