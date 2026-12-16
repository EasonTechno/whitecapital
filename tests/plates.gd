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
		world.study(id)
		var obj=world.display_items[0]
		var h=obj.get_meta("height")
		world.cam.size=maxf(5.98,h*.82+3.15)
		world.cam.position=Vector3.UP*h*.414+world.cam.basis.z*108
		world.animate_obj(obj,0.0,false)
		await process_frame
		await RenderingServer.frame_post_draw
		var plate=root.get_texture().get_image()
		plate.resize(216,216,Image.INTERPOLATE_LANCZOS)
		plate.save_webp("res://art/plates/"+id+".webp",false)
	quit()
