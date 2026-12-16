extends "res://scripts/console.gd"
const NAMES={
	"prints":"整线图纸","build":"工业建设","stock":"中央仓库","book":"工艺手册","recipes":"更换工艺",
	"research":"技术研究","map":"地质勘探","stats":"电网监测","plan":"生产调度","projects":"城市工程",
	"trade":"城市订单","menu":"调度室","settings":"系统设置","help":"值班手册",
	"overwrite":"重建工业区","reload":"读取进度","detail":"工艺详图","ending":"白都落成","confirm":"拆除设施"
}
const SERVICES=["开采速度提高 25%","铁路货运用时减半","货品售价提高 20%","风机供电提高 50%"]
const LARGE=1280

func popup():
	var k=g.panel
	fill(0,0,W,H,Color(0,0,0,.56))
	hit("_",0,0,W,H)
	if k in ["menu","settings","reload","overwrite","ending","confirm"]:
		small_panel(k)
		return
	x=round((L+R-LARGE)*.5)
	y=round((T+B-828)*.5)
	casing(x,y,LARGE,828,32)
	hatch(x+41,y+51,5)
	spaced(NAMES[k],x+94,y+29,35,5)
	line(x+34,y+105,x+1245,y+105,RIM)
	if input_box.visible:
		input_box.position=Vector2(x+490,y+23)
		input_box.size=Vector2(610,67)
		hit("search",x+490,y+23,610,67)
	if k=="build":
		glyph("money",Vector2(x+705,y+56),37,SOFT)
		txt(s.money,x+740,y+33,29,SOFT,BOLD)
		button("prints","整线图纸",x+937,y+22,190,68)
	if k=="prints":button("capture","框选自定义图纸",x+868,y+21,258,70,true)
	if k=="detail" and g.crumb:
		button("back","←  上一步",x+910,y+22,210,68)
		icon_button("close","close",Vector2(x+1207,y+57),40)
	else:icon_button("back","close",Vector2(x+1207,y+57),40)
	match k:
		"build":build_list()
		"projects":projects()
		"help":manual()
		"plan":schedule_page()
		"prints":print_list()
		"book","recipes":recipes()
		"stock":stock()
		"trade":trade()
		"detail":detail()
		"stats":stats()
		"research":research()
		"map":map_page()
	if pages>1:
		button("page:-1","←",x+895,y+725,111,73,false,33,g.page>0)
		center("%02d  /  %02d"%[g.page+1,pages],x+1009,y+744,116,23,SOFT)
		button("page:1","→",x+1127,y+725,111,73,false,33,g.page+1<pages)

func small_panel(k):
	var large=k in ["menu","settings"]
	var a=(L+R)*.5-358
	var height=705 if large else 420
	var b=(T+B-height)*.5
	casing(a,b,716,height,36)
	dial(Vector2(a+358,b+5),59,true,40)
	glyph("stock" if g.w.title else "build",Vector2(a+358,b+5),55,INK)
	center(NAMES[k],a,b+73,716,37)
	icon_button("back","close",Vector2(a+649,b+66),40)
	for d in [-1,1]:
		line(a+358+d*135,b+102,a+358+d*254,b+102,RIM)
		cross(a+358+d*135,b+102)
	if k=="menu":
		var cmds=["save","reload","settings","help","stats","map","title","quit"]
		var labels=["保存进度","读取进度","系统设置","值班手册","电网监测","地质勘探","回到标题","退出游戏"]
		for i in cmds.size():button(cmds[i],labels[i],a+50+i%2*315,b+155+floori(i*.5)*96,299,83,false,25,i!=1 or g.can_load)
		button("back","返回工区",a+50,b+560,614,92,true,27)
	elif k=="settings":
		var prefixes=["环境音乐","机械音效","地块网格","状态标签","精细阴影","全屏显示"]
		var toggles=[g.sound.music,g.sound.enabled,w.grid,g.labels,w.fine,get_window().mode==Window.MODE_FULLSCREEN]
		var ids=["music","sound","grid","labels","detail_level","fullscreen"]
		if OS.has_feature("mobile"):
			ids.pop_back()
		for i in ids.size():
			button(ids[i],prefixes[i]+("    开" if toggles[i] else "    关"),a+50+i%2*315,b+176+floori(i*.5)*108,299,92,toggles[i])
		button("back","保存并返回",a+50,b+550,614,90)
	else:
		var desc={"reload":"读取上次保存的进度。还没有保存的改动会丢失。","overwrite":"新工区首次保存时会替换原来的存档。确定重新开始吗？","ending":"七十二座气候塔接入环城网。工业区仍在运转，支线工程与城市订单将继续开放。","confirm":"将退还设施造价和在制原料。移除货轨可能让沿途设备停产。"}
		para(desc[k],a+61,b+161,584,25)
		button("back","继续建设" if k=="ending" else "取消",a+51,b+291,294,83)
		button({"reload":"resume","overwrite":"new","ending":"towers","confirm":"scrap"}[k],{"reload":"确认读取","overwrite":"开始新工区","ending":"前往塔群","confirm":"确认拆除"}[k],a+361,b+291,302,83,true)

func build_list():
	for i in 5:
		button("family:"+str(i),FAMILIES[i],x+39+i*243,y+125,230,75,i==g.family)
	var ids=slice(C.BUILD.keys().slice(g.family*21,(g.family+1)*21),8)
	for i in ids.size():
		var k=ids[i]
		var info=C.BUILD[k]
		var a=x+39+(i%4)*304
		var b=y+221+floori(i*.25)*247
		var free=s.level()>=info[3]
		var id="tool:"+k
		var bright=hot==id
		cut(a,b+4,287,229,BLACK,18)
		cut(a,b,287,229,WHITE if bright else (SOFT if free else Color("a2a2a2")),18)
		# Enamel identification plate, technical grid and part serial.
		for tick in range(1,8):line(a+tick*36,b+9,a+tick*36,b+157,Color(0,0,0,.095))
		for tick in range(1,5):line(a+9,b+tick*33,a+278,b+tick*33,Color(0,0,0,.095))
		cut(a+3,b+3,281,223,INK,16,1)
		txt("%03d"%(g.family*21+g.page*8+i+1),a+16,b+9,17,INK,BOLD)
		plate(k,a+65,b+2,157)
		hatch(a+242,b+15,5,INK)
		poly(a,b,[4,163,283,163,283,210,267,225,20,225,4,210],BLACK if bright else SHELL)
		txt(info[0],a+18,b+177,23,WHITE,BOLD,165)
		right(str(info[1]) if free else "%02d 章"%(info[3]+1),a+190,b+178,79,22,WHITE if free else GREY,BOLD)
		hit(id,a,b,287,229)
		if bright:cut(a-3,b-3,293,235,WHITE,19,3)
	txt("每组 21 项    /    左右滑动翻页" if mobile else "选择设备开始建造    /    滚轮翻页    /    K 整线图纸",x+45,y+743,23,SOFT)

func projects():
	var index=g.project
	var order=C.PROJECTS[index]
	var num=s.projects[index]
	var complete=num>=4
	var stage=order[2][mini(3,num)]
	var item=["caster","locomotive","printer","airship"][index]
	for i in 4:
		var a=x+37
		var b=y+137+161*i
		var on=i==index or hot=="project:"+str(i)
		keycap(a,b,332,144,on,18)
		var tone=BLACK if on else WHITE
		txt("0"+str(i+1),a+20,b+26,40,tone,TYPE)
		txt(C.PROJECTS[i][0],a+103,b+24,29,tone,BOLD)
		for j in 4:
			var v=a+114+43*j
			poly(v,b+98,[-11,0,0,-11,11,0,0,11,-11,0],tone,0 if j<s.projects[i] else 2)
		hit("project:"+str(i),a,b,332,144)
	var a=x+404
	cut(a,y+134,832,245,SOFT,28)
	plate(item,a+14,y+139,233)
	txt(order[0],a+269,y+153,40,INK,BOLD)
	para(order[1],a+271,y+222,527,23,SHELL,2)
	txt(("已生效   " if complete else "竣工奖励   ")+SERVICES[index],a+270,y+313,25,INK,BOLD)
	if complete:
		center("工 程 竣 工",a,y+481,827,44)
		center("全部四批工程货物已签收，奖励已用于整个工区。",a,y+577,827,24,SOFT)
		return
	txt("%02d    %s"%[num+1,stage[0]],a,y+400,30,WHITE,BOLD)
	right("报酬    +%d"%stage[3],a+510,y+407,314,23,SOFT)
	para(stage[4],a,y+464,810,23,SOFT,2)
	for i in stage[2].size():
		var k=stage[2].keys()[i]
		var req=stage[2][k]
		var n=s.stock.get(k,0)
		button("source:"+k,s.name_of(k)+"   %d / %d"%[n,req],a+278*i,y+557,262,93,n>=req,22)
	var ok=s.level()>=stage[1]
	button("project_plan","排产",a,y+699,171,84)
	button("project_print","配套图纸",a+186,y+699,212,84,false,24,ok)
	button("handover","交付工程" if ok else "第 %02d 章开放"%(stage[1]+1),a+417,y+699,408,84,true,24,ok and s.have(stage[2]))

func recipes():
	var ids=[]
	var choose=g.panel=="recipes"
	for id in C.RECIPES:
		var r=C.RECIPES[id]
		if g.book_filter!="" and r[0]!=g.book_filter:continue
		if g.query!="" and g.query not in " ".join([id,r[1],C.BUILD[r[0]][0],s.goods_text(r[3]),s.goods_text(r[2])]):continue
		ids.append(id)
	var rows=slice(ids,8)
	for i in rows.size():
		var id=rows[i]
		var r=C.RECIPES[id]
		var a=x+38+610*(i%2)
		var b=y+127+147*floori(i*.5)
		var ok=r[5]<=s.level()
		cut(a,b,589,133,STEEL if hot=="detail:"+id else SHELL)
		cut(a+10,b+12,108,108,SOFT)
		plate(r[0],a+13,b+15,102)
		txt(r[1],a+136,b+10,25,WHITE,BOLD,282)
		txt("%s   /   %d 秒"%[C.BUILD[r[0]][0],r[4]],a+136,b+55,20,GREY,BODY,291)
		txt(s.goods_text(r[3]),a+136,b+88,21,SOFT,BODY,292)
		hit("detail:"+id,a,b,437,133)
		button(("assign:" if choose else "make:")+id,("采用" if choose else "建造") if ok else "%02d 章"%(r[5]+1),a+442,b+24,130,85,false,23,ok)
	txt("共 %d 道工艺    /    点击机型可追溯原料"%ids.size(),x+41,y+743,22,GREY)

func detail():
	var r=C.RECIPES[g.recipe]
	var info=C.BUILD[r[0]]
	var ok=r[5]<=s.level()
	var a=x+40
	cut(a,y+137,401,391,SOFT,30)
	plate(r[0],a+15,y+145,370)
	txt(r[1],a,y+550,33,WHITE,BOLD,404)
	txt("%s    %d 秒    %d kW"%[info[0],r[4],info[2]],a,y+610,22,SOFT,BODY,405)
	para(info[4],a,y+669,395,22,GREY,3)
	for side in 2:
		var left=x+482+side*397
		var items=r[2+side]
		txt("进料   /   追溯" if not side else "产出   /   排产",left,y+140,26,WHITE,BOLD)
		line(left,y+196,left+348,y+196,RIM)
		if not items:txt("直接采集自然资源",left,y+237,22,SOFT)
		var step=minf(100,445.0/maxi(1,items.size()))
		for i in items.size():
			var k=items.keys()[i]
			var row=y+220+i*step
			button(("source:" if not side else "custom_plan:")+k,s.name_of(k)+"  ×"+str(items[k]),left,row,240,step-14,false,23)
			right("存 "+str(s.stock.get(k,0)),left+239,row+(step-14)*.5-16,110,20,SOFT)
	var current=s.sites.get(w.selected)
	if current and current.k==r[0] and not s.is_extractor(r[0]):
		button("assign:"+g.recipe,"切换选中设备",x+476,y+696,350,88,false,23,ok)
	button("make:"+g.recipe,"按此工艺建造" if ok else "第 %02d 章开放"%(r[5]+1),x+879,y+696,351,88,true,25,ok)

func trade():
	txt("第 %02d 章    %s"%[s.level()+1,s.goal()[0]],x+44,y+130,33,WHITE,BOLD)
	para(s.goal()[1],x+45,y+197,780,23,SOFT,2)
	txt(s.goods_text(s.goal()[2]),x+45,y+291,24,WHITE,BOLD,754)
	button("plan","查看排产",x+870,y+135,363,82)
	if s.chapter<12:button("deliver","交付    +%d"%s.goal()[3],x+870,y+237,363,82,true,25,s.have(s.goal()[2]))
	else:button("towers","前往气候塔",x+870,y+237,363,82)
	line(x+43,y+362,x+1235,y+362,RIM)
	txt("临时委托",x+42,y+388,28,WHITE,BOLD)
	right("已履约 %d 单    /    完成一单后刷新全部委托"%s.deliveries,x+403,y+393,827,22,GREY)
	for i in s.contracts.size():
		var c=s.contracts[i]
		var b=y+461+112*i
		var count=s.stock.get(c[0],0)
		button("source:"+c[0],s.name_of(c[0])+"   ↗",x+41,b,316,85)
		txt("在库    %d / %d"%[count,c[1]],x+411,b+26,23,SOFT)
		txt("+%d"%c[2],x+782,b+26,25,WHITE,BOLD)
		button("contract:"+str(i),"立即交付",x+972,b,257,85,true,24,count>=c[1])

func stock():
	var ids=[]
	for k in C.GOODS:
		if g.query!="" and g.query not in k+" "+s.name_of(k):continue
		if s.stock.has(k) or s.made.has(k) or g.query!="" or k in s.goal()[2]:ids.append(k)
	var rows=slice(ids,5)
	for i in rows.size():
		var k=rows[i]
		var b=y+133+114*i
		var n=s.stock.get(k,0)
		cut(x+34,b,1208,102,SHELL)
		button("source:"+k,s.name_of(k)+"   ↗",x+47,b+11,246,77)
		txt("库存  %d"%n,x+327,b+12,24,WHITE,BOLD,207)
		txt("累计  %d"%s.made.get(k,0),x+327,b+55,20,GREY,BODY,207)
		txt("单价  %d"%s.unit_price(k),x+544,b+33,22,SOFT,BODY,142)
		button("sell:"+k,"售 10",x+708,b+11,126,77,false,22,n>0)
		button("sell_all:"+k,"全售",x+846,b+11,126,77,false,22,n>0)
		button("reserve:"+k,("保留 %d"%s.reserves[k]) if k in s.reserves else "自动出售  关",x+984,b+11,238,77,k in s.reserves,22)
	para("点击右侧设置保留量。多出的库存每秒自动出售，可能影响排产。",x+45,y+733,808,22,GREY,2)

func research():
	txt("研究点     %d"%s.stock.get("science",0),x+43,y+129,28,WHITE,BOLD)
	button("source:science","研究点来源   ↗",x+924,y+121,309,76)
	for i in F.UPGRADES.size():
		var tech=F.UPGRADES[i]
		var a=x+37+612*(i%2)
		var b=y+213+145*floori(i*.5)
		var own=i in s.upgrades
		cut(a,b,593,132,SHELL)
		txt(tech[0],a+19,b+9,25,WHITE,BOLD)
		txt(tech[1],a+19,b+52,21,SOFT)
		txt(s.goods_text(tech[2]),a+19,b+87,20,GREY,BODY,390)
		button("buy:"+str(i),"已应用" if own else "研究",a+422,b+24,152,82,true,22,not own and s.have(tech[2]))

func stats():
	for i in 4:
		var a=x+49+i*300
		txt(["供电 / 负载   kW","电力满足率","储能   kWh","总生产批次"][i],a,y+127,21,GREY)
		txt(["%d / %d"%[s.supply,s.demand],"%d %%"%roundi(s.factor*100),"%.1f / %.1f"%[s.charge/3600.0,s.capacity/3600.0],str(s.finished)][i],a,y+160,34,WHITE,BOLD,273)
	fill(x+42,y+235,1190,144,BLACK)
	var peak=1.0
	for row in s.history:peak=maxf(peak,maxf(row[3],row[4]))
	for i in 5:line(x+42,y+235+i*36,x+1232,y+235+i*36,STEEL)
	for j in [4,3]:
		for i in range(1,s.history.size()):
			var u=s.history[i-1]
			var v=s.history[i]
			var end=x+1232-(s.history.size()-1-i)*13.1
			line(end-13.1,y+375-136*u[j]/peak,end,y+375-136*v[j]/peak,RIM if j==4 else WHITE,3.4)
	if s.history.size()<2:center("正在采样",x,y+288,LARGE,24,SOFT)
	var blocked=[]
	for d in s.sites.values():
		if d.dist<0 or d.status.begins_with("缺") or d.status=="降载":blocked.append(d)
	txt("异常设施    %d"%blocked.size(),x+43,y+404,24,WHITE,BOLD)
	right("白线为负载，灰线为供电    /    每 10 秒采样",x+521,y+406,712,21,GREY)
	var rows=slice(blocked,3)
	if not rows:txt("全部设备已联网，未检测到缺料或缺电。",x+44,y+519,23,SOFT)
	for i in rows.size():
		var obj=rows[i]
		var b=y+465+86*i
		txt(C.BUILD[obj.k][0],x+46,b+17,24)
		txt(str(obj.p),x+365,b+17,23,GREY)
		txt(obj.status,x+685,b+17,23)
		button("focus:%d,%d"%[obj.p.x,obj.p.y],"定位",x+1004,b,228,70)

func pin_at(p):
	var tile=Vector2i((p-Vector2(x+40,y+137))/8.0)-Vector2i(40,40)
	return "pin:%d,%d"%[tile.x,tile.y]

func map_page():
	var origin=Vector2(x+40,y+137)
	var a=origin.x
	var b=origin.y
	fill(a,b,640,640,SOFT)
	for i in range(0,81,8):
		line(a+i*8,b,a+i*8,b+640,GREY)
		line(a,b+i*8,a+640,b+i*8,GREY)
	for p in s.deposits:draw_circle(origin+Vector2(p+Vector2i(40,40))*8+Vector2.ONE*4,2.5,RIM)
	for p in s.sites:
		var c=origin+Vector2(p+Vector2i(40,40))*8
		fill(c.x,c.y,8,8,STEEL if s.sites[p].k=="rail" else BLACK)
		if s.sites[p].dist<0:cross(c.x+4,c.y+4,3,WHITE)
	var mid=Vector2(w.focus.x,w.focus.z)*.25+Vector2(40.5,40.5)
	frame(a+mid.x*8-23,b+mid.y*8-17,46,34,INK,3)
	hit("map_point",a,b,640,640)
	txt("资源定位",x+719,b,30,WHITE,BOLD)
	para("点地图移动镜头。圆点为资源，黑块为设施。选择下方矿层可查看最近的空闲地点。",x+720,b+62,494,23,SOFT,4)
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
		if pick!=w.NONE:button("focus:%d,%d"%[pick.x,pick.y],"%s   %d, %d"%[s.name_of(ore),pick.x,pick.y],x+719+i%2*264,b+220+104*floori(i*.5),247,89)

func schedule_page():
	var targets=s.goal()[2] if g.goal_override.is_empty() else g.goal_override
	var active=not s.order.is_empty()
	var plan=P.plan(targets,s.stock if g.stocked else {},false) if not active else {}
	var batches=s.order if active else plan.batches
	var rows=slice(batches.keys(),5)
	txt("待派工单   %d"%s.order.size() if active else "目标     "+s.goods_text(targets),x+40,y+120,24,WHITE,BOLD,884)
	if not active:button("stocked","抵扣现有库存" if g.stocked else "从零估算",x+983,y+120,250,71,g.stocked,22)
	var caption="工单派完后，最后一批仍需加工。请保证原料和电力供应。" if active else "%d 道工艺     %.0f 机器秒     %.1f kWh     未计物流和改良"%[batches.size(),plan.seconds,plan.power/3600.]
	txt(caption,x+40,y+171,21,GREY)
	if not rows:center("目标货物已备齐",x,y+423,LARGE,37)
	for i in rows.size():
		var id=rows[i]
		var r=C.RECIPES[id]
		var n=0
		for site in s.sites.values():
			if site.dist>=0 and site.k==r[0] and (not s.is_extractor(site.k) or id==site.r):n+=1
		var b=y+222+i*95
		cut(x+36,b,1198,86,SHELL)
		txt(r[1],x+59,b+24,24,WHITE,BOLD,243)
		txt(C.BUILD[r[0]][0],x+320,b+24,22,SOFT,BODY,218)
		txt("%d 批"%batches[id],x+569,b+24,22)
		txt("%d 台"%n if n>0 else "需增建",x+754,b+24,22)
		button("detail:"+id,"详情",x+909,b+6,135,71,false,22)
		button("make:"+id,"增建",x+1061,b+6,155,71,false,22,s.level()>=r[5])
	button("stop_order" if active else "schedule","取消并恢复连续生产" if active else "执行计划",x+39,y+722,286,74,true,23,active or not rows.is_empty())
	if not active:
		button("stop_order","恢复连续生产",x+344,y+722,231,74)
		if not g.goal_override and s.chapter<12:button("deliver","交付主线",x+598,y+722,210,74,false,23,s.have(s.goal()[2]))

func manual():
	var notes=[
		["调度镜头","单指拖动平移，双指捏合缩放、扭转视角。右下角切换俯视或回到中心。长按地块打开快捷轮盘。" if mobile else "WASD 平移，滚轮缩放，Q / E 旋转，方向键调俯角。右键返回，H 隐藏界面，F5 保存。"],
		["从一炉生铁开始","起步工厂自动炼铁。备齐 12 件生铁，点击左上角交付。第二章点击原煤建矿，在货轨一侧建第二炉炼钢。"],
		["铺轨与建设","先点地块看预览，旋转后确认施工。铺轨时点起点、终点，换向绕开设备。长按车间可复制。" if mobile else "B 建造，R 旋转，Shift 连建。选货轨后按住左键拖动铺设。货轨要连通货运站并经过车间侧面。"],
		["按需排产","点工艺追溯进料。排产会接管加工车间，完成配额自动停机。矿井、泵站和电站由你保持供应。缺料时检查自动出售。"],
		["四项城市工程","从第二章起逐步开放支线。每项分四期，最终奖励对整个工区生效。工程与主线共用同一仓库。"],
		["电网与交易","点击顶部电力表排查停产。缺电时加建风机，缺资金可以出售库存或交付订单。每分钟自动保存。"]]
	for i in notes.size():
		var a=x+46+i%2*606
		var b=y+147+214*floori(i*.5)
		txt("0"+str(i+1),a,b,33,GREY,TYPE)
		txt(notes[i][0],a+67,b,28,WHITE,BOLD)
		para(notes[i][1],a,b+60,539,23,SOFT,4)

func print_list():
	var seq=slice(range(BP.PRESETS.size()+s.prints.size()),6)
	for j in seq.size():
		var i=seq[j]
		var a=x+36+611*(j%2)
		var b=y+131+195*floori(j/2.)
		var index=i-BP.PRESETS.size()
		var info=BP.PRESETS[i] if index<0 else ["自定义 %02d"%(index+1),0,"复制已建设备与工艺，不含等级、进度或库存。",s.prints[index]]
		var plan=info[3]
		var ok=info[1]<=s.level()
		cut(a,b,590,177,SHELL)
		txt(info[0],a+145,b+13,25,WHITE,BOLD)
		para(info[2],a+145,b+59,273,20,SOFT,3)
		txt("%d 资金"%BP.price(plan),a+20,b+131,19,GREY)
		button("stamp:"+str(i),"选用" if ok else "第 %02d 章"%[info[1]+1],a+428,b+43,144,86,false,22,ok)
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
			fill(q.x-v,q.y-v,v*2,v*2,RIM if e[1]=="rail" else WHITE)
			if e[1]=="depot":cross(q.x,q.y,v*.65,BLACK)
	txt("图纸内含货站。请先建好原料基地。",x+40,y+742,22,GREY)
