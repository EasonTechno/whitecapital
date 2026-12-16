extends "res://scripts/panels.gd"

func _draw():
	if not g:return
	reset_face()
	if g.panel=="gallery":gallery()
	elif g.panel!="":popup()
	elif w.title:cover()
	elif not g.hidden_ui:district()
	if g.toast_timer>0 and g.toast!="" and not g.hidden_ui:
		var fs=25 if mobile else 19
		var width=mini(1030,BOLD.get_string_size(g.toast,HORIZONTAL_ALIGNMENT_LEFT,-1,fs).x+88)
		var row=B-225 if g.panel=="" else T+22
		var tone=Color(1,1,1,minf(g.toast_timer*4,1))
		cut((W-width)*.5,row,width,fs+32,Color(0,0,0,tone.a*.88),18)
		center(g.toast,(W-width)*.5+16,row+11,width-32,fs,tone)
	if DisplayServer.get_name()!="headless" and not g.touch_mode:
		Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if hot not in ["","_"] else Input.CURSOR_ARROW)

func cover():
	var a=L+W*.043
	var b=(H-820)/2
	var cx=a+162
	# A clockmaker's seal on the flyleaf.
	for r in [50,56]:
		draw_arc(Vector2(cx,b+78),r,0,TAU,64,INK,1.4,true)
	for i in 32:
		var v=Vector2.from_angle(TAU*i/32)
		draw_line(Vector2(cx,b+78)+v*56,Vector2(cx,b+78)+v*(65 if i%4==0 else 60),INK,1.6,true)
	draw_texture_rect(MARK,Rect2(cx-33,b+45,66,66),false)
	for d in [-1,1]:
		line(cx+d*72,b+78,cx+d*167,b+78,INK,1.7)
		cross(cx+d*167,b+78,5,INK)
	center("白都",a-24,b+123,372,159,INK,TYPE)
	spaced("WHITE CAPITAL",a+7,b+316,24,9.7,INK)
	line(a+6,b+369,a+319,b+369,INK)
	var entries=[["start","新建工业区"],["gallery_open","机械图鉴"],["settings","系统设置"],["quit","离开"]]
	if g.can_load:entries.push_front(["resume","继续建设"])
	if mobile:entries.pop_back()
	var step=95 if mobile else 75
	for i in entries.size():
		var id=entries[i][0]
		var row=b+393+i*step
		var on=hot==id or (i==0 and hot=="")
		if on:
			cut(a-15,row,356,step-7,INK,17)
			cut(a-11,row+4,348,step-15,RIM,14,1)
			hatch(a+272,row+step*.5-9,7)
		else:line(a+47,row+step-5,a+290,row+step-5,Color(0,0,0,.16))
		var tone=WHITE if on else INK
		var cy=row+step*.5-4
		poly(a+25,cy,[0,-7,7,0,0,7,-7,0,0,-7],tone,0 if on else 1.7)
		center(entries[i][1],a+38,cy-19,245,28,tone)
		hit(id,a-15,row,356,step-3)
	spaced("V  0.2.0",a+111,B-30,16,3,INK)
	right("白 都 工 业 局     /     第一工区",R-440,B-43,420,18,SHELL,BOLD)

func gallery():
	var id=C.BUILD.keys()[g.gallery]
	var info=C.BUILD[id]
	var a=L+12
	var b=H*.5-315
	casing(a,b,436,625)
	glyph("book",Vector2(a+56,b+58),43)
	spaced("机械图鉴",a+93,b+38,28,6)
	right("%03d / %03d"%[g.gallery+1,C.BUILD.size()],a+257,b+43,148,21,GREY)
	line(a+30,b+99,a+406,b+99,RIM)
	txt(info[0],a+31,b+118,42,WHITE,BOLD,374)
	para(info[4],a+32,b+195,364,23)
	var metrics=specs.get("railx" if id=="rail" else id,[])
	var readings=[["额定功率","%d kW"%abs(info[2])],["可用工艺",str(s.recipes(id,false).size())],["解锁章节","%02d"%(info[3]+1)]]
	if metrics:readings.append(["构件  /  动作组","%d   /   %d"%[metrics[0],metrics[2]]])
	for i in readings.size():
		var row=b+314+i*45
		txt(readings[i][0],a+32,row,21,GREY)
		right(readings[i][1],a+217,row,185,24,WHITE,BOLD)
	button("gallery:-1","←  上一台",a+28,b+515,184,81)
	button("gallery:1","下一台  →",a+222,b+515,184,81,true)
	button("back","返回",R-161,T+9,150,76)
	for i in 5:button("gallery_line:"+str(i),FAMILIES[i],W*.5-452+i*182,B-87,168,75,i==g.gallery/21)
	right("拖动机身旋转",R-228,B-66,208,21,INK,BOLD)

func district():
	map_labels()
	if w.hover!=w.NONE and w.building in ["stamp","capture"]:plot()
	elif w.building=="capture" and g.anchor!=w.NONE:
		var corner=w.cam.unproject_position(w.position_at(g.anchor))
		draw_circle(corner,20,BLACK,true,-1,true)
		cross(corner.x,corner.y,13)
	if g.rail_path:track_preview()
	if g.gestures.radial:
		wheel()
		return
	var selected=w.selected!=w.NONE
	var tools=w.building!=""
	instruments()
	if not tools and not (mobile and selected):objective()
	if tools:construction()
	elif selected:inspector()
	elif mobile:thumb_dock()
	else:dock()

func objective():
	var a=L
	var b=T
	var goal=s.goal()
	var finished=s.chapter>=12
	var done=not finished and s.have(goal[2])
	var rowh=63 if mobile else 42
	var width=334 if mobile else 304
	var dh=112+(0 if finished else rowh*goal[2].size())+(36 if not s.order.is_empty() else 0)
	# Locked metal chapter slug over the mission ledger.
	casing(a,b,width,dh)
	dial(Vector2(a+51,b+50),39,true,24)
	center("%02d"%mini(12,s.chapter+1),a+23,b+31,56,29,INK,TYPE)
	txt("城市工程" if not finished else "城市落成",a+106,b+13,17,GREY,BOLD)
	txt(goal[0],a+105,b+34,32,WHITE,BOLD)
	glyph("next",Vector2(a+width-43,b+49),26)
	hit("trade",a+4,b+4,width-8,88)
	var row=b+92
	if not finished:
		for item in goal[2]:
			var n=s.stock.get(item,0)
			var total=goal[2][item]
			txt(s.name_of(item),a+26,row,23 if mobile else 19,WHITE,BOLD,149)
			right("%d / %d"%[n,total],a+width-155,row,129,23 if mobile else 18,SOFT,BOLD)
			progress(a+26,row+rowh-14,width-52,6,float(n)/total)
			hit("source:"+item,a+13,row-4,width-26,rowh)
			row+=rowh
	if not s.order.is_empty():
		txt("待派工艺    %d"%s.order.size(),a+26,row,20)
		hit("plan",a,row,width,35)
	if done or finished:
		var h=74 if mobile else 55
		button("towers" if finished else "deliver","前往环城塔群" if finished else "交付    +%d"%goal[3],a+16,b+dh+7,width-32,h,true)

func instruments():
	var z=clampf((R-L-744)/530.0,1,1.25) if mobile else 1.0
	var height=69*z
	var length=530*z
	var a=(L+R-length)*.5-(13 if mobile else 0)
	var b=T
	casing(a,b,length,height,21)
	glyph("money",Vector2(a+40*z,b+height*.5),34*z)
	txt(s.money,a+68*z,b+14*z,int(26*z),WHITE,BOLD,105*z)
	for i in [170,373]:line(a+i*z,b+15,a+i*z,b+height-15,RIM)
	glyph("power",Vector2(a+202*z,b+height*.5),36*z)
	txt("%d / %d"%[s.demand,s.supply],a+229*z,b+9*z,int(21*z),WHITE,BOLD,133*z)
	progress(a+230*z,b+44*z,119*z,6,1.0 if s.demand>s.supply else s.demand/maxf(1,s.supply))
	if s.factor<.999:fill(a+230*z,b+44*z,119*z,6,Color(0,0,0,.5+.5*sin(g.clock*8)))
	glyph("build" if s.offline==0 else "close",Vector2(a+404*z,b+height*.5),29*z)
	txt("%02d / %02d"%[s.running,s.offline],a+428*z,b+18*z,int(19*z),SOFT,BOLD,84*z)
	hit("stock",a,b,169*z,height)
	hit("stats",a+170*z,b,360*z,height)
	var radius=48 if mobile else 35
	icon_button("menu","menu",Vector2(R-radius,b+radius),radius)
	var right_edge=R-radius*2-12
	if not mobile:
		icon_button("save","save",Vector2(right_edge-radius,b+radius),radius)
		right_edge-=radius*2+12
	var panel_w=255 if mobile else 219
	a=right_edge-panel_w
	casing(a,b,panel_w,radius*2)
	glyph("play" if g.paused else "pause",Vector2(a+36,b+radius),32)
	line(a+67,b+14,a+67,b+radius*2-14,RIM)
	center("暂停" if g.paused else time_text(s.elapsed),a+71,b+radius-15,106 if mobile else 95,22 if mobile else 19,SOFT)
	center("%d×"%g.speed,a+176 if mobile else a+162,b+radius-17,panel_w-(186 if mobile else 172),27 if mobile else 24)
	hit("pause",a,b,79,2*radius)
	hit("next_speed",a+79,b,panel_w-79,2*radius)

func dock():
	var cy=B-60
	var mid=(L+R)*.5
	var step=95
	var half=4*step+87
	# Rail-mounted command rack, with a flywheel at the central build position.
	casing(mid-half,cy-51,2*half,106,28)
	for i in 8:
		var j=i if i<4 else i-4
		var a=mid+(-1 if i<4 else 1)*(82+step*(3.5-j if i<4 else .5+j))
		var id=["stock","trade","plan","book","projects","research","rail","erase"][i]
		var action="tool:rail" if id=="rail" else id
		var bright=hot==action
		if bright:cut(a-step*.5+6,cy-40,step-12,85,WHITE,12)
		var tone=INK if bright else WHITE
		glyph(id,Vector2(a,cy-13),39 if mobile else 34,tone)
		center(["仓库","订单","排产","工艺","工程","研究","铺轨","拆除"][i],a-44,cy+9,88,23 if mobile else 18,tone)
		if j!=3:line(a+step*.5,cy-29,a+step*.5,cy+34,Color("505050"))
		hit(action,a-step*.5,cy-47,step,98)
	var pos=Vector2(mid,cy-11)
	for i in 24:
		var d=Vector2.from_angle(i*TAU/24)
		draw_line(pos+d*61,pos+d*76,INK,11,true)
		draw_line(pos+d*69,pos+d*74,RIM,7,true)
	dial(pos,69,hot!="build",48)
	var tone=WHITE if hot=="build" else INK
	glyph("build",pos-Vector2(0,14),49,tone)
	center("建造",mid-45,pos.y+11,90,24,tone)
	hit("build",mid-74,pos.y-72,148,144)
	var compass=Vector2(L+74,B-74)
	dial(compass,69,false,48)
	var v=Vector2(sin(deg_to_rad(w.yaw)),-cos(deg_to_rad(w.yaw)))
	for i in 4:
		var arrow=v.rotated(i*PI*.5)
		var q=compass+arrow*46
		draw_line(q,compass+arrow*24,WHITE if i==0 else RIM,2,true)
		draw_line(q,q-arrow*9+arrow.orthogonal()*5,WHITE if i==0 else RIM,2,true)
		draw_line(q,q-arrow*9-arrow.orthogonal()*5,WHITE if i==0 else RIM,2,true)
	glyph("map",compass,37)
	hit("map",compass.x-68,compass.y-68,136,136)
	var r=42 if mobile else 34
	icon_button("home","home",Vector2(R-r,B-r),r)
	icon_button("tilt","tilt",Vector2(R-r,B-r*3-10),r)
	if not mobile:
		icon_button("help","book",Vector2(R-r*3-12,B-r),r)
		if w.hover!=w.NONE and s.in_bounds(w.hover):
			txt("%+03d   %+03d"%[w.hover.x,w.hover.y],L+159,B-42,17,INK,BOLD)

func wheel():
	var c=g.gestures.center
	var p=g.gestures.tile
	var has=s.sites.has(p)
	draw_circle(c,191,Color(0,0,0,.27),true,-1,true)
	dial(c,181,false,60)
	for i in 6:
		var id=["build","rail","copy" if has else "plan","inspect" if has or s.deposits.has(p) else "map","erase","book"][i]
		var label=["建造","铺轨","复制" if has else "排产","查看" if id=="inspect" else "地图","拆除","工艺"][i]
		var q=c+Vector2.from_angle(i*PI/3-PI*.5)*(99+16*g.gestures.pulse)
		var bright=hot=="wheel:"+id
		if bright:draw_circle(q,49,WHITE,true,-1,true)
		glyph(id,q-Vector2(0,12),39,INK if bright else WHITE)
		center(label,q.x-50,q.y+9,100,22,INK if bright else WHITE)
		hit("wheel:"+id,q.x-48,q.y-48,96,96)
	dial(c,53,true,24)
	glyph("close",c,31,INK)

func map_labels():
	if w.zoom<39:
		for p in w.ores:
			var ore=s.deposits[p]
			if w.building in ["mine","pump"] and C.RECIPES[ore][0]!=w.building:continue
			if g.tool_recipe!="" and s.is_extractor(w.building) and g.tool_recipe!=ore:continue
			var pos=w.cam.unproject_position(w.position_at(p))
			if pos.x<0 or pos.x>W or pos.y<65 or pos.y>B-130:continue
			var on=w.building in ["mine","pump"] or w.hover==p or w.selected==p
			var label=s.name_of(ore)
			var fs=22 if mobile else 16
			var width=fs*label.length()+22
			cut(pos.x-width*.5,pos.y+17,width,fs+11,INK if on else WHITE,6)
			center(label,pos.x-width*.5,pos.y+19,width,fs,WHITE if on else INK)
	for p in w.structures:
		if not s.sites.has(p):continue
		var obj=s.sites[p]
		var trouble=obj.dist<0 or obj.status in ["缺电","降载"]
		if not trouble and (not g.labels or obj.k=="rail" or w.zoom>48):continue
		var pos=w.cam.unproject_position(w.position_at(p)+Vector3.UP*(w.structures[p].get_meta("height")+.16))
		var label=obj.status if trouble else C.BUILD[obj.k][0]+"  "+obj.status
		var width=label.length()*20+20
		cut(pos.x-width*.5,pos.y-31,width,31,INK,6)
		center(label,pos.x-width*.5,pos.y-29,width,20)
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
			plate(part[1],middle.x-h*.5,middle.y-h*.5,h)


func track_preview():
	for p in g.rail_path:
		var mid=w.position_at(p)
		var pts=PackedVector2Array()
		for v in [Vector3(-1.84,0,-1.84),Vector3(-1.84,0,1.84),Vector3(1.84,0,1.84),Vector3(1.84,0,-1.84),Vector3(-1.84,0,-1.84)]:
			pts.append(w.cam.unproject_position(mid+v))
		draw_colored_polygon(pts,Color(0,0,0,.45))
		draw_polyline(pts,INK,3,true)
		if s.sites.has(p) and s.sites[p].k not in ["rail","depot"]:
			draw_line(pts[0],pts[2],WHITE,5,true)
			draw_line(pts[1],pts[3],WHITE,5,true)
		else:draw_circle(w.cam.unproject_position(mid),5,WHITE,true,-1,true)

func construction():
	var k=w.building
	var rail=k=="rail"
	var erase=k=="erase"
	var capture=k=="capture"
	var exists=C.BUILD.has(k)
	var name1=C.BUILD[k][0] if exists else ("拆除" if erase else ("框选图纸" if capture else g.plan_name))
	var issue=""
	var price=C.BUILD[k][1] if exists else (BP.price(w.preview_plan) if k=="stamp" else 0)
	var p=w.hover
	var touch=g.touch_mode
	if p!=w.NONE:
		if k=="stamp":issue=BP.issue(s,w.preview_plan,p)
		elif rail and touch:
			price=g.rail_path.filter(func(cell):return not s.sites.has(cell)).size()*C.BUILD.rail[1]
			issue=g.rail_check()
		elif exists:issue=s.allowed(k,p,g.tool_recipe)
		elif erase:
			var obj=s.sites.get(p)
			if obj:
				name1="拆除"+C.BUILD[obj.k][0]
				price=-obj.paid
			else:issue="请选择已建设施"
	var width=1150 if touch else 930
	var a=(L+R-width)*.5
	var b=B-136
	casing(a,b,width,136)
	if exists:
		cut(a+23,b+15,105,105,SOFT,19)
		plate(k,a+28,b+20,95)
	else:glyph("erase" if erase else "build",Vector2(a+73,b+66),59)
	txt(name1,a+151,b+24,29,WHITE,BOLD,254)
	if price!=0:right("%+d"%(-price),a+400,b+25,107,25,SOFT,BOLD)
	var tip="点地块预览，再确认施工" if touch else "左键放置   /   R 旋转   /   右键取消"
	if touch and p!=w.NONE:tip="定位   %d , %d     朝向   %d°"%[p.x,p.y,w.rotation_id*90]
	if erase:tip="确认后退回造价与在制原料" if touch else "点击要拆除的设施，右键退出"
	elif rail:tip=("选线路起点和终点" if g.anchor==w.NONE else "点终点，或直接铺设单格") if touch else "按住左键拖动连续铺轨"
	elif capture:tip="选择第二个对角" if g.anchor!=w.NONE else "点击一角作为图纸定位点"
	elif g.tool_recipe!="" and not issue:tip=C.RECIPES[g.tool_recipe][1]+"    ×    %d°"%(w.rotation_id*90)
	txt(issue if issue!="" else tip,a+151,b+74,23,SOFT,BOLD,429)
	var right_pos=a+width-27
	button("cancel","取消",right_pos-132,b+25,132,85)
	if capture:return
	if touch:
		button("commit","确认拆除" if erase else "确认施工",right_pos-322,b+25,178,85,true,26,p!=w.NONE and issue=="")
		if rail:
			button("bend","换向",right_pos-440,b+25,106,85)
			button("retarget","重选",right_pos-558,b+25,106,85)
		elif not erase:button("rotate","旋转  %d°"%(w.rotation_id*90),right_pos-518,b+25,184,85)
	elif not erase and not rail:button("rotate","旋转  %d°"%(w.rotation_id*90),right_pos-312,b+25,168,85)
	if mobile:
		icon_button("tilt","tilt",Vector2(R-47,B-200),43)
		icon_button("map","map",Vector2(L+46,B-200),43)

func inspector():
	var p=w.selected
	var machine=s.sites.get(p)
	var ore=s.deposits.get(p,"")
	if not machine and ore=="":return
	var kind=machine.k if machine else C.RECIPES[ore][0]
	var r=C.RECIPES.get(machine.r) if machine else null
	var a=R-460
	var height=660 if r else 337
	var b=B-height-9
	casing(a,b,460,height)
	cut(a+26,b+25,116,116,SOFT,15)
	plate(kind,a+29,b+28,110)
	txt(C.BUILD[kind][0] if machine else s.name_of(ore),a+163,b+34,28,WHITE,BOLD,193)
	txt(machine.status if machine else "资源勘探",a+164,b+78,23,SOFT,BOLD,170)
	icon_button("deselect","close",Vector2(a+394,b+67),41)
	if not machine:
		txt("持续开采     第 %02d 章开放"%(1+C.RECIPES[ore][5]),a+33,b+167,22)
		button("make:"+ore,"定位并建造"+C.BUILD[kind][0],a+26,b+226,408,80,true)
		return
	if not r:
		para(C.BUILD[kind][4],a+28,b+153,402,20,SOFT,2)
		if kind=="turbine":txt("额定供电   %d kW"%s.wind_kw(),a+28,b+197,20)
		if kind=="battery":txt("蓄电   %.1f / %.1f kWh"%[s.charge/3600,s.capacity/3600],a+28,b+197,20)
	else:
		txt(r[1],a+30,b+161,24,WHITE,BOLD,243)
		right("产出 %d 批"%machine.qty,a+270,b+163,160,20,GREY)
		progress(a+30,b+201,400,9,machine.t/s.duration(machine))
		txt("%.1f 秒 / 批    货程 %d 格    等级 %d"%[s.duration(machine),maxi(0,machine.dist),machine.lv+1],a+30,b+219,21,SOFT)
		button("detail:"+machine.r,"工艺详情",a+26,b+264,197,72)
		button("recipes:"+kind,"更换工艺",a+235,b+264,199,72,false,23,not s.is_extractor(kind))
		txt("剩余    "+(str(maxi(0,machine.limit-machine.qty)) if machine.limit else "连续"),a+29,b+368,20,SOFT,BOLD,112)
		for i in 4:
			button(["limit:-1","limit:1","limit:5","limit:0"][i],["-1","+1","+5","连续"][i],a+150+i*72,b+350,66,71,false,21)
		button("toggle","停机" if machine.on else "启动",a+26,b+434,127,72,machine.on)
		button("priority","优先" if machine.priority else "普通",a+165,b+434,128,72,machine.priority)
		var cost=s.upgrade_price(machine)
		button("enhance","提速" if cost else "满级",a+305,b+434,129,72,false,23,not cost.is_empty() and s.have(cost))
		txt("提速需要    "+s.goods_text(cost) if cost else "已完成全部改良",a+30,b+521,20,GREY,BODY,406)
	button("duplicate","复制建造",a+26,b+height-101,196,73)
	button("remove","拆除  +%d"%machine.paid,a+234,b+height-101,200,73)

## Leave the centre of the phone free for camera movement. A short reach
## from either edge covers the two primary actions plus four adjacent keys.
func thumb_dock():
	var cy=B-81
	for hand in [1,-1]:
		var left=hand==1
		var side=L if left else R
		var center_x=side+hand*85
		var keys=["stock","trade","projects","research"] if left else ["rail","erase","book","plan"]
		var labels=["仓库","订单","工程","研究"] if left else ["铺轨","拆除","工艺","排产"]
		var step=clampf((R-L-570)/8,103,126)
		var width=4*step+99
		casing(center_x-22 if left else center_x+22-width,cy-47,width,123,30)
		for i in 4:
			var pivot=center_x+hand*(79+step*(i+.5))
			var id="tool:rail" if keys[i]=="rail" else keys[i]
			var over=hot==id
			var tone=INK if over else WHITE
			if over:cut(pivot-step*.5+5,cy-38,step-10,105,WHITE,14)
			glyph(keys[i],Vector2(pivot,cy-6),44,tone)
			center(labels[i],pivot-45,cy+20,90,26,tone)
			if i!=3:line(pivot+hand*step*.5,cy-19,pivot+hand*step*.5,cy+49,RIM)
			hit(id,pivot-step*.5,cy-43,step,115)
		var action="map" if left else "build"
		var bright=(hot==action) if left else (hot!=action)
		var pos=Vector2(center_x,cy)
		if not left:
			for i in 24:
				var d=Vector2.from_angle(i*TAU/24)
				draw_line(pos+d*72,pos+d*85,BLACK,14,true)
				draw_line(pos+d*76,pos+d*83,GREY,10,true)
		dial(pos,77,bright,48)
		var tone=INK if bright else WHITE
		glyph(action,pos-Vector2(0,15),55,tone)
		center("地图" if left else "建造",pos.x-60,pos.y+13,120,27,tone)
		hit(action,pos.x-76,pos.y-76,152,152)
		icon_button("home" if left else "tilt","home" if left else "tilt",Vector2(side+hand*55,cy-143),50)
	if g.gestures.fingers.size()==1:
		var contact=g.gestures.fingers.values()[0]
		if contact.map and not contact.moved and contact.time>.12:
			draw_arc(contact.pos,60,0,TAU,64,Color(1,1,1,.8),9,true)
			draw_arc(contact.pos,60,-PI*.5,TAU*contact.time/.44-PI*.5,64,INK,6,true)
	if s.chapter==0 and s.elapsed<13 and not g.toast_timer and R-L>1550:
		var a=(L+R)*.5-162
		cut(a,cy-15,324,66,Color(0,0,0,.72),24)
		center("长按地块呼出轮盘",a,cy+1,324,25)
