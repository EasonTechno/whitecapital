extends SceneTree
## Mechanical inventory, generated with the same meshes and type as the game.
const Deck=preload("res://scripts/console.gd")
const C=preload("res://sim/catalog.gd")
var canvas
var viewport

func _initialize():
	run.call_deferred()

func run():
	viewport=SubViewport.new()
	viewport.size=Vector2i(1896,4336)
	viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	root.add_child(viewport)
	canvas=Deck.new()
	canvas.size=viewport.size
	viewport.add_child(canvas)
	canvas.setup()
	for id in C.BUILD:canvas.plates[id]=load("res://art/plates/"+id+".webp")
	canvas.draw.connect(render)
	canvas.queue_redraw()
	await process_frame
	await RenderingServer.frame_post_draw
	var result=viewport.get_texture().get_image()
	var path="res://docs/atlas.webp"
	var error=result.save_webp(path,true,.95)
	print("Catalogue proof: ",error_string(error))
	quit(error)

func render():
	canvas.fill(0,0,1896,4336,Deck.WHITE)
	canvas.fill(0,0,1896,165)
	canvas.txt("白都",51,21,86,Deck.WHITE,Deck.TYPE)
	canvas.spaced("WHITE CAPITAL",289,58,36,10)
	canvas.right("机 械 图 鉴     /     105",1197,50,637,44,Deck.WHITE,Deck.BOLD)
	var ids=C.BUILD.keys()
	for f in 5:
		var top=186+f*828
		canvas.fill(43,top,1810,56)
		canvas.txt("%02d    %s"%[f+1,Deck.FAMILIES[f]],67,8+top,29,Deck.WHITE,Deck.BOLD)
		canvas.hatch(1737,top+22,14)
		for i in 21:
			var id=ids[f*21+i]
			var col=48+258*(i%7)
			var row=top+63+floori(i/7.0)*252
			if i%7>0:canvas.line(col-4,row+11,col-4,row+232,Deck.SOFT)
			canvas.txt("%03d"%(f*21+i+1),col+7,row+5,18,Deck.RIM,Deck.BOLD)
			canvas.plate(id,col+24,row+2,202)
			canvas.center(C.BUILD[id][0],col+5,row+209,238,24,Deck.INK)
