extends Control
## Instrument faces. All geometry lives in canvas coordinates, including the
## hit regions, so the artwork and controls share the same safe-area transform.
const C=preload("res://sim/catalog.gd")
const F=preload("res://sim/factory.gd")
const P=preload("res://sim/planner.gd")
const BP=preload("res://sim/blueprints.gd")
const BODY=preload("res://art/text.otf")
const BOLD=preload("res://art/bold.otf")
const TYPE=preload("res://art/type.otf")
const MARK=preload("res://art/mark.svg")
const INK=Color("151515")
const BLACK=Color("090909")
const SHELL=Color("272727")
const STEEL=Color("393939")
const RIM=Color("777777")
const GREY=Color("aeaeae")
const SOFT=Color("d4d4d4")
const WHITE=Color("f6f6f6")
const FAMILIES=["基础工业","矿物冶炼","机械制造","材料加工","精密仪器"]
var plates={}
var specs={}
var hits=[]
var pages=1
var hot=""
var g
var s
var w
var W:float
var H:float
var L:float
var R:float
var T:float
var B:float
var x:float
var y:float
var mobile:bool
var input_box=LineEdit.new()

func setup():
	if FileAccess.file_exists("res://art/specs.json"):
		specs=JSON.parse_string(FileAccess.get_file_as_string("res://art/specs.json"))
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	add_child(input_box)
	input_box.placeholder_text="搜索物料、工艺或设备"
	input_box.add_theme_font_override("font",BODY)
	input_box.add_theme_font_size_override("font_size",25)
	for item in ["font_color","caret_color"]:input_box.add_theme_color_override(item,WHITE)
	input_box.add_theme_color_override("font_selected_color",BLACK)
	input_box.add_theme_color_override("selection_color",SOFT)
	input_box.add_theme_color_override("font_placeholder_color",GREY)
	for state in ["normal","focus"]:
		var box=StyleBoxFlat.new()
		box.bg_color=BLACK
		box.content_margin_left=24
		box.border_width_bottom=2
		box.border_color=WHITE if state=="focus" else RIM
		input_box.add_theme_stylebox_override(state,box)
	input_box.visible=false
	input_box.text_changed.connect(func(q):g.query=q.to_lower().strip_edges();g.page=0)
	input_box.text_submitted.connect(func(_q):input_box.release_focus())

func reset_face():
	s=g.s
	w=g.w
	W=size.x
	H=size.y
	mobile=g.mobile or g.touch_mode or (DisplayServer.get_name()!="headless" and get_viewport().get_window().size.x<1100)
	L=24
	T=19
	R=W-L
	B=H-T
	if OS.has_feature("mobile"):
		var area=DisplayServer.get_display_safe_area()
		var scale2=size/Vector2(DisplayServer.screen_get_size())
		if area.has_area():
			L=maxf(L,area.position.x*scale2.x+10)
			T=maxf(T,area.position.y*scale2.y+8)
			R=minf(R,area.end.x*scale2.x-10)
			B=minf(B,area.end.y*scale2.y-8)
	hot=g.gestures.key if g.touch_mode else target(g.mpos)
	hits.clear()
	pages=1

func target(point:Vector2)->String:
	for i in range(hits.size()-1,-1,-1):
		if hits[i][0].has_point(point):return hits[i][1]
	return ""

func hit(id:String,a,b,c,d):
	hits.append([Rect2(a,b,c,d),id])

func fill(a,b,c,d,tone=INK):
	if c>0 and d>0:draw_rect(Rect2(a,b,c,d),tone)

func frame(a,b,c,d,tone=RIM,weight:=1.0):
	draw_rect(Rect2(a,b,c,d),tone,false,weight)

func line(a,b,c,d,tone=WHITE,weight:=1.0):
	draw_line(Vector2(a,b),Vector2(c,d),tone,weight,true)

func txt(value,a,b,h:=22,tone=WHITE,font=BODY,width=-1,align=HORIZONTAL_ALIGNMENT_LEFT):
	var text=str(value)
	if mobile and h>=18 and h<=26:
		h+=2
		b-=1
	var pts=h
	if width>0 and text.length()*h>width:
		var wt=font.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,h).x
		if wt>width:pts=maxi(14,floori(h*width/wt))
	draw_string(font,Vector2(round(a),round(b+h*.89+pts*.08)),text,align,width,pts,tone)

func center(value,a,b,width,h:=22,tone=WHITE,font=BOLD):
	txt(value,a,b,h,tone,font,width,HORIZONTAL_ALIGNMENT_CENTER)

func right(value,a,b,width,h:=22,tone=WHITE,font=BODY):
	txt(value,a,b,h,tone,font,width,HORIZONTAL_ALIGNMENT_RIGHT)

func para(value,a,b,width,h:=22,tone=SOFT,maxlines:=3):
	draw_multiline_string(BODY,Vector2(a,b+h),value,HORIZONTAL_ALIGNMENT_LEFT,width,h,maxlines,tone,TextServer.BREAK_MANDATORY|TextServer.BREAK_WORD_BOUND|TextServer.BREAK_ADAPTIVE)

func spaced(value,a,b,h,gap,tone=WHITE,font=BOLD):
	for ch in value:
		txt(ch,a,b,h,tone,font)
		a+=font.get_string_size(ch,HORIZONTAL_ALIGNMENT_LEFT,-1,h).x+gap

func cross(a,b,r=5,tone=WHITE):
	line(a-r,b,a+r,b,tone)
	line(a,b-r,a,b+r,tone)

func hatch(a,b,n,tone=GREY):
	for i in n:line(a+6*i,b+10,a+6*i+5,b,tone,2.4)

func time_text(seconds):
	var n=int(seconds)
	return "%02d:%02d:%02d"%[n/3600,n%3600/60,n%60]

func poly(a,b,points,shade,stroke=0.0):
	var vs=PackedVector2Array()
	for i in range(0,points.size(),2):vs.append(Vector2(a+points[i],b+points[i+1]))
	if stroke:draw_polyline(vs,shade,stroke,true)
	else:draw_colored_polygon(vs,shade)

func cut(a,b,c,d,shade,k=13,stroke=0.0):
	poly(a,b,[0,k,k,0,c-k,0,c,k,c,d-k,c-k,d,k,d,0,d-k,0,k],shade,stroke)

func rivet(a,b):
	draw_circle(Vector2(a,b+1),4.3,BLACK,true,-1,true)
	draw_circle(Vector2(a,b),3.4,RIM,true,-1,true)
	line(a-2,b+2,a+2,b-2,BLACK,1.6)

func casing(a,b,c,d,k=17):
	cut(a+1,b+7,c,d,Color(0,0,0,.23),k)
	cut(a,b+3,c,d,BLACK,k)
	cut(a,b,c,d,STEEL,k)
	cut(a+1,b+1,c-2,d-2,GREY,k-1,1.6)
	cut(a+4,b+4,c-8,d-8,INK,k-2)
	cut(a+7,b+7,c-14,d-14,Color("474747"),k-4,1)
	line(a+k,b+1,a+c-k,b+1,SOFT,1.5)
	for i in [a+15,a+c-15]:
		for j in [b+15,b+d-15]:rivet(i,j)
	hit("_",a,b,c,d)

func keycap(a,b,c,d,bright=false,k=10):
	cut(a,b+3,c,d,BLACK,k)
	cut(a,b,c,d,SOFT if bright else STEEL,k)
	cut(a+1,b+1,c-2,d-2,WHITE if bright else RIM,k-1,1.25)
	poly(a+2,b+2,[k,0,c-4-k,0,c-4,k,c-4,d*.32,0,d*.57,0,k],Color(1,1,1,.08))
	line(a+k,b+1,a+c-k,b+1,WHITE if bright else GREY,1.4)
	line(a+k,b+d-3,a+c-k,b+d-3,GREY if bright else SHELL,2)

func button(id,label,a,b,c,d,active:=false,h:=24,enabled:=true):
	var on=enabled and (active or hot==id)
	if enabled and g.touch_mode and hot==id:b+=3
	if enabled:keycap(a,b,c,d,on)
	else:cut(a,b,c,d,SHELL,10)
	center(label,a+8,b+(d-h)*.5-4,c-16,h,(INK if on else WHITE) if enabled else GREY)
	if on:
		poly(a+4,b+d*.5,[0,-5,6,0,0,5],INK)
		poly(a+c-4,b+d*.5,[0,-5,-6,0,0,5],INK)
	hit(id if enabled else "_",a,b,c,d)

func progress(a,b,c,d,amount):
	fill(a,b,c,d,Color("494949"))
	fill(a,b,c*clampf(amount,0.0,1.0),d,WHITE)
	for i in range(1,10):fill(a+c*i/10.0,b,2,d,INK)

func dial(pos,r,bright=false,teeth=32):
	draw_circle(pos+Vector2(0,5),r+3,Color(0,0,0,.25),true,-1,true)
	for pair in [[r+2,BLACK],[r,SOFT],[r-2,STEEL],[r-6,BLACK],[r-9,WHITE if bright else SHELL]]:
		draw_circle(pos,pair[0],pair[1],true,-1,true)
	draw_arc(pos,r-5,PI,TAU,64,GREY,1.6,true)
	for i in teeth:
		var v=Vector2.from_angle(TAU*i/teeth)
		draw_line(pos+v*(r-9),pos+v*(r-(15 if i%4==0 else 12)),RIM,1.6,true)

func plate(id,a,b,side,alpha=1.0):
	if not plates.has(id):
		var path="res://art/plates/"+id+".webp"
		if not ResourceLoader.exists(path):return
		if plates.size()>=28:plates.erase(plates.keys().front())
		plates[id]=load(path)
	else:
		var texture=plates[id]
		plates.erase(id)
		plates[id]=texture
	draw_texture_rect(plates[id],Rect2(a,b,side,side),false,Color(1,1,1,alpha))

func slice(items:Array,n:int)->Array:
	pages=maxi(1,ceili(float(items.size())/n))
	g.page=clampi(g.page,0,pages-1)
	return items.slice(g.page*n,(g.page+1)*n)

# Line symbols are cut to the same 48-unit die, with a custom stroke for every tool.
const STAMPS={
	"stock":[[3,19,24,5,45,19,45,43,3,43,3,19],[12,43,12,23,36,23,36,43],[13,30,35,30],[13,37,35,37]],
	"projects":[[5,42,5,22,18,22,18,12,29,12,29,20,40,20,40,42,5,42],[11,31,11,37],[23,22,23,37],[34,27,34,37],[18,11,18,3,32,3,28,7,32,10,18,10]],
	"book":[[24,42,16,37,4,37,4,7,16,7,24,12,32,7,44,7,44,37,32,37,24,42,24,12],[10,17,17,18],[10,24,17,25],[31,18,38,17],[31,25,38,24]],
	"build":[[8,42,24,26,30,32,14,48],[19,12,31,24,38,17,26,5,16,3,7,8,15,8,19,12],[33,22,39,28,45,22,39,16],[18,17,28,27]],
	"map":[[3,11,16,5,32,11,45,5,45,37,32,43,16,37,3,43,3,11],[16,5,16,37],[32,11,32,43]],
	"trade":[[5,16,38,16,28,6],[43,32,10,32,20,42]],
	"research":[[15,5,33,5],[18,6,18,19,5,39,8,43,40,43,43,39,30,19,30,6],[13,29,35,29],[20,36,24,36]],
	"plan":[[6,6,21,6,21,18,6,18,6,6],[12,18,12,36,26,36],[12,26,32,26,32,18],[26,30,42,30,42,42,26,42,26,30],[27,6,42,6,42,18,27,18,27,6]],
	"erase":[[6,12,42,12],[17,10,17,5,31,5,31,10],[10,13,13,43,35,43,38,13],[20,19,21,36],[28,19,27,36]],
	"rail":[[16,4,9,44],[32,4,39,44],[10,10,38,10],[8,20,40,20],[6,31,42,31],[3,42,45,42]],
	"home":[[5,22,24,5,43,22],[11,18,11,42,37,42,37,18],[20,42,20,28,28,28,28,42]],
	"menu":[[5,11,43,11],[5,24,43,24],[5,37,43,37]],
	"save":[[6,6,34,6,42,14,42,42,6,42,6,6],[15,7,15,18,31,18,31,7],[15,42,15,27,33,27,33,42]],
	"copy":[[6,33,6,6,33,6,33,11],[16,16,42,16,42,42,16,42,16,16],[23,29,35,29],[29,23,29,35]],
	"inspect":[[32,32,44,44],[6,21,10,11,20,6,30,10,36,20,32,30,21,36,11,31,6,21],[14,21,28,21],[21,14,21,28]],
	"tilt":[[3,23,24,9,45,23,24,37,3,23],[24,15,24,30],[17,23,31,23]],
	"power":[[27,3,9,28,23,28,19,45,39,20,25,20,27,3]],
	"money":[[5,13,24,4,43,13,24,22,5,13],[5,23,24,32,43,23],[5,33,24,42,43,33]],
	"pause":[[16,8,16,40],[32,8,32,40]],
	"play":[[13,7,39,24,13,41,13,7]],
	"close":[[9,9,39,39],[9,39,39,9]],
	"next":[[15,7,32,24,15,41]],
	"prev":[[33,7,16,24,33,41]]
}

func glyph(id,at:Vector2,side:float,tone=WHITE):
	var f=side/48.0
	for stroke in STAMPS[id]:
		var pts=PackedVector2Array()
		for j in range(0,stroke.size(),2):
			pts.append(at+Vector2(stroke[j]-24,stroke[j+1]-24)*f)
		draw_polyline(pts,tone,f*(7 if id=="pause" else 3.7),true)

func icon_button(id,symbol,pos,r):
	dial(pos,r,hot==id,16)
	glyph(symbol,pos,r*.91,INK if hot==id else WHITE)
	hit(id,pos.x-r,pos.y-r,r*2,r*2)
