extends RefCounted
## Each contact owns either a control or the map until lifted. Only two map
## contacts can steer the camera. Survivors of a pinch never become taps.
var fingers={}
const SLOP=15.0
var key:=""
var radial:=false
var center:=Vector2.ZERO
var tile:=Vector2i.ZERO
var held:=-1
var pulse:=0.0

func clear():
	fingers.clear()
	key=""
	radial=false
	held=-1

func map_ids()->Array:
	var ids=[]
	for i in fingers:
		if fingers[i].map:ids.append(i)
	return ids

func update(g,dt):
	if radial:pulse=minf(1.0,pulse+dt*8)
	if fingers.size()!=1 or g.panel!="" or g.w.title or g.w.building!="" or g.hidden_ui:return
	var i=fingers.keys()[0]
	var f=fingers[i]
	if not f.map or f.moved:return
	f.time+=dt
	if f.time>=.44:
		held=i
		radial=true
		pulse=0.0
		f.moved=true
		tile=g.w.pick(f.pos)
		g.w.selected=g.w.NONE
		var size=g.hud.size
		center=f.pos.clamp(Vector2(206,206),size-Vector2(206,206))
		g.sound.play("select")
		if OS.has_feature("android"):Input.vibrate_handheld(18)

func handle(g,e):
	var p=e.position
	var i=e.index
	var w=g.w
	var h=g.hud
	if e is InputEventScreenTouch and e.pressed:
		g.touch_mode=true
		var id=h.target(p)
		if id=="search":
			h.input_box.grab_focus()
			return false
		if h.input_box.has_focus():h.input_box.release_focus()
		var on_map=id=="" and ((not w.title and g.panel=="") or g.panel=="gallery") and not radial
		fingers[i]={"pos":p,"start":p,"id":id,"time":0.0,"moved":false,"map":on_map}
		key=id
		if fingers.size()>1:
			for f in fingers.values():f.moved=true
			key=""
			radial=false
		return true
	if not fingers.has(i):return false
	var f=fingers[i]
	var delta=p-f.pos
	if p.distance_to(f.start)>SLOP:
		f.moved=true
		key=""
	if e is InputEventScreenDrag:
		var ids=map_ids()
		if radial and held==i:key=h.target(p)
		elif f.map and f.moved and ids.size()>0:
			if g.panel=="gallery":w.display_items.front().rotation.y+=delta.x*.012
			elif g.panel=="" and not w.title:
				if ids.size()==1:
					w.pan(-delta*w.zoom/h.size.y)
				elif ids.size()==2:
					var q=fingers[ids[1] if i==ids[0] else ids[0]].pos
					var a=f.pos-q
					var b=p-q
					var before=w.ground_point((f.pos+q)*.5)
					if minf(a.length(),b.length())>40:
						w.zoom=clampf(w.zoom*a.length()/b.length(),6,76)
						w.yaw-=rad_to_deg(a.angle_to(b))
					w.align()
					w.focus+=before-w.ground_point((p+q)*.5)
					w.pan(Vector2.ZERO)
		f.pos=p
		return true
	fingers.erase(i)
	key=""
	if e.canceled:
		radial=false
		return true
	var id=h.target(p)
	if radial and held==i:
		held=-1
		if id.begins_with("wheel:") and p.distance_to(f.start)>62:g.act(id)
		return true
	if f.moved:
		var travel=p-f.start
		if not f.map and fingers.is_empty() and g.panel!="" and absf(travel.x)>maxf(92,absf(travel.y)*1.4):
			g.act(("gallery:" if g.panel=="gallery" else "page:")+str(-signi(int(travel.x))))
		return true
	if id!=f.id:return true
	if radial:
		radial=false
		if id.begins_with("wheel:"):g.act(id)
	elif id!="":
		if id=="map_point":g.act(h.pin_at(p))
		elif id!="_":g.act(id)
	elif g.hidden_ui:g.hidden_ui=false
	elif f.map and g.panel=="" and not w.title:
		var cell=w.pick(p) if w.building in ["","erase"] else w.cell_at(p)
		if w.building=="":
			w.selected=cell if g.s.sites.has(cell) or g.s.deposits.has(cell) else w.NONE
			if w.selected!=w.NONE:g.sound.play("select")
		elif w.building=="capture":g.place(cell)
		else:g.set_aim(cell)
	return true
