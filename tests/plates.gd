extends SceneTree
## Offline thumbnails from actual Godot geometry. Run this with a display.
const C=preload("res://sim/catalog.gd")
const World=preload("res://scripts/world.gd")
func _initialize():
	generate.call_deferred()
func generate():
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_DISABLED
	root.size=Vector2i(320,320)
	root.msaa_3d=Viewport.MSAA_4X
	var world=World.new()
	root.add_child(world)
	world.printing.visible=false
	world.get_node("Paper").visible=false
	root.transparent_bg=true
	for id in C.BUILD:
		if OS.get_cmdline_user_args() and id not in OS.get_cmdline_user_args():continue
		world.study(id)
		var obj=world.display_items[0]
		# Fit the projected geometry including crane arms, intake pipes and feet.
		world.animate_obj(obj,0.0,false)
		var basis=world.cam.basis
		var lo=Vector2(INF,INF)
		var hi=-lo
		for part in obj.get_children():
			if not part is MeshInstance3D:continue
			var local=basis.transposed()*part.basis
			var origin=basis.transposed()*part.position
			for v in part.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
				var q=local*v+origin
				var point=Vector2(q.x,q.y)
				lo=lo.min(point)
				hi=hi.max(point)
		var center=(lo+hi)*.5
		world.cam.size=maxf(hi.x-lo.x,hi.y-lo.y)*1.085
		world.cam.position=basis*Vector3(center.x,center.y,108)
		await process_frame
		await RenderingServer.frame_post_draw
		var plate=root.get_texture().get_image()
		plate.resize(216,216,Image.INTERPOLATE_LANCZOS)
		plate.save_webp("res://art/plates/"+id+".webp",false)
	quit()
