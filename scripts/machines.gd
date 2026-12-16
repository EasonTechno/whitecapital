extends RefCounted
## Each group is indexed once. All copies in the district share immutable meshes.
var cache:Dictionary={}
var paint=ShaderMaterial.new()
var preview=StandardMaterial3D.new()

func _init():
	paint.shader=preload("res://art/metal.gdshader")
	preview.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	preview.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	preview.albedo_color=Color(.18,.18,.18,.31)

func block(file:FileAccess)->PackedByteArray:
	var n=file.get_32()
	var size=file.get_32()
	return file.get_buffer(n).decompress(size,FileAccess.COMPRESSION_DEFLATE)

func load_model(key:String)->Array:
	if cache.has(key):return cache[key]
	if cache.size()>=32:cache.erase(cache.keys().front())
	var file=FileAccess.open("res://art/"+key+".bin",FileAccess.READ)
	if file==null:
		push_error("Missing mesh: "+key)
		return []
	var magic=file.get_buffer(4).get_string_from_ascii()
	if magic!="WCM1":return []
	var parts=[]
	for i in file.get_32():
		var header=JSON.parse_string(file.get_buffer(file.get_32()).get_string_from_utf8())
		var a=[]
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX]=block(file).to_vector3_array()
		a[Mesh.ARRAY_NORMAL]=block(file).to_vector3_array()
		a[Mesh.ARRAY_COLOR]=block(file).to_color_array()
		a[Mesh.ARRAY_INDEX]=block(file).to_int32_array()
		var mesh=ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		mesh.surface_set_material(0,paint)
		for k in ["pivot","axis","offset"]:
			if header.has(k):header[k]=Vector3(header[k][0],header[k][1],header[k][2])
		parts.append([mesh,header])
	cache[key]=parts
	return parts

func create(key:String,parent:Node3D,pos:Vector3,ghost:=false)->Node3D:
	var model=Node3D.new()
	var moving=[]
	var aabb=AABB()
	for part in load_model(key):
		var obj=MeshInstance3D.new()
		obj.mesh=part[0]
		model.add_child(obj)
		aabb=aabb.merge(obj.get_aabb())
		if ghost:
			obj.material_override=preview
			obj.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if part[1].mode!="fixed":moving.append([obj,part[1]])
	model.set_meta("moving",moving)
	model.set_meta("height",aabb.end.y)
	model.set_meta("key",key)
	model.position=pos
	parent.add_child(model)
	return model

func animate(model:Node3D,t:float):
	for link in model.get_meta("moving"):
		var n=link[0]
		var info=link[1]
		if info.mode=="slide":
			n.position=info.offset*(0.5+0.5*sin(TAU*t/info.period))
		else:
			var a:float
			if info.mode=="spin":a=deg_to_rad(info.speed)*t
			else:a=deg_to_rad(info.angle)*sin(TAU*t/info.period)
			var rot=Basis(info.axis,a)
			n.transform=Transform3D(rot,info.pivot-rot*info.pivot)
