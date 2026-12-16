extends Node3D
const Machines=preload("res://scripts/machines.gd")
const F=preload("res://sim/factory.gd")
const EXHAUST={"sinterbelt":Vector3(1.326,4.6,-1.213),"forgehamm":Vector3(0,5.82,-.14),"smelter":Vector3(-.964,5.11,-1.374),"generator":Vector3(-.798,4.03,-.762),
	"refinery":Vector3(.12,3.85,-1.58),"chemical":Vector3(1.12,3.04,-.86),
	"kiln":Vector3(-1.35,3.98,-1.25),"recycler":Vector3(-1.41,2.7,-1.42)}
const NONE=Vector2i(10000,10000)
var models=Machines.new()
var cam=Camera3D.new()
var light=DirectionalLight3D.new()
var paper=ShaderMaterial.new()
var edge=ShaderMaterial.new()
var printing=MeshInstance3D.new()
var layer=Node3D.new()
var sim
var title:=true
var focus:=Vector3.ZERO
var yaw:=37.0
var pitch:=32.0
var zoom:=21.5
var orb:=0.0
var display_items=[]
var structures={}
var ores={}
var cars=[]
var pointer
var cross
var ghost
var train
var last_rev:=-1
var last_center:=Vector2i(1000,1000)
var last_zoom:=0.0
var selected:=NONE
var hover:=NONE
var building:=""
var preview_recipe:=""
var rotation_id:=0
var fine:=true
var grid:=true
var view_index:=0
var visual_clock:=0.0
var smoke_mesh=SphereMesh.new()
var towers=[]
var preview_plan=[]

func _ready():
	add_child(cam)
	cam.projection=Camera3D.PROJECTION_ORTHOGONAL
	cam.far=320
	cam.near=.1
	cam.current=true
	add_child(layer)
	add_child(light)
	light.rotation_degrees=Vector3(-46,-31,0)
	light.shadow_enabled=true
	light.directional_shadow_mode=DirectionalLight3D.SHADOW_ORTHOGONAL
	light.directional_shadow_max_distance=160
	light.shadow_blur=1.8
	light.shadow_bias=.022
	light.shadow_normal_bias=.5
	var floor_obj=MeshInstance3D.new()
	var plane=PlaneMesh.new()
	plane.size=Vector2(860,860)
	floor_obj.mesh=plane
	paper.shader=preload("res://art/paper.gdshader")
	floor_obj.material_override=paper
	floor_obj.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(floor_obj)
	floor_obj.name="Paper"
	var quad=QuadMesh.new()
	quad.size=Vector2(2,2)
	printing.mesh=quad
	printing.extra_cull_margin=1000
	printing.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	edge.shader=preload("res://art/etch.gdshader")
	edge.render_priority=-12
	printing.material_override=edge
	cam.add_child(printing)
	smoke_mesh.radial_segments=10
	smoke_mesh.rings=5
	var mat=StandardMaterial3D.new()
	mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color=Color(.48,.48,.48,.115)
	smoke_mesh.material=mat

func position_at(p:Vector2i)->Vector3:
	return Vector3(p.x*4,0,p.y*4)

func center_on(p:Vector2i):
	focus=position_at(p)+Vector3.UP*1.35
	align()

func cell_at(screen:Vector2)->Vector2i:
	var at=ground_point(screen)/4.0
	return Vector2i(roundi(at.x),roundi(at.z))

func ground_point(screen:Vector2)->Vector3:
	var start=cam.project_ray_origin(screen)
	var ray=cam.project_ray_normal(screen)
	return start-ray*(start.y/ray.y)

func pick(screen:Vector2)->Vector2i:
	var origin=cam.project_ray_origin(screen)
	var dir=cam.project_ray_normal(screen)
	var best=INF
	var hit=cell_at(screen)
	for p in structures:
		var b=sim.sites.get(p)
		if not b or b.k=="rail":continue
		var pos=position_at(p)
		var box=AABB(pos-Vector3(1.78,0,1.78),Vector3(3.56,structures[p].get_meta("height")*.78,3.56))
		var point=box.intersects_ray(origin,dir)
		if point!=null and origin.distance_squared_to(point)<best:
			hit=p
			best=origin.distance_squared_to(point)
	return hit

func align():
	var frame=get_viewport().get_visible_rect().size
	if title:
		var f=frame.x/frame.y
		zoom=maxf(22.6,40.8/f)
		yaw=35.0+sin(orb*.17)*4.0
		pitch=31.5
	cam.size=zoom
	cam.rotation=Vector3(-deg_to_rad(pitch),deg_to_rad(yaw),0)
	if title:focus=Vector3(0,1.4,0)-cam.basis.x*zoom*(frame.x/frame.y)*.145
	cam.position=focus+cam.basis.z*108
	edge.set_shader_parameter("threshold",maxf(.00019,zoom/frame.y*.018))
	edge.set_shader_parameter("strength",clampf(.61-zoom*.006,.24,.57))

func pan(v:Vector2):
	var sn=cam.basis.x
	focus+=sn*v.x+Vector3(-sn.z,0,sn.x)*v.y/sin(deg_to_rad(pitch))
	focus=focus.clamp(Vector3(-160,-4,-160),Vector3(156,6,156))
	align()

func zoom_at(screen:Vector2,amount:float):
	var before=ground_point(screen)
	zoom=clampf(zoom*amount,6.0,76.0)
	align()
	focus+=before-ground_point(screen)
	pan(Vector2.ZERO)

func reset_layer():
	for node in layer.get_children():node.free()
	display_items.clear()
	structures.clear()
	cars.clear()
	ores.clear()
	ghost=null
	towers.clear()
	preview_plan.clear()
	hover=NONE
	selected=NONE
	building=""
	last_rev=-1
	last_center=NONE
	$Paper.position.y=-1.538 if title else -.012
	paper.set_shader_parameter("exhibit",title)
	paper.set_shader_parameter("grid",grid)
	align()

func add_mini(k:String,p:Vector2i,direction:=0):
	var item=models.create(k,layer,position_at(p))
	item.rotation.y=direction*PI*.5
	display_items.append(item)
	add_steam(item)
	return item

func exhibit():
	view_index=0
	title=true
	reset_layer()
	models.create("foundation",layer,Vector3.ZERO)
	var back=["mine","turbine","smelter","refinery","generator"]
	var front=["press","mill","depot","pump","lab"]
	for i in 5:
		add_mini(back[i],Vector2i(i-2,-1))
		add_mini("railx",Vector2i(i-2,0))
		add_mini(front[i],Vector2i(i-2,1))
	train=models.create("freight",layer,Vector3(0,.33,0))
	train.rotation.y=PI/2

func district(state):
	view_index=0
	sim=state
	title=false
	zoom=23.8
	yaw=37.0
	pitch=38.5
	focus=Vector3(0,1.35,-.6)
	reset_layer()
	pointer=models.create("cursor",layer,Vector3.ZERO)
	cross=models.create("invalid",layer,Vector3.ZERO)
	reconcile()
	update_cursor()

func rail_shape(p:Vector2i)->String:
	var x=false
	var z=false
	for d in F.D:
		if sim.sites.has(p+d) and sim.sites[p+d].k=="rail":
			if d.x!=0:x=true
			else:z=true
	if x and z:return "switch"
	return "railz" if z else "railx"

func reconcile():
	var center=Vector2i(roundi(focus.x*.25),roundi(focus.z*.25))
	var r=int(zoom*.45)+6
	var changed=last_rev!=sim.revision
	if not changed and last_center==center and last_zoom==zoom:return
	last_rev=sim.revision
	last_center=center
	last_zoom=zoom
	for dict in [structures,ores]:
		for p in dict.keys():
			if p.distance_to(center)>r or (dict==structures and not sim.sites.has(p)) or (dict==ores and sim.sites.has(p)):
				dict[p].queue_free()
				dict.erase(p)
	for p in sim.sites:
		if p.distance_to(center)>r:continue
		var b=sim.sites[p]
		var key=rail_shape(p) if b.k=="rail" else b.k
		if structures.has(p) and structures[p].get_meta("key")!=key:
			structures[p].queue_free()
			structures.erase(p)
		if not structures.has(p):
			var obj=models.create(key,layer,position_at(p))
			obj.rotation.y=b.rot*PI*.5 if b.k!="rail" else 0.0
			structures[p]=obj
			add_steam(obj)
	for p in sim.deposits:
		if p.distance_to(center)>r or sim.sites.has(p) or ores.has(p):continue
		var key="pool" if sim.deposits[p] in ["water","oil"] else "ore"
		var obj=models.create(key,layer,position_at(p))
		obj.rotation.y=posmod(p.x+2*p.y,5)*.81
		obj.scale.y=.65+posmod(p.x*3+p.y,6)*.13
		ores[p]=obj
	if changed:
		for car in cars:car[0].queue_free()
		cars.clear()
		for p in sim.sites:
			var b=sim.sites[p]
			if b.dist<2 or b.r=="":continue
			var route=[position_at(p)]
			var q=p
			while sim.paths[q]!=q:
				q=sim.paths[q]
				route.append(position_at(q))
			var car=models.create("freight",layer,Vector3.ZERO)
			car.scale=Vector3.ONE*.78
			cars.append([car,b,route])
		if sim.chapter>=12 and towers.is_empty():
			# 18 freestanding towers along each of the four edges.
			for i in range(18):
				var t=(i-8.5)*17.8-2
				for p in [Vector3(t,0,-165),Vector3(t,0,161),Vector3(-165,0,t),Vector3(161,0,t)]:
					towers.append(models.create("monument",layer,p))

func add_steam(obj):
	var key=obj.get_meta("key")
	if not EXHAUST.has(key):return
	var steam=[]
	for i in 8:
		var puff=MeshInstance3D.new()
		puff.mesh=smoke_mesh
		puff.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		obj.add_child(puff)
		steam.append(puff)
	obj.set_meta("steam",steam)

func animate_obj(obj,t:float,enabled:bool):
	models.animate(obj,t)
	if not obj.has_meta("steam"):return
	var exhaust=EXHAUST[obj.get_meta("key")]
	var group=obj.get_meta("steam")
	for i in group.size():
		var puff=group[i]
		puff.visible=enabled and fine
		if puff.visible:
			var u=fposmod(t*.36+float(i)/group.size(),1.0)
			puff.position=exhaust+Vector3(-1.35*u*u,u*1.95,.13*sin(u*9.0))
			puff.scale=Vector3.ONE*(.28+u*.81)*minf(1,(1-u)*3.4)

func update_cursor():
	var p=hover if building!="" or selected==NONE else selected
	var valid=p!=NONE and sim.in_bounds(p)
	var k="railx" if building=="rail" else building
	if k in ["capture","stamp"]:k=""
	if ghost and ghost.get_meta("key")!=k:
		ghost.queue_free()
		ghost=null
	if not ghost and k!="" and k!="erase":ghost=models.create(k,layer,Vector3.ZERO,true)
	var bad=k!="" and k!="erase" and sim.allowed(building,p,preview_recipe)!=""
	pointer.visible=valid and not bad
	cross.visible=valid and (bad or building=="erase")
	pointer.position=position_at(p)
	cross.position=position_at(p)
	if ghost:
		ghost.visible=valid and not bad
		ghost.position=position_at(p)
		ghost.rotation.y=rotation_id*PI*.5

func draw_frame(dt:float):
	if title:
		orb+=dt
		if view_index==1:
			var model=display_items.front()
			model.rotation.y+=dt*.18
			animate_obj(model,orb,true)
			return
		align()
		for obj in display_items:animate_obj(obj,orb,true)
		train.position.x=8.5*sin(.43*orb)
		return
	visual_clock+=dt
	reconcile()
	update_cursor()
	for tower in towers:
		if tower.position.distance_squared_to(focus)<16000:models.animate(tower,visual_clock)
	for p in structures:
		var b=sim.sites[p]
		if b.k=="rail":continue
		animate_obj(structures[p],b.age+(.0 if b.rate==0 else sim._time_left*b.rate),b.rate>0)
	for link in cars:
		var car=link[0]
		var b=link[1]
		var road=link[2]
		car.visible=b.busy and b.rate>0 and position_at(b.p).distance_squared_to(focus)<pow(zoom*1.8+b.dist*4,2)
		if not car.visible:continue
		var frac=clampf((b.t+sim._time_left*b.rate)/sim.duration(b),0,.9999)
		var index=frac*(road.size()-1)
		var i=floori(index)
		var a=road[i]
		var z=road[i+1]
		car.position=a.lerp(z,index-i)+Vector3.UP*.33
		car.rotation.y=atan2(a.x-z.x,a.z-z.z)

func study(key:String):
	title=true
	reset_layer()
	var obj=add_mini("railx" if key=="rail" else key,Vector2i.ZERO)
	var h=float(obj.get_meta("height"))
	$Paper.position.y=-.026
	view_index=1
	zoom=maxf(7.8,h*1.32+4)
	cam.size=zoom
	cam.rotation=Vector3(-deg_to_rad(29),deg_to_rad(39),0)
	var frame=get_viewport().get_visible_rect().size
	focus=Vector3.UP*h*.40-cam.basis.x*zoom*(frame.x/frame.y)*.13
	cam.position=focus+cam.basis.z*108
	edge.set_shader_parameter("threshold",.00022)
	edge.set_shader_parameter("strength",.47)
