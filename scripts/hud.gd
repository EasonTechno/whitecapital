extends Control
## A single coordinate system for drawing and hit testing at any canvas scale.
const C=preload("res://sim/catalog.gd")
const F=preload("res://sim/factory.gd")
const P=preload("res://sim/planner.gd")
const BP=preload("res://sim/blueprints.gd")
var plates={}
const BODY=preload("res://art/text.otf")
const BOLD=preload("res://art/bold.otf")
const TYPE=preload("res://art/type.otf")
const MARK=preload("res://art/mark.svg")
const INK=Color("191919")
const DEEP=Color("353535")
const GREY=Color("626262")
const LINE=Color("bcbcbc")
const FOG=Color("ececec")
const WHITE=Color("fafafa")
const TABS=["build","book","plan","stock","trade","research","stats","map","erase"]
const NAMES=["建造","工艺册","排产","仓库","订单","研究","电网","地图","拆除"]
const SHORTS=["B","TAB","P","I","O","T","F2","M","X"]
var g
var s
var w
var W:float
var H:float
var mx:float
var my:float
var x:float
var y:float
var list_y:float
var hits=[]
var input_box=LineEdit.new()
var pages=1
var hot=""

func setup():
	for id in C.BUILD:
		plates[id]=load("res://art/plates/"+id+".webp")
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	add_child(input_box)
	input_box.placeholder_text="搜索物料、工艺或设备"
	input_box.add_theme_font_override("font",BODY)
	input_box.add_theme_font_size_override("font_size",17)
	for item in ["font_color","font_selected_color","caret_color"]:input_box.add_theme_color_override(item,INK)
	input_box.add_theme_color_override("selection_color",LINE)
	input_box.add_theme_color_override("font_placeholder_color",GREY)
	for state in ["normal","focus"]:
		var box=StyleBoxFlat.new()
		box.bg_color=FOG
		box.content_margin_left=15
		box.border_width_bottom=2
		box.border_color=INK if state=="focus" else LINE
		input_box.add_theme_stylebox_override(state,box)
	input_box.visible=false
	input_box.text_changed.connect(func(q):g.query=q.to_lower().strip_edges();g.page=0)

func target(point:Vector2)->String:
	for i in range(hits.size()-1,-1,-1):
		if hits[i][0].has_point(point):return hits[i][1]
	return ""

func hit(id:String,a,b,c,d):
	hits.append([Rect2(a,b,c,d),id])

func fill(a,b,c,d,tone=INK):
	if c<=0 or d<=0:return
	draw_rect(Rect2(a,b,c,d),tone)

func frame(a,b,c,d,tone=LINE,weight:=1.0):
	draw_rect(Rect2(a,b,c,d),tone,false,weight)

func line(a,b,c,d,tone=INK,weight:=1.0):
	draw_line(Vector2(a,b),Vector2(c,d),tone,weight,true)

func txt(value,a,b,h:=16,tone=INK,font=BODY,width=-1,align=HORIZONTAL_ALIGNMENT_LEFT):
	draw_string(font,Vector2(round(a),round(b+h)),str(value),align,width,h,tone)

func center(value,a,b,width,h:=16,tone=INK,font=BOLD):
	txt(value,a,b,h,tone,font,width,HORIZONTAL_ALIGNMENT_CENTER)

func right(value,a,b,width,h:=16,tone=INK,font=BODY):
	txt(value,a,b,h,tone,font,width,HORIZONTAL_ALIGNMENT_RIGHT)

func para(value,a,b,width,h:=16,tone=DEEP,maxlines:=3):
	draw_multiline_string(BODY,Vector2(a,b+h),value,HORIZONTAL_ALIGNMENT_LEFT,width,h,maxlines,tone,TextServer.BREAK_MANDATORY|TextServer.BREAK_WORD_BOUND|TextServer.BREAK_ADAPTIVE)

func spaced(value,a,b,h,gap,tone=INK,font=BOLD):
	for ch in value:
		txt(ch,a,b,h,tone,font)
		a+=font.get_string_size(ch,HORIZONTAL_ALIGNMENT_LEFT,-1,h).x+gap

func card(a,b,c,d,block:=true):
	fill(a+4,b+5,c,d,Color(0,0,0,.115))
	fill(a,b,c,d,WHITE)
	frame(a,b,c,d,INK)
	if block:hit("_",a,b,c,d)

func button(id,label,a,b,c,d,active:=false,h:=16,enabled:=true):
	var over=id==hot and enabled
	var back=DEEP if active and over else (INK if active or over else WHITE)
	fill(a,b,c,d,back if enabled else FOG)
	frame(a,b,c,d,INK if enabled else LINE)
	center(label,a,b+(d-h)*.5-2,c,h,(WHITE if active or over else INK) if enabled else GREY)
	hit(id if enabled else "_",a,b,c,d)

func progress(a,b,c,d,amount):
	fill(a,b,c,d,Color("d8d8d8"))
	fill(a,b,c*clampf(amount,0.0,1.0),d,INK)

func cross(a,b,r=5,tone=INK):
	line(a-r,b,a+r,b,tone)
	line(a,b-r,a,b+r,tone)

func hatch(a,b,n,tone=INK):
	for i in n:line(a+5*i,b+9,a+5*i+4,b,tone,1.55)

func time_text(seconds):
	var n=int(seconds)
	return "%02d:%02d:%02d"%[n/3600,n%3600/60,n%60]

func tag(text,a,b,invert:=false):
	var width=BOLD.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x+16
	fill(a,b,width,24,INK if invert else FOG)
	txt(text,a+8,b+3,14,WHITE if invert else DEEP,BOLD)
	return width

func _draw():
	if not g:return
	s=g.s
	w=g.w
	W=size.x
	H=size.y
	mx=g.mpos.x
	my=g.mpos.y
	hot=target(g.mpos)
	hits.clear()
	pages=1
	if w.title:
		if g.panel=="gallery":gallery()
		else:cover()
	elif not g.hidden_ui:
		district()
	if g.panel not in ["","gallery"]:popup()
	if g.toast_timer>0 and g.toast!="":
		var tw=BODY.get_string_size(g.toast,HORIZONTAL_ALIGNMENT_LEFT,-1,16).x+50
		fill((W-tw)/2,H-169,tw,42,INK)
		center(g.toast,(W-tw)/2,H-158,tw,16,WHITE,BODY)
	if g.panel=="" and not g.hidden_ui and not w.title and w.building!="" and w.hover!=w.NONE and hot=="":
		var issue=""
		if w.building=="stamp":issue=BP.issue(s,w.preview_plan,w.hover)
		elif w.building not in ["erase","capture"]:issue=s.allowed(w.building,w.hover,g.tool_recipe)
		if issue!="":
			var tw=BODY.get_string_size(issue,HORIZONTAL_ALIGNMENT_LEFT,-1,15).x+22
			var a=clampf(mx+18,14,W-tw-14)
			fill(a,my-37,tw,30,INK)
			txt(issue,a+11,my-32,15,WHITE)
	if DisplayServer.get_name()!="headless":
		Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if hot not in ["","_"] else Input.CURSOR_ARROW)

func cover():
	var a=round(W*.059)
	var b=round(H*.20)
	line(a,70,W-a,70,INK,1.5)
	draw_texture_rect(MARK,Rect2(a,29,29,29),false)
	spaced("WHITE CAPITAL",a+42,34,14,2.9)
	right("工 业 建 造     /     第  一  卷",W-460-a,33,460,14,DEEP,BOLD)
	line(a,H-72,W-a,H-72)
	for i in [a,W-a]:
		for j in [70,H-72]:cross(i,j,4)
	txt("白都",a-7,b-28,130,INK,TYPE)
	spaced("WhiteCapital".to_upper(),a+4,b+132,21,7.0)
	line(a,b+198,a+286,b+198)
	txt("从一炉生铁，到七十二座气候塔。",a,b+216,17,GREY)
	var y0=b+294
	var entries=[["resume","继续建设"],["start","新建工业区"],["gallery_open","机械图鉴"],["settings","系统设置"],["quit","离开"]]
	if not g.can_load:entries.pop_front()
	for i in entries.size():
		var id=entries[i][0]
		var row=y0+52*i
		var on=i==0 or hot==id
		if on:fill(a,row,286,49,INK if hot!=id else Color("3b3b3b"))
		else:line(a,row+49,a+286,row+49,LINE)
		txt("0"+str(i+1),a+14,row+15,13,FOG if on else GREY)
		txt(entries[i][1],a+59,row+11,19,WHITE if on else INK,BOLD)
		txt("→",a+245,row+9,22,WHITE if on else GREY)
		hit(id,a,row,286,49)
	hatch(a,H-46,9)
	txt("WC   /   0.1.0",a+62,H-50,13,GREY,BOLD)
	right("图 01     矿冶联合工场      /      正交投影",W-a-480,H-51,480,14,DEEP)
	if hot=="gallery_open":frame(a-5,y0+52*(entries.size()-3)-5,296,59,INK)

func gallery():
	var k=C.BUILD.keys()[g.gallery]
	var info=C.BUILD[k]
	var a=78
	var b=H*.25
	txt("机 械 图 鉴     /     %02d   —   %02d"%[g.gallery+1,C.BUILD.size()],a,60,16,INK,BOLD)
	button("back","返回  ESC",W-198,50,125,40)
	spaced("PLATE  %02d"%(g.gallery+1),a,b,16,3.0,GREY)
	txt(info[0],a-3,b+43,53,INK,BOLD)
	line(a,b+135,a+325,b+135)
	para(info[4],a,b+168,325,18)
	txt("额定功率     %s kW"%abs(info[2]),a,b+286,16)
	txt("可用工艺     %02d"%s.recipes(k,false).size(),a,b+326,16)
	txt("开放章节     %02d"%(info[3]+1),a,b+366,16)
	button("gallery:-1","←   上一台",a,H-142,148,52)
	button("gallery:1","下一台   →",a+158,H-142,148,52,true)
	right("拖动模型旋转    /    滚轮换页",W-482,H-103,404,16,GREY)

func district():
	map_labels()
	if w.building in ["stamp","capture"] and w.hover!=w.NONE:plot()
	fill(0,0,W,69,WHITE)
	hit("_",0,0,W,69)
	line(0,69,W,69,INK,1.5)
	draw_texture_rect(MARK,Rect2(24,16,37,37),false)
	txt("白都",74,12,31,INK,TYPE)
	spaced("WC",150,26,13,2.5,GREY)
	for i in [204,395,644,818]:line(i,17,i,51,LINE)
	txt("运营资金",226,12,13,GREY)
	txt("%s"%s.money,225,28,21,INK,BOLD)
	txt("用电 / 供电   kW",416,12,13,GREY)
	txt("%d  /  %d"%[roundi(s.demand),roundi(s.supply)],416,28,20,INK,BOLD)
	progress(540,39,80,6,s.factor)
	hit("stats",395,0,249,66)
	txt("运转 / 断联",666,12,13,GREY)
	txt("%02d  /  %02d"%[s.running,s.offline],665,28,20,INK,BOLD)
	hit("stats",644,0,174,66)
	var tt=W-591
	txt("生产时间",tt,12,13,GREY)
	txt(time_text(s.elapsed),tt,28,20,INK,BOLD)
	for i in 5:
		var m=[0,1,3,8,24][i]
		button("pause" if m==0 else "speed:"+str(m),"Ⅱ" if m==0 else "%d×"%m,W-451+i*58,15,54,38,g.paused_now() if not m else not g.paused_now() and g.speed==m,16)
	button("save","保存",W-149,15,60,38)
	button("menu","菜单",W-83,15,60,38)
	goal_card()
	if w.building!="":tool_card()
	elif w.selected!=w.NONE:inspect_card()
	var a=(W-936)/2
	var b=H-106
	card(a,b,936,80)
	for i in TABS.size():
		var xx=a+i*104
		var inv=TABS[i]==hot or (TABS[i]=="erase" and w.building=="erase")
		if inv:fill(xx,b,104,80,INK)
		if i>0:line(xx,b+12,xx,b+68,LINE)
		var color=WHITE if inv else INK
		icon(i,Vector2(xx+52,b+26),color)
		center(NAMES[i],xx,b+46,104,16,color)
		txt(SHORTS[i],xx+6,b+3,10,color if inv else GREY)
		hit(TABS[i],xx,b,104,80)
	txt("Q / E   旋转     滚轮  缩放",24,H-84,14,DEEP,BOLD)
	txt("WASD  平移     H  隐藏界面",24,H-57,14,DEEP,BOLD)
	if w.hover!=w.NONE:
		var p=w.hover
		var ore=s.name_of(s.deposits[p]) if s.deposits.has(p) else "空地"
		if s.sites.has(p):ore=C.BUILD[s.sites[p].k][0]
		right(ore+"    [ %d , %d ]"%[p.x,p.y],W-238,H-80,210,15,DEEP,BOLD)
	button("home","回到中心",W-201,H-54,96,32,false,14)
	button("help","帮助",W-99,H-54,70,32,false,14)

func icon(i:int,at:Vector2,tone):
	var routes=[
		[[0,27,0,12,11,6,11,13,22,6,22,13,25,13,25,0,30,0,32,27,0,27],[6,19,6,23],[13,19,13,23],[20,19,20,23]],
		[[16,6,12,4,0,4,0,26,11,26,16,28,21,26,32,26,32,4,20,4,16,6,16,28],[5,11,11,11],[5,16,11,16],[21,11,27,11],[21,16,27,16]],
		[[0,3,11,3,11,12,0,12,0,3],[5,12,5,25,19,25],[16,21,20,25,16,29],[21,18,32,18,32,29,21,29,21,18],[12,7,27,7,27,15]],
		[[1,29,1,10,16,1,31,10,31,29,1,29],[7,29,7,14,25,14,25,29],[7,19,25,19],[7,24,25,24]],
		[[6,4,2,4,2,29,30,29,30,4,25,4],[10,1,22,1,22,7,10,7,10,1],[8,14,24,14],[8,20,20,20]],
		[[10,1,22,1],[13,1,13,11,3,26,4,29,28,29,29,26,19,11,19,1],[9,18,23,18],[16,22,17,22]],
		[[18,0,5,17,14,17,12,30,27,12,18,12,20,0,18,0]],
		[[1,5,11,1,21,5,31,1,31,25,21,29,11,25,1,29,1,5],[11,1,11,25],[21,5,21,29]],
		[[1,4,13,4,13,1,19,1,19,4,31,4],[5,5,8,29,24,29,27,5],[13,10,14,23],[19,10,18,23]]
	]
	for route in routes[i]:
		var points=PackedVector2Array()
		for j in range(0,route.size(),2):points.append(at+Vector2(route[j]-16,route[j+1]-14)*.87)
		draw_polyline(points,tone,1.9,true)

func map_labels():
	if w.zoom<39:
		for p in w.ores:
			var ore=s.deposits[p]
			if w.building in ["mine","pump"] and C.RECIPES[ore][0]!=w.building:continue
			if g.tool_recipe!="" and s.is_extractor(w.building) and g.tool_recipe!=ore:continue
			var pos=w.cam.unproject_position(w.position_at(p))
			var text=s.name_of(ore)
			var width=14*text.length()+16
			if pos.x<0 or pos.x>W or pos.y<54 or pos.y>H-138:continue
			var focus=w.building in ["mine","pump"] or w.hover==p or w.selected==p
			fill(pos.x-width/2,pos.y+16,width,24,INK if focus else WHITE)
			frame(pos.x-width/2,pos.y+16,width,24,INK if focus else LINE)
			center(text,pos.x-width/2,pos.y+18,width,14,WHITE if focus else INK)
	for p in w.structures:
		if not s.sites.has(p):continue
		var b=s.sites[p]
		var trouble=b.dist<0 or b.status in ["缺电","降载"]
		if not trouble and (not g.labels or b.k=="rail" or w.zoom>48):continue
		var pos=w.cam.unproject_position(w.position_at(p)+Vector3.UP*(w.structures[p].get_meta("height")+.16))
		var label=b.status if trouble else C.BUILD[b.k][0]+"  "+b.status
		tag(label,pos.x-label.length()*7-7,pos.y-21,trouble)

func goal_card():
	var goal=s.goal()
	var a=25
	var b=94
	var height=191+36*goal[2].size()
	if s.chapter>=12:height=218
	card(a,b,303,height)
	hatch(a+20,b+24,6)
	txt("城市工程   /   %02d  —  12"%mini(s.chapter+1,12),a+64,b+17,14,GREY,BOLD)
	txt(goal[0] if s.chapter<12 else "气候塔已落成",a+19,b+44,29,INK,BOLD)
	if s.chapter>=12:
		para("环城工程已完工。你仍可以扩建工业区，承接新的订单。",a+20,b+92,258)
		button("towers","前往环城塔群",a+20,b+158,260,40,true)
		return
	para(goal[1],a+20,b+88,266,14,DEEP,2)
	var row=b+146
	for k in goal[2]:
		var on=s.stock.get(k,0)
		var n=goal[2][k]
		txt(s.name_of(k)+"  ↗",a+20,row-8,15,DEEP,BOLD)
		right("%d / %d"%[on,n],a+141,row-8,141,15)
		progress(a+20,row+16,262,4,float(on)/n)
		hit("source:"+k,a+17,row-9,266,33)
		row+=36
	var ready=s.have(goal[2])
	button("deliver" if ready else "plan","交付   +%d"%goal[3] if ready else "查看排产",a+17,row+1,157,33,ready,15)
	button("trade","订单",a+181,row+1,103,33,false,15)
	if not s.order.is_empty():
		fill(a,b+height+11,303,41,INK)
		txt("自动排产   /   待派 %d 道工艺"%s.order.size(),a+15,b+height+21,15,WHITE,BOLD)
		hit("plan",a,b+height+11,303,41)

func tool_card():
	var a=W-340
	var b=94
	var k=w.building
	card(a,b,315,223)
	if k in ["capture","stamp"]:
		txt("框选图纸" if k=="capture" else g.plan_name,a+20,b+14,24,INK,BOLD)
		button("cancel","×",a+259,b+13,38,35)
		if k=="capture":
			para("点击矩形的第一个角，再点对角。第一格是定位点。最多保存 64 个设施。",a+20,b+64,271)
		else:
			para("整线 %d 个设施，造价 %d。白块为机器，黑块为货轨，交叉线代表冲突。"%[w.preview_plan.size(),BP.price(w.preview_plan)],a+20,b+64,271)
			txt("R 旋转   %d°"%[w.rotation_id*90],a+20,b+142,15,INK,BOLD)
		txt("左键确认    ·    右键取消",a+20,b+178,15,GREY)
		return
	var erase=k=="erase"
	var name1="拆除工具" if erase else C.BUILD[k][0]
	txt(name1,a+20,b+14,25,INK,BOLD)
	button("cancel","×",a+259,b+13,38,35)
	para("点击设施拆除并退回造价。最后一座货运站受保护。" if erase else C.BUILD[k][4],a+20,b+67,272,16)
	if not erase:
		txt("造价  %d     /     R 旋转   %d°"%[C.BUILD[k][1],w.rotation_id*90],a+20,b+137,16,INK,BOLD)
		if g.tool_recipe!="":txt(C.RECIPES[g.tool_recipe][1],a+20,b+112,15)
	txt("左键放置或操作    ·    右键取消",a+20,b+178,15,GREY)

func inspect_card():
	var p=w.selected
	var a=W-365
	var b=94
	var address="%d,%d"%[p.x,p.y]
	if not s.sites.has(p):
		if not s.deposits.has(p):return
		var ore=s.deposits[p]
		var kind=C.RECIPES[ore][0]
		card(a,b,340,194)
		txt("地质勘探   /   "+address,a+18,b+14,15,GREY,BOLD)
		txt(s.name_of(ore),a+18,b+47,27,INK,BOLD)
		button("deselect","×",a+285,b+14,37,35)
		txt("持续开采    ·    第 %02d 章开放"%(C.RECIPES[ore][5]+1),a+18,b+92,15,GREY)
		button("make:"+ore,"建造"+C.BUILD[kind][0],a+18,b+134,304,39,true)
		return
	var d=s.sites[p]
	var r=C.RECIPES.get(d.r)
	var ht=604 if r else 268
	card(a,b,340,ht)
	txt("设备档案    /    "+address,a+18,b+16,14,GREY,BOLD)
	txt(C.BUILD[d.k][0],a+18,b+48,26,INK,BOLD)
	button("deselect","×",a+285,b+14,37,35)
	tag(d.status,a+195,b+55,true)
	line(a+18,b+95,a+322,b+95,LINE)
	if r:
		txt(r[1],a+18,b+113,20,INK,BOLD)
		right("%d 批"%d.qty,a+208,b+115,114,17,GREY)
		progress(a+18,b+156,303,7,d.t/s.duration(d))
		txt("每批 %.1f 秒     货程 %d 格     等级 %d"%[s.duration(d),maxi(0,d.dist),d.lv+1],a+18,b+176,15,GREY)
		txt("进料",a+18,b+213,14,GREY,BOLD)
		para(s.goods_text(r[2]) if r[2] else "自然资源",a+72,b+212,249,15,INK,2)
		txt("产出",a+18,b+263,14,GREY,BOLD)
		para(s.goods_text(r[3]),a+72,b+262,249,15,INK,2)
		button("detail:"+d.r,"工艺详情",a+18,b+322,147,36)
		button("recipes:"+d.k,"更换工艺",a+175,b+322,147,36,false,16,not s.is_extractor(d.k))
		txt("剩余批次   "+(str(maxi(0,d.limit-d.qty)) if d.limit else "连续"),a+18,b+380,15,INK,BOLD)
		for i in 4:button(["limit:-1","limit:1","limit:5","limit:0"][i],["−","+1","+5","连续"][i],a+148+i*44,b+375,41,32,false,14)
		button("toggle","停机" if d.on else "启动",a+18,b+427,147,35,d.on)
		button("priority","优先供料" if d.priority else "普通供料",a+175,b+427,147,35,d.priority)
		var cost=s.upgrade_price(d)
		if cost:
			txt("改良   "+s.goods_text(cost),a+18,b+482,14,GREY)
			button("enhance","改良提速",a+18,b+519,147,36,false,15,s.have(cost))
		button("remove","拆除  +%d"%d.paid,a+175,b+519,147,36)
		txt("工艺切换会退还在制原料。",a+18,b+568,14,GREY)
	else:
		para(C.BUILD[d.k][4],a+18,b+112,299,16)
		if d.k=="turbine":txt("额定供电   %d kW"%(180 if 5 in s.upgrades else 120),a+18,b+168,16,INK,BOLD)
		if d.k=="battery":txt("全网储能  %.1f / %.1f kWh"%[s.charge/3600,s.capacity/3600],a+18,b+168,16,INK,BOLD)
		button("focus:"+address,"定位",a+18,b+210,147,36)
		button("remove","拆除  +%d"%d.paid,a+175,b+210,147,36)

const POPUPS={
	"prints":"整线图纸","build":"工业建设","stock":"中央仓库","book":"工艺手册","recipes":"选择工艺",
	"research":"技术研究","map":"勘探图","stats":"运营监测","plan":"生产计划",
	"trade":"城市订单","menu":"调度室","settings":"系统设置","help":"值班手册",
	"overwrite":"重建工业区","reload":"读取进度","detail":"工艺详图","ending":"白都落成"
}
func popup():
	var k=g.panel
	hits.clear()
	fill(0,0,W,H,Color(0,0,0,.38))
	hit("back",0,0,W,H)
	x=round((W-1000)/2)
	y=round((H-740)/2)
	if k in ["menu","settings","overwrite","reload","ending"]:
		small_panel(k)
		return
	card(x,y,1000,740)
	hatch(x+29,y+38,6)
	txt(POPUPS[k],x+78,y+21,27,INK,BOLD)
	button("back","返回" if k=="detail" and g.crumb.size()>0 else "关闭",x+891,y+22,82,40,false,15)
	line(x+26,y+85,x+974,y+85,INK,1.5)
	if input_box.visible:
		input_box.position=Vector2(x+470,y+21)
		input_box.size=Vector2(391,42)
		hit("_",x+470,y+21,391,42)
	list_y=y+112
	match k:
		"build":build_list()
		"prints":print_list()
		"stock":stock_list()
		"book","recipes":recipe_list()
		"detail":detail_page()
		"trade":trade_page()
		"research":tech_page()
		"stats":stats_page()
		"map":map_page()
		"plan":schedule_page()
		"help":manual()
	if pages>1:
		button("page:-1","←",x+747,y+677,61,39,false,17,g.page>0)
		center("%02d / %02d"%[g.page+1,pages],x+812,y+687,96,15)
		button("page:1","→",x+911,y+677,61,39,false,17,g.page<pages-1)

func small_panel(k):
	var a=W/2-245
	var b=H/2-267
	if k in ["overwrite","reload","ending"]:b=H/2-154
	card(a,b,490,308 if k in ["overwrite","reload","ending"] else 534)
	txt(POPUPS[k],a+30,b+24,29,INK,BOLD)
	button("back","×",a+413,b+26,45,38)
	line(a+29,b+90,a+460,b+90)
	if k=="settings":
		var options=[["sound","所有声音",g.sound.enabled],["music","配乐 · 冬季时刻表",g.sound.music],
			["detail_level","精细描边与投影",w.fine],["grid","地块网格",w.grid],
			["labels","设备状态标签",g.labels],["fullscreen","全屏显示   F11",get_window().mode==Window.MODE_FULLSCREEN]]
		for i in options.size():
			var item=options[i]
			txt(item[1],a+32,b+121+61*i,18)
			button(item[0],"开" if item[2] else "关",a+358,b+112+61*i,102,40,item[2])
		txt("设置自动保存在当前设备上。",a+31,b+486,15,GREY)
	elif k=="menu":
		var opts=[["back","继续生产"],["save","保存进度    F5"],["reload","读取进度    F9"],["help","值班手册    F1"],["settings","系统设置"],["title","保存并返回标题"]]
		for i in opts.size():button(opts[i][0],opts[i][1],a+32,b+116+65*i,426,51,i==0,18)
	elif k=="ending":
		para("第七十二座气候塔在环城线上合拢。白都第一次在旱季听见了雨声。\n\n生产用时 %s，累计完成 %d 批。"%[time_text(s.elapsed),s.finished],a+30,b+109,427,17,DEEP,5)
		button("towers","查看塔群",a+29,b+238,203,42,true)
		button("back","继续建设",a+252,b+238,208,42)
	else:
		para("新工业区将在下次保存时替换当前进度。" if k=="overwrite" else "读取上一次保存的工业区。尚未保存的操作将丢失。",a+30,b+125,415,18)
		button("back","取消",a+29,b+230,204,48)
		button("new" if k=="overwrite" else "resume","确认",a+251,b+230,209,48,true)

func slice(items:Array,n:int)->Array:
	pages=maxi(1,ceili(float(items.size())/n))
	g.page=clampi(g.page,0,pages-1)
	if items.is_empty():center("未找到匹配项",x,y+350,1000,21,GREY)
	return items.slice(g.page*n,(g.page+1)*n)

func headers(fields:Array,positions:Array,row:float):
	for i in fields.size():txt(fields[i],x+positions[i],row,14,GREY,BOLD)
	line(x+27,row+33,x+972,row+33,LINE)

func build_list():
	txt("选址后在设备面板切换工艺。加工车间必须与货站或连通的货轨相邻。",x+30,y+106,16,GREY)
	button("prints","整线图纸   K",x+793,y+98,177,40,true)
	var entries=slice(C.BUILD.keys(),12)
	for i in entries.size():
		var id=entries[i]
		var def=C.BUILD[id]
		var a=x+28+(i%3)*319
		var b=y+154+floori(i/3.0)*126
		var unlocked=def[3]<=s.level()
		var on=hot=="tool:"+id and unlocked
		fill(a,b,304,111,INK if on else (WHITE if unlocked else FOG))
		frame(a,b,304,111,INK if unlocked else LINE)
		txt(def[0],a+105,b+10,17,WHITE if on else (INK if unlocked else GREY),BOLD)
		right(str(def[1])+" 资金" if unlocked else "%02d 章"%(def[3]+1),a+188,b+13,104,13,WHITE if on else GREY)
		draw_texture_rect(plates[id],Rect2(a+4,b+9,94,94),false,Color.WHITE if unlocked else Color(1,1,1,.66))
		para(def[4],a+105,b+41,190,13,WHITE if on else DEEP,3)
		hit("tool:"+id,a,b,304,111)
	txt("当前资金    %d        /        选中后按 R 旋转，右键取消。"%s.money,x+30,y+685,16,GREY)

func stock_list():
	var items=[]
	for k in C.GOODS:
		if g.query!="" and g.query not in (k+" "+s.name_of(k)):continue
		if s.stock.has(k) or s.made.has(k) or g.query!="" or k in s.goal()[2]:items.append(k)
	var rows=slice(items,9)
	headers(["物料","在库","累计产出","单价","出售操作","自动出售余量"],[37,233,357,496,596,825],list_y)
	for i in rows.size():
		var k=rows[i]
		var a=y+159+i*54
		var n=s.stock.get(k,0)
		button("source:"+k,s.name_of(k)+"  ↗",x+33,a,164,36,false,15)
		txt(n,x+233,a+5,17,INK,BOLD)
		txt(s.made.get(k,0),x+357,a+6,16)
		txt(s.unit_price(k),x+496,a+6,16)
		button("sell:"+k,"售 10",x+595,a,84,35,false,15,n>0)
		button("sell_all:"+k,"售全部",x+689,a,84,35,false,15,n>0)
		button("reserve:"+k,("保留 %d"%s.reserves[k]) if s.reserves.has(k) else "关闭",x+822,a,137,35,s.reserves.has(k),15)
		line(x+31,a+45,x+968,a+45,LINE)
	txt("点击保留量可循环切换。每秒自动出售超出保留量的库存，也会影响排产。",x+33,y+685,15,GREY)

func recipe_list():
	var subset=[]
	var choose=g.panel=="recipes"
	for id in C.RECIPES:
		var r=C.RECIPES[id]
		if g.book_filter!="" and r[0]!=g.book_filter:continue
		var words=" ".join([id,r[1],C.BUILD[r[0]][0],s.goods_text(r[3]),s.goods_text(r[2])])
		if g.query!="" and g.query not in words:continue
		subset.append(id)
	var rows=slice(subset,8)
	headers(["工艺","车间","每批产物","耗时","操作"],[35,240,390,679,791],list_y)
	for i in rows.size():
		var id=rows[i]
		var r=C.RECIPES[id]
		var a=y+157+i*62
		var ok=r[5]<=s.level()
		txt(r[1],x+35,a+8,17,INK if ok else GREY,BOLD)
		txt(C.BUILD[r[0]][0],x+240,a+8,16)
		para(s.goods_text(r[3]),x+390,a+6,274,15,DEEP,2)
		txt("%d 秒"%r[4],x+679,a+9,16)
		button("detail:"+id,"详情",x+790,a+2,74,37,false,15)
		button(("assign:" if choose else "make:")+id,("采用" if choose else "建造") if ok else "%02d 章"%(r[5]+1),x+876,a+2,89,37,ok,15,ok)
		line(x+30,a+51,x+970,a+51,LINE)
	txt("共 %d 道工艺      /      详情中可追溯上游材料。"%subset.size(),x+33,y+685,16,GREY)

func detail_page():
	var r=C.RECIPES[g.recipe]
	var ok=r[5]<=s.level()
	txt(r[1],x+35,y+116,36,INK,BOLD)
	txt("%s     /     %d 秒一批     /     %d kW     /     第 %02d 章开放"%[C.BUILD[r[0]][0],r[4],C.BUILD[r[0]][2],r[5]+1],x+35,y+181,17,GREY)
	para(C.BUILD[r[0]][4],x+35,y+224,690,17)
	draw_texture_rect(plates[r[0]],Rect2(x+725,y+89,204,204),false)
	for side in 2:
		var a=x+35+side*500
		var itemset=r[side+2]
		txt("投入    /    点击原料追溯" if side==0 else "产出    /    点击查看生产计划",a,y+293,16,GREY,BOLD)
		line(a,y+329,a+419,y+329)
		if not itemset:txt("从对应矿层直接采集。",a,y+362,17,GREY)
		for i in itemset.size():
			var k=itemset.keys()[i]
			var b=y+350+58*i
			button(("source:" if side==0 else "custom_plan:")+k,s.name_of(k)+"   × "+str(itemset[k]),a,b,236,41)
			txt("在库   "+str(s.stock.get(k,0)),a+266,b+9,16)
	txt("→",x+466,y+369,37,INK,BOLD)
	var current=s.sites.get(w.selected)
	if current and current.k==r[0] and not s.is_extractor(r[0]):
		button("assign:"+g.recipe,"切换选中设备",x+35,y+638,244,55,false,17,ok)
	button("make:"+g.recipe,"按此工艺建造   →",x+694,y+638,270,55,true,17,ok)
	if not g.crumb.is_empty():txt("追溯深度    %d"%g.crumb.size(),x+403,y+657,16,GREY)

func trade_page():
	txt("城市工程     %02d     /     %s"%[s.level()+1,s.goal()[0]],x+36,y+116,24,INK,BOLD)
	para(s.goal()[1],x+36,y+166,906,17)
	txt(s.goods_text(s.goal()[2]),x+36,y+222,18,INK,BOLD)
	if s.chapter<12:
		button("plan","查看排产",x+557,y+214,150,44)
		button("deliver","交付   +%d"%s.goal()[3],x+720,y+214,240,44,true,17,s.have(s.goal()[2]))
	else:txt("已完工",x+750,y+216,20)
	line(x+35,y+294,x+963,y+294)
	txt("临时委托",x+35,y+326,24,INK,BOLD)
	txt("承接任意一单后，委托板会刷新。",x+35,y+374,16,GREY)
	for i in s.contracts.size():
		var c=s.contracts[i]
		var row=y+430+75*i
		button("source:"+c[0],s.name_of(c[0])+"   ↗",x+35,row,213,43)
		txt("库存  %d / %d"%[s.stock.get(c[0],0),c[1]],x+293,row+9,17)
		txt("报酬   +%d"%c[2],x+561,row+9,17,INK,BOLD)
		button("contract:"+str(i),"立即交付",x+785,row,174,43,false,16,s.stock.get(c[0],0)>=c[1])
	txt("累计履行委托  %d  单"%s.deliveries,x+35,y+681,16,GREY)

func tech_page():
	txt("研究点    %d"%s.stock.get("science",0),x+33,y+107,19,INK,BOLD)
	txt("研究所用工业样品换取研究点。每项技术只需研发一次。",x+250,y+110,16,GREY)
	for i in F.UPGRADES.size():
		var tech=F.UPGRADES[i]
		var a=x+31+476*(i%2)
		var b=y+158+floori(i/2.)*125
		var own=i in s.upgrades
		frame(a,b,459,109,LINE)
		txt(tech[0],a+15,b+11,20,INK,BOLD)
		txt(tech[1],a+15,b+46,15,GREY)
		txt(s.goods_text(tech[2]),a+15,b+74,14,DEEP)
		button("buy:"+str(i),"已应用" if own else "研究",a+341,b+34,102,42,own,15,not own and s.have(tech[2]))
	button("source:science","研究点来源   ↗",x+32,y+669,187,43)

func stats_page():
	for i in 4:
		var a=x+34+i*238
		txt(["供电 / 负载   kW","电力满足率","储能   kWh","累计生产批次"][i],a,y+115,15,GREY)
		txt(["%d / %d"%[s.supply,s.demand],"%d %%"%roundi(s.factor*100),"%.1f / %.1f"%[s.charge/3600.0,s.capacity/3600.0],str(s.finished)][i],a,y+144,27,INK,BOLD)
	var b=y+235
	txt("电网记录     /     实线为负载，灰线为供电    ·    每 10 秒采样",x+34,b-31,15,GREY)
	fill(x+34,b,926,144,FOG)
	var peak=1.0
	for row in s.history:peak=maxf(peak,maxf(row[3],row[4]))
	for i in 5:line(x+34,b+i*36,x+960,b+i*36,LINE)
	for j in [4,3]:
		for i in range(1,s.history.size()):
			var u=s.history[i-1]
			var v=s.history[i]
			var end=x+960-(s.history.size()-1-i)*10.3
			line(end-10.3,b+140-136*u[j]/peak,end,b+140-136*v[j]/peak,GREY if j==4 else INK,2.6)
	if s.history.size()<2:center("正在采样",x,b+55,1000,17,GREY)
	var blocked=[]
	for d in s.sites.values():
		if d.dist<0 or d.status.begins_with("缺") or d.status=="降载":blocked.append(d)
	txt("生产异常    /    %d"%blocked.size(),x+34,y+402,18,INK,BOLD)
	if blocked.is_empty():txt("全部设备已联网，未检测到缺料或缺电。",x+34,y+457,16,GREY)
	else:
		var rows=slice(blocked,4)
		for i in rows.size():
			var site=rows[i]
			var a=y+449+i*50
			txt(C.BUILD[site.k][0],x+36,a+6,16)
			txt(str(site.p),x+245,a+6,16,GREY)
			txt(site.status,x+470,a+6,16,INK,BOLD)
			button("focus:%d,%d"%[site.p.x,site.p.y],"定位",x+827,a,133,35)
	txt("电力不足会使生产同步减速。连通蓄电站可以缓冲高峰负载。",x+34,y+681,15,GREY)

func map_page():
	var a=x+35
	var b=y+114
	var unit=7.3
	fill(a,b,584,584,FOG)
	for i in range(0,81,8):
		line(a+i*unit,b,a+i*unit,b+584,LINE)
		line(a,b+i*unit,a+584,b+i*unit,LINE)
	for p in s.deposits:
		var c=Vector2(a,b)+Vector2(p+Vector2i(40,40))*unit+Vector2.ONE*unit/2
		draw_circle(c,2.1,GREY)
	for p in s.sites:
		var c=Vector2(a,b)+Vector2(p+Vector2i(40,40))*unit
		fill(c.x,c.y,unit,unit,DEEP if s.sites[p].k=="rail" else INK)
		if s.sites[p].dist<0:cross(c.x+3,c.y+3,3,WHITE)
	var mid=Vector2(w.focus.x,w.focus.z)*.25+Vector2(40.5,40.5)
	frame(a+mid.x*unit-23,b+mid.y*unit-17,46,34,INK,2)
	frame(a,b,584,584,INK)
	if Rect2(a,b,584,584).has_point(g.mpos):
		var target_cell=Vector2i(int((mx-a)/unit)-40,int((my-b)/unit)-40)
		hit("pin:%d,%d"%[target_cell.x,target_cell.y],a,b,584,584)
		cross(mx,my,9)
	txt("80 × 80 地块",x+665,b,23,INK,BOLD)
	para("点击地图移动镜头。黑块是设施，圆点是资源。以下列出离镜头最近的空闲矿层。",x+665,b+51,288,16,DEEP,4)
	for i in F.MINERALS.size():
		var ore=F.MINERALS[i]
		var best=INF
		var pick=w.NONE
		for p in s.deposits:
			if s.deposits[p]!=ore or s.sites.has(p):continue
			var d=w.focus.distance_squared_to(w.position_at(p))
			if d<best:
				best=d
				pick=p
		if pick!=w.NONE:button("focus:%d,%d"%[pick.x,pick.y],"%s      [%d, %d]"%[s.name_of(ore),pick.x,pick.y],x+665,b+158+51*i,286,40)

func schedule_page():
	var targets=s.goal()[2] if g.goal_override.is_empty() else g.goal_override
	var result=P.plan(targets,s.stock if g.stocked else {},false)
	var in_progress=not s.order.is_empty()
	var batch_map=s.order if in_progress else result.batches
	var rows=slice(batch_map.keys(),7)
	txt(("待派工单" if in_progress else "目标    "+s.goods_text(targets)),x+33,y+109,19,INK,BOLD,720)
	if not in_progress:button("stocked","已抵扣库存" if g.stocked else "从零估算",x+805,y+102,159,38,g.stocked,15)
	if in_progress:
		txt("空闲车间将接取一批。队列清空后，最后一批仍需时间加工。",x+33,y+153,15,GREY)
	else:
		txt("共 %d 道工艺    /    %.0f 机器秒    /    净耗电 %.1f kWh    ·    未计物流和改良"%[result.batches.size(),result.seconds,result.power/3600.0],x+33,y+153,15,GREY)
	headers(["工艺","车间","批数","可用设施","操作"],[35,259,427,558,750],y+201)
	if rows.is_empty():
		fill(x+250,y+325,500,80,WHITE)
		center("仓库已备齐目标货物",x,y+348,1000,20,INK)
	for i in rows.size():
		var id=rows[i]
		var r=C.RECIPES[id]
		var n=0
		for site in s.sites.values():
			if site.dist>=0 and site.k==r[0] and (not s.is_extractor(site.k) or id==site.r):n+=1
		var a=y+246+i*45
		txt(r[1],x+35,a+5,16,INK,BOLD)
		txt(C.BUILD[r[0]][0],x+259,a+5,16)
		txt(batch_map[id],x+427,a+5,16)
		tag(str(n)+" 台" if n>0 else "需增建",x+559,a+2,n==0)
		button("detail:"+id,"详情",x+748,a,96,32,false,14)
		button("make:"+id,"增建",x+859,a,104,32,false,14,s.level()>=r[5])
		line(x+32,a+38,x+969,a+38,LINE)
	para("排产将接管联网加工车间，完成定额后自动停机。矿井、泵站和电站要自行建造并保持供应。若中途卖出原料或拆机，需重新计算计划。",x+34,y+578,915,15,GREY,2)
	button("schedule" if not in_progress else "stop_order","执行计划" if not in_progress else "取消并恢复连续生产",x+33,y+663,221,49,true,16,in_progress or not rows.is_empty())
	if not in_progress:
		button("stop_order","恢复连续生产",x+266,y+663,183,49)
		if g.goal_override.is_empty() and s.chapter<12:button("deliver","交付工程",x+462,y+663,171,49,false,16,s.have(s.goal()[2]))

func manual():
	var sections=[
		["01    第一炉生铁","开局矿井和炉子已经运转。约 33 秒后，点击左上角交付 12 件生铁。数字键 1 至 4 调速，空格暂停。"],
		["02    为货轨加一条支线","B 建造，K 选择整线图纸。货轨可按住拖画。车间要贴着货轨或货站，斜角无效。断网后原料仍留在车间。"],
		["03    换轨工程","在 (2, −1) 开煤矿，(1, −1) 再建一炉炼钢。沿轨建锻压机和轧钢厂。点设备可切换工艺，或用 P 排产。"],
		["04    自动排产","先备齐原料矿井、泵站和各类联网车间，计划按需换配方和限批。任务完成后可在 P 恢复连续生产。"],
		["05    查看上游和积压","Tab 工艺册可输入中文或英文物料编号。I 查看库存，按保留量出售余料。O 用临时订单赚取资金。"],
		["06    扩大供电","风力机持续供电。汽轮电站每 30 秒消耗一份煤。F2 可定位断网和缺料设备。T 进入研究。"],
		["07    镜头和操作","拖动平移，Q / E 旋转，方向键上下调俯角。滚轮缩放，Home 回中心。M 勘探，G 网格，H 隐藏界面。"],
		["08    修改与保存","R 旋转待建模型，X 拆除并退还造价。右键或 Esc 返回。每分钟自动保存，F5 手动保存，F9 读档。"]
	]
	for i in sections.size():
		var a=x+33+478*(i%2)
		var b=y+115+floori(i/2.)*144
		txt(sections[i][0],a,b,19,INK,BOLD)
		para(sections[i][1],a,b+39,438,16,DEEP,4)

func plot():
	if w.building=="capture":
		if g.anchor==w.NONE:return
		var p=Vector2i(mini(g.anchor.x,w.hover.x),mini(g.anchor.y,w.hover.y))
		var z=Vector2i(maxi(g.anchor.x,w.hover.x),maxi(g.anchor.y,w.hover.y))
		var poly=PackedVector2Array()
		for corner in [p,Vector2i(z.x+1,p.y),z+Vector2i.ONE,Vector2i(p.x,z.y+1),p]:
			poly.append(w.cam.unproject_position(w.position_at(corner)-Vector3(2,0,2)))
		draw_colored_polygon(poly,Color(0,0,0,.13))
		draw_polyline(poly,INK,2.5,true)
		return
	for part in w.preview_plan:
		var tile=w.hover+part[0]
		var invalid=s.allowed(part[1],tile,part[2])!=""
		var origin=w.position_at(tile)
		var pts=PackedVector2Array()
		for corner in [Vector3(-1.95,0,-1.95),Vector3(1.95,0,-1.95),Vector3(1.95,0,1.95),Vector3(-1.95,0,1.95),Vector3(-1.95,0,-1.95)]:
			pts.append(w.cam.unproject_position(origin+corner))
		draw_colored_polygon(pts,Color(0,0,0,.70) if part[1]=="rail" else Color(1,1,1,.75))
		draw_polyline(pts,INK,2.0,true)
		if invalid:
			draw_line(pts[0],pts[2],INK,3,true)
			draw_line(pts[1],pts[3],INK,3,true)
		elif part[1]!="rail":
			var middle=w.cam.unproject_position(origin)
			var h=minf(90,H/w.zoom*2.8)
			draw_texture_rect(plates[part[1]],Rect2(middle-Vector2.ONE*h*.5,Vector2.ONE*h),false)

func print_list():
	txt("先建设原料基地，再铺设产线。每张预制图都自带货运站。",x+31,y+110,16,GREY)
	button("capture","框选自定义图纸",x+737,y+102,230,43,true)
	var seq=slice(range(BP.PRESETS.size()+s.prints.size()),6)
	for j in seq.size():
		var i=seq[j]
		var a=x+31+477*(j%2)
		var b=y+174+floori(j/2.)*155
		var index=i-BP.PRESETS.size()
		var info=BP.PRESETS[i] if index<0 else ["自定义 %02d"%(index+1),0,"复制已建成的设备和工艺，不含升级、进度与库存。",s.prints[index]]
		var plan=info[3]
		var ok=info[1]<=s.level()
		frame(a,b,456,140,INK if ok else LINE)
		txt(info[0],a+143,b+11,19,DEEP if ok else GREY,BOLD)
		para(info[2],a+143,b+43,298,14,DEEP,3)
		txt("%d 资金"%BP.price(plan),a+143,b+104,15,GREY)
		button("stamp:"+str(i),"选择" if ok else "第 %02d 章"%[info[1]+1],a+333,b+94,110,36,false,15,ok)
		var lo=Vector2i.ZERO
		var hi=Vector2i.ZERO
		for e in plan:
			lo=lo.min(e[0])
			hi=hi.max(e[0])
		var dims=hi-lo+Vector2i.ONE
		var unit=minf(22,110./maxi(dims.x,dims.y))
		for e in plan:
			var q=Vector2(a+72,b+67)+(Vector2(e[0]-lo)-Vector2(dims-Vector2i.ONE)*.5)*unit
			var v=unit*.42
			fill(q.x-v,q.y-v,v*2,v*2,INK if e[1]=="rail" else (GREY if e[1]=="depot" else LINE))
			if e[1]=="depot":cross(q.x,q.y,v*.65,WHITE)
	txt("K 打开图纸    /    R 旋转    /    右键取消",x+33,y+685,15,GREY)
