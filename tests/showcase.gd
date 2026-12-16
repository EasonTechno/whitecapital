extends SceneTree
## A full-scale late game workshop for art review. No save or player profile.
const F=preload("res://sim/factory.gd")
const C=preload("res://sim/catalog.gd")
const Main=preload("res://main.tscn")

func _initialize():
	run.call_deferred()

func run():
	root.size=Vector2i(1600,720)
	var g=Main.instantiate()
	root.add_child(g)
	g.mobile=true
	g.touch_mode=true
	g.quality()
	var f=F.new(3)
	f.sites.clear()
	f.deposits.clear()
	f.chapter=11
	f.money=46000
	f.new_contracts()
	for k in C.GOODS:f.stock[k]=60
	f.stock.tower=0
	for i in range(-3,4):
		f.build("depot" if i==0 else "rail",Vector2i(i,0))
	var rows=[["turbine","caster","tracker","planetarium","airship","turbine","turbine"],
		["turbine","arcsteel","balancer","loom","locomotive","pickplace","turbine"]]
	for j in 2:
		for i in rows[j].size():
			var k=rows[j][i]
			f.build(k,Vector2i(i-3,j*2-1),"",j*2)
	f.advance(19.5)
	g.init_game(f)
	g.w.zoom=22.8
	g.w.pitch=29
	g.w.yaw=29
	g.w.focus=Vector3(0,1.65,0)
	g.w.align()
	for i in 6:await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://docs/workshop.png")
	quit()
