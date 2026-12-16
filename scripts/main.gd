extends Node
const F=preload("res://sim/factory.gd")
const C=preload("res://sim/catalog.gd")
const P=preload("res://sim/planner.gd")
const World=preload("res://scripts/world.gd")
const HUD=preload("res://scripts/hud.gd")
const SAVE="user://district.wcs"
const MODES=[1,3,8,24]
const BP=preload("res://sim/blueprints.gd")
const KEYS={KEY_K:"prints",KEY_B:"build",KEY_I:"stock",KEY_M:"map",KEY_F1:"help",KEY_P:"plan",KEY_T:"research",KEY_O:"trade",KEY_F5:"save",KEY_F9:"reload",KEY_G:"grid",KEY_H:"hide",KEY_R:"rotate",KEY_X:"erase",KEY_SPACE:"pause",KEY_HOME:"home",KEY_TAB:"book",KEY_F11:"fullscreen",KEY_F2:"stats",KEY_F3:"labels"}
var w=World.new()
var hud=HUD.new()
var sound=preload("res://scripts/sound.gd").new()
var s
var panel:=""
var page:=0
var speed:=1
var paused:=false
var tool_recipe:=""
var auto_save:=0.0
var toast:=""
var toast_timer:=0.0
var hidden_ui:=false
var labels:=false
var book_filter:=""
var query:=""
var recipe:="pig"
var form:=[]
var anchor:=World.NONE
var plan_name:=""
var crumb:=[]
var goal_override:={}
var gallery:=0
var stocked:=true
var dragging:=false
var moving:=false
var stroked:=false
var last_p:=World.NONE
var press_at:=Vector2.ZERO
var clock:=0.0
var can_load:=false
var mpos=Vector2.ZERO
var settings=ConfigFile.new()

func _ready():
	get_tree().auto_accept_quit=false
	if DisplayServer.get_name()!="headless":get_window().min_size=Vector2i(960,560)
	add_child(w)
	add_child(sound)
	s=F.new()
	hud.g=self
	var canvas=CanvasLayer.new()
	add_child(canvas)
	canvas.add_child(hud)
	hud.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hud.setup()
	settings.load("user://settings.cfg")
	sound.enabled=settings.get_value("main","sound",true)
	sound.music=settings.get_value("main","music",true)
	w.grid=settings.get_value("main","grid",true)
	w.fine=settings.get_value("main","detail",true)
	labels=settings.get_value("main","labels",false)
	quality()
	can_load=FileAccess.file_exists(SAVE) or FileAccess.file_exists(SAVE+".bak")
	w.exhibit()

func quality():
	w.printing.visible=w.fine
	w.light.shadow_enabled=w.fine
	get_viewport().msaa_3d=Viewport.MSAA_4X if w.fine else Viewport.MSAA_DISABLED
	w.paper.set_shader_parameter("grid",w.grid)

func init_game(state):
	s=state
	w.district(s)
	speed=1
	paused=false
	auto_save=0
	hidden_ui=false
	stroked=false
	moving=false
	dragging=false
	tool_recipe=""
	change("")
	sound.play("build")

func _notification(what):
	if what==NOTIFICATION_WM_CLOSE_REQUEST:
		if is_inside_tree() and not w.title and not save():return
		get_tree().quit()

func save()->bool:
	if w.title:return true
	if s.save_to(SAVE):
		can_load=true
		auto_save=0
		return true
	note("写入失败，请检查存档目录和磁盘空间。","error")
	return false

func note(line:String,cue:="click"):
	toast=line
	toast_timer=3.2
	sound.play(cue)

func change(key:String):
	page=0
	panel=key
	query=""
	hud.input_box.clear()
	hud.input_box.visible=key in ["book","stock","recipes"]
	stroked=false
	dragging=false
	if key!="":hidden_ui=false

func pick_tool(key:String,rid:=""):
	change("")
	w.selected=World.NONE
	w.building=key
	anchor=World.NONE
	w.preview_plan.clear()
	tool_recipe=rid
	w.rotation_id=0
	mpos=get_viewport().get_mouse_position()
	w.hover=w.cell_at(mpos)
	if key=="":return
	if s.is_extractor(key):
		note("选择对应的资源地块，矿层决定产物。","select")
	elif key=="rail":note("按住左键连续铺轨，货轨必须通往货运站。","select")

func open_detail(id:String):
	if not C.RECIPES.has(id):return
	crumb.append([panel,page,recipe,book_filter,query])
	recipe=id
	change("detail")

func back():
	if panel=="detail" and not crumb.is_empty():
		var h=crumb.pop_back()
		change(h[0])
		page=h[1]
		recipe=h[2]
		book_filter=h[3]
		query=h[4]
		hud.input_box.text=query
	elif panel=="gallery":
		w.exhibit()
		change("")
	elif panel!="":change("")
	elif w.building!="":pick_tool("")
	elif w.selected!=World.NONE:w.selected=World.NONE
	elif hidden_ui:hidden_ui=false
	elif not w.title:change("menu")

func paused_now()->bool:
	return paused or panel in ["menu","overwrite","reload","help","settings","ending","confirm","quit"]

func _process(dt):
	clock+=dt
	toast_timer=maxf(0.0,toast_timer-dt)
	var active=not w.title and not paused_now()
	if active:
		s.advance(minf(.5,dt)*speed)
		auto_save+=dt
		if auto_save>=60.0:
			auto_save=0
			save()
	if not w.title and panel=="":
		var dir=Vector2(float(Input.is_key_pressed(KEY_D))-float(Input.is_key_pressed(KEY_A)),float(Input.is_key_pressed(KEY_S))-float(Input.is_key_pressed(KEY_W)))
		if dir!=Vector2.ZERO:w.pan(dir.normalized()*dt*w.zoom*.73)
		var d=float(Input.is_key_pressed(KEY_E))-float(Input.is_key_pressed(KEY_Q))
		if d!=0:
			w.yaw+=d*dt*61.0
			w.align()
		var side=float(Input.is_key_pressed(KEY_UP))-float(Input.is_key_pressed(KEY_DOWN))
		if side!=0:
			w.pitch=clampf(w.pitch+side*dt*36,22,78)
			w.align()
		if hud.target(mpos)=="" and not moving:w.hover=w.cell_at(mpos)
		else:w.hover=World.NONE
	sound.ambience(.32 if w.title else (minf(1.,float(s.running)*.08) if active else 0.0))
	w.draw_frame(dt if w.title or active else 0.0)
	hud.queue_redraw()

func _input(e):
	if not is_node_ready():return
	if e is InputEventKey and e.pressed and not e.echo:
		if e.keycode==KEY_ESCAPE:
			if hud.input_box.has_focus():hud.input_box.release_focus()
			else:back()
			get_viewport().set_input_as_handled()
			return
		if hud.input_box.has_focus():return
		if e.keycode==KEY_F11:act("fullscreen")
		elif panel=="gallery":
			if e.keycode in [KEY_LEFT,KEY_RIGHT]:act("gallery:"+str(1 if e.keycode==KEY_RIGHT else -1))
		elif w.title and panel=="" and e.keycode==KEY_ENTER:act("resume" if can_load else "start")
		elif not w.title:
			if panel=="" or KEYS.get(e.keycode)==panel:
				if e.keycode in KEYS:act(KEYS[e.keycode])
				elif e.keycode>=KEY_1 and e.keycode<=KEY_4:act("speed:"+str(MODES[e.keycode-KEY_1]))
				elif e.keycode in [KEY_DELETE,KEY_BACKSPACE] and w.selected!=World.NONE:act("remove")
			elif e.keycode in [KEY_PAGEDOWN,KEY_PAGEUP]:act("page:"+str(1 if e.keycode==KEY_PAGEDOWN else -1))
		return
	if e is InputEventMouseMotion:
		mpos=e.position
		if dragging and (moving or mpos.distance_to(press_at)>6):
			moving=true
			if panel=="gallery":w.display_items.front().rotation.y+=e.relative.x*.016
			else:w.pan(-e.relative*w.zoom/get_viewport().get_visible_rect().size.y)
		if stroked and w.building=="rail" and hud.target(mpos)=="":
			var end=w.cell_at(mpos)
			if last_p!=World.NONE and end!=last_p:lay_track(end)
		return
	if not (e is InputEventMouseButton):return
	mpos=e.position
	var id=hud.target(mpos)
	if e.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN] and e.pressed:
		var direction=1 if e.button_index==MOUSE_BUTTON_WHEEL_DOWN else -1
		if panel=="gallery":act("gallery:"+str(direction))
		elif panel!="":act("page:"+str(direction))
		elif not w.title and id=="":w.zoom_at(mpos,pow(1.14,direction))
		return
	if e.button_index==MOUSE_BUTTON_RIGHT and e.pressed:
		back()
		return
	if e.button_index not in [MOUSE_BUTTON_LEFT,MOUSE_BUTTON_MIDDLE]:return
	if e.pressed:
		if id!="":
			if id!="_":act(id)
			return
		if w.title and panel!="gallery":return
		if panel!="" and panel!="gallery":
			back()
			return
		press_at=mpos
		moving=false
		if w.building=="rail" and e.button_index==MOUSE_BUTTON_LEFT:
			stroked=true
			last_p=w.cell_at(mpos)
			if not s.sites.has(last_p):place(last_p)
			return
		dragging=true
	else:
		if dragging and not moving and not w.title and panel=="" and e.button_index==MOUSE_BUTTON_LEFT and id=="":
			if w.building!="":place(w.cell_at(mpos) if w.building!="erase" else w.pick(mpos))
			else:
				var p=w.pick(mpos)
				w.selected=p if s.sites.has(p) or s.deposits.has(p) else World.NONE
				if w.selected!=World.NONE:sound.play("select")
		dragging=false
		moving=false
		stroked=false
		last_p=World.NONE

func lay_track(end:Vector2i):
	while last_p!=end:
		if abs(last_p.x-end.x)>abs(last_p.y-end.y):last_p.x+=signi(end.x-last_p.x)
		else:last_p.y+=signi(end.y-last_p.y)
		if not s.sites.has(last_p):
			if s.money<C.BUILD.rail[1]:break
			place(last_p)

func place(p:Vector2i):
	if w.building=="capture":
		if not s.in_bounds(p):return
		if anchor==World.NONE:
			anchor=p
			note("再点击矩形的对角，可保存最多 64 个设施。")
			return
		var form_copy=BP.capture(s,anchor,p)
		if form_copy.is_empty() or form_copy.size()>64:
			note("请框选 1 至 64 个设施。","error")
			return
		s.prints.append(form_copy)
		pick_tool("")
		change("prints")
		page=(BP.PRESETS.size()+s.prints.size()-1)/6
		note("已保存自定义图纸 %02d"%s.prints.size(),"save")
		return
	if w.building=="stamp":
		var issue=BP.stamp(s,w.preview_plan,p)
		if issue!="":
			note(issue,"error")
			return
		w.reconcile()
		pick_tool("")
		note("整线已建成。请检查上游库存与供电。","build")
		return
	var erase=w.building=="erase"
	var err=s.remove(p) if erase else s.build(w.building,p,tool_recipe,w.rotation_id)
	if err!="":note(err,"error")
	else:
		sound.play("remove" if erase else "build")
		if not erase and w.building!="rail" and not Input.is_key_pressed(KEY_SHIFT):
			pick_tool("")
			w.selected=p
			if s.sites[p].dist<0:note("未联网。请在设施侧面铺设货轨，通往货运站。","error")
		w.reconcile()

func act(action:String):
	var parts=action.split(":",true,1)
	var key=parts[0]
	var arg=parts[1] if parts.size()>1 else ""
	var num=int(arg)
	var b=s.sites.get(w.selected)
	if key!="page":sound.play("click")
	match key:
		"start":
			if can_load:change("overwrite")
			else:init_game(F.new(randi()))
		"new":init_game(F.new(randi()))
		"resume":
			var loaded=F.read_from(SAVE)
			if loaded:init_game(loaded)
			else:note("存档和备份都无法读取。","error")
		"save":
			if save():note("进度已保存","save")
		"title":
			if save():
				change("")
				w.exhibit()
		"quit":
			if save():get_tree().quit()
		"back":back()
		"close":change("")
		"gallery":
			gallery=posmod(gallery+num,C.BUILD.size())
			change("gallery")
			w.study(C.BUILD.keys()[gallery])
		"gallery_open":
			gallery=2
			act("gallery:0")
		"hide":hidden_ui=not hidden_ui
		"speed":
			speed=num
			paused=false
		"pause":paused=not paused
		"home":
			w.focus=Vector3(0,1.35,-.6)
			w.zoom=23.8
			w.yaw=37
			w.pitch=38.5
			w.align()
		"rotate":
			w.rotation_id=(w.rotation_id+1)%4
			if w.building=="stamp":w.preview_plan=BP.transform(form,w.rotation_id)
		"capture":
			pick_tool("capture")
			note("点击第一个角，此处将作为图纸定位点。")
		"stamp":
			if num<BP.PRESETS.size():
				if BP.PRESETS[num][1]>s.level():return
				plan_name=BP.PRESETS[num][0]
				form=BP.PRESETS[num][3]
			else:
				plan_name="自定义 %02d"%(num-BP.PRESETS.size()+1)
				form=s.prints[num-BP.PRESETS.size()]
			pick_tool("stamp")
			w.preview_plan=BP.transform(form,0)
		"towers":
			change("")
			w.selected=World.NONE
			w.focus=Vector3(0,2.8,-158)
			w.zoom=28
			w.pitch=30
			w.yaw=20
			w.align()
		"erase":pick_tool("erase")
		"cancel":pick_tool("")
		"labels","music","sound","grid","detail_level","fullscreen":
			match key:
				"labels":labels=not labels
				"music":sound.music=not sound.music
				"sound":sound.enabled=not sound.enabled
				"grid":w.grid=not w.grid
				"detail_level":w.fine=not w.fine
				"fullscreen":get_window().mode=Window.MODE_WINDOWED if get_window().mode==Window.MODE_FULLSCREEN else Window.MODE_FULLSCREEN
			quality()
			for i in {"sound":sound.enabled,"music":sound.music,"grid":w.grid,"detail":w.fine,"labels":labels}:
				settings.set_value("main",i,{"sound":sound.enabled,"music":sound.music,"grid":w.grid,"detail":w.fine,"labels":labels}[i])
			settings.save("user://settings.cfg")
		"page":page=clampi(page+num,0,hud.pages-1)
		"prints","build","stock","trade","stats","research","book","menu","help","settings","reload","map","recipes":
			if key=="reload" and not can_load:
				note("尚无可读进度","error")
				return
			book_filter=arg
			crumb.clear()
			change("" if panel==key and arg=="" else key)
		"plan","custom_plan":
			if key=="plan":goal_override={}
			else:goal_override={arg:1}
			stocked=true
			change("plan")
		"stocked":
			stocked=not stocked
			page=0
		"schedule":
			var target=s.goal()[2] if goal_override.is_empty() else goal_override
			var plan=P.plan(target,s.stock if stocked else {},false)
			for id in plan.batches:
				if C.RECIPES[id][5]>s.level():
					note("此计划涉及尚未解锁的工艺。","error")
					return
			if plan.batches.is_empty():note("仓库已备齐所需货物。")
			else:
				s.schedule(plan.batches)
				change("")
				note("已接管加工设备。原料由矿井和泵站持续供应。","research")
		"stop_order":
			s.order.clear()
			for device in s.sites.values():
				if device.r!="" and device.k!="generator" and not s.is_extractor(device.k):
					device.limit=0
					device.on=true
			note("已恢复各车间的连续生产。")
		"deliver":
			if s.deliver():
				s.revision+=1
				note("交付完成  +%d 资金"%C.CHAPTERS[s.chapter-1][3],"reward")
				if s.chapter>=12:change("ending")
				else:change("")
				save()
			else:act("plan")
		"contract":
			if s.trade(num):note("订单结清，已收到报酬。","reward")
			else:note("库存不足，可在工艺册查看生产路线。","error")
		"buy":
			if s.research(num):note("已应用到整个工业区。","research")
			else:note("还需备齐研究点与样品。","error")
		"tool":
			if C.BUILD[arg][3]<=s.level():pick_tool(arg)
			else:note("第 %02d 章解锁这项设施。"%(1+C.BUILD[arg][3]),"error")
		"make":
			if C.RECIPES[arg][5]<=s.level():pick_tool(C.RECIPES[arg][0],arg)
			else:note("工艺尚未解锁。","error")
		"detail":open_detail(arg)
		"source":
			var rid=P.recipe_for(arg)
			if rid!="":open_detail(rid)
		"assign":
			if b and s.retool(b.p,arg):
				change("")
				note("配方已更新，未完工原料已退回。","select")
			else:note("无法切换到该工艺。","error")
		"sell","sell_all":
			var earned=s.sell(arg,10 if key=="sell" else s.stock.get(arg,0))
			if earned>0:note("出库  +%d 资金"%earned,"reward")
			else:note("没有可出售的货物。","error")
		"reserve":
			var values=[-1,10,50,100,500,1000]
			var n=values[(values.find(s.reserves.get(arg,-1))+1)%values.size()]
			if n<0:s.reserves.erase(arg)
			else:s.reserves[arg]=n
		"toggle":
			if b:b.on=not b.on
		"priority":
			if b:b.priority=not b.priority
		"limit":
			if b:
				b.limit=0 if num==0 else b.qty+maxi(1,(b.limit-b.qty if b.limit>b.qty else 0)+num)
				b.on=true
		"enhance":
			if b and s.enhance(b):note("设备提速完成","research")
			else:note("请先补齐升级所需的零件。","error")
		"remove":
			if b:
				var err=s.remove(w.selected)
				if err!="":note(err,"error")
				else:
					note("已拆除，造价与未加工的原料退回。","remove")
					w.selected=World.NONE
					w.reconcile()
		"deselect":w.selected=World.NONE
		"focus":
			var p=arg.split(",")
			w.selected=Vector2i(int(p[0]),int(p[1]))
			w.center_on(w.selected)
			w.zoom=15
			w.align()
			change("")
		"pin":
			var p=arg.split(",")
			w.center_on(Vector2i(int(p[0]),int(p[1])))
			change("")
