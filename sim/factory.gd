extends RefCounted
## Fixed time-step factory. Each facility has a reserved batch or an idle feed.
## The rail graph is only rebuilt after construction, never once per frame.
const C = preload("res://sim/catalog.gd")
const D = [Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT, Vector2i.UP]
const MINERALS = ["iron","coal","limestone","water","copper","oil","quartz","bauxite"]
const R = 40
const STEP = 0.25
const UPGRADES = [
	["调车时刻表","缩短铁路往返时间 45%",{"science":6,"rail_stock":6}],
	["感应变频","生产设备用电降低 20%",{"science":12,"coil":5}],
	["多轴联动","全部加工设备提速 25%",{"science":24,"motor":3}],
	["深井钻探","矿井与泵站提速 50%",{"science":30,"cable":8}],
	["数字交易所","所有货品售价上浮 25%",{"science":40,"board":3}],
	["风场整流","风力机供电增加 60 kW",{"science":60,"cell":5}],
	["同步控制","生产设备再次提速 25%",{"science":100,"controller":4}],
	["恒温炉衬","全部加工设备用电再降 20%",{"science":120,"cooler":3}]
]
var sites := {}
var deposits := {}
var stock := {}
var made := {}
var sold := {}
var reserves := {}
var upgrades := []
var contracts := []
var order := {}
var prints := []
var history := []
var projects := [0,0,0,0]
var income := 0
var chapter := 0
var money := 1000
var elapsed := 0.0
var seed_id := 1
var supply := 0.0
var demand := 0.0
var charge := 0.0
var capacity := 0.0
var factor := 1.0
var finished := 0
var deliveries := 0
var revision := 0
var running := 0
var offline := 0
var paths := {}
var _line := []
var _cursor := 0
var _time_left := 0.0
var _autos := []
var _jobs := {}
var _dispatch_needed := true

func _init(world_seed:int=1):
	seed_id=world_seed
	var rng=RandomNumberGenerator.new()
	rng.seed=world_seed
	for z in range(-R,R,8):
		for x in range(-R,R,8):
			for ore in MINERALS:
				var p=Vector2i(x+rng.randi_range(0,7),z+rng.randi_range(0,7))
				if p.length()>5.7 and not deposits.has(p):
					deposits[p]=ore
					if rng.randf()<0.32 and in_bounds(p+Vector2i.RIGHT):
						deposits[p+Vector2i.RIGHT]=ore
	deposits.merge({Vector2i(-2,-1):"iron",Vector2i(2,-1):"coal",Vector2i(-3,1):"limestone",
		Vector2i(0,3):"water",Vector2i(3,1):"copper",Vector2i(-2,-3):"oil",
		Vector2i(3,-3):"quartz",Vector2i(4,3):"bauxite",Vector2i(2,3):"iron",
		Vector2i(-5,0):"coal",Vector2i(-4,-2):"iron",Vector2i(-3,4):"copper"},true)
	_add("depot",Vector2i(0,1))
	for x in range(-2,3): _add("rail",Vector2i(x,0))
	_add("turbine",Vector2i(-1,-1))
	_add("mine",Vector2i(-2,-1),"iron")
	_add("smelter",Vector2i(0,-1),"pig")
	stock={"iron":4}
	network()
	new_contracts()

func in_bounds(p:Vector2i)->bool:
	return p.x>=-R and p.y>=-R and p.x<R and p.y<R

func level()->int:
	return mini(chapter,C.CHAPTERS.size()-1)

func goal()->Array:
	return C.CHAPTERS[level()]

func name_of(k:String)->String:
	return C.GOODS[k][0]

func goods_text(d:Dictionary)->String:
	var values=PackedStringArray()
	for k in d: values.append("%s ×%d"%[name_of(k),d[k]])
	return "  ".join(values)

func have(items:Dictionary)->bool:
	for k in items:
		if stock.get(k,0)<items[k]:return false
	return true

func transfer(items:Dictionary,signum:int):
	if signum>0:_dispatch_needed=true
	for k in items: stock[k]=stock.get(k,0)+items[k]*signum

func recipes(kind:String,available:=true)->Array:
	var out=[]
	for id in C.RECIPES:
		var r=C.RECIPES[id]
		if r[0]==kind and (not available or r[5]<=level()):out.append(id)
	return out

func is_extractor(k:String)->bool:
	return k=="mine" or k=="pump"

func allowed(k:String,p:Vector2i,rid:String="")->String:
	if not in_bounds(p):return "已到特许区边界"
	if sites.has(p):return "地块已占用"
	if not C.BUILD.has(k) or C.BUILD[k][3]>level():return "设施尚未解锁"
	if is_extractor(k):
		var ore=deposits.get(p,"")
		if ore=="" or C.RECIPES[ore][0]!=k:return "请建在"+("矿层上" if k=="mine" else "水源或油层上")
		if rid!="" and rid!=ore:return "需要"+name_of(rid)+"矿层"
		rid=ore
	if rid!="":
		if not C.RECIPES.has(rid) or C.RECIPES[rid][0]!=k:return "工艺不匹配"
		if C.RECIPES[rid][5]>level():return "第 %02d 章开放"%[1+C.RECIPES[rid][5]]
	if money<C.BUILD[k][1]:return "资金不足，可在仓库出售库存"
	return ""

func _add(k:String,p:Vector2i,rid:="",rot:=0):
	sites[p]={"p":p,"k":k,"r":rid,"rot":rot,"t":0.0,"age":0.0,"busy":false,"on":true,
		"status":"待机","rate":0.0,"qty":0,"limit":0,"priority":false,"lv":0,"dist":-1,"paid":C.BUILD[k][1]}

func build(k:String,p:Vector2i,rid:="",rot:=0)->String:
	var issue=allowed(k,p,rid)
	if issue!="":return issue
	if is_extractor(k):rid=deposits[p]
	elif rid=="":
		var opts=recipes(k)
		if not opts.is_empty():rid=opts.front()
	money-=C.BUILD[k][1]
	_add(k,p,rid,rot)
	network()
	return ""

func refund_batch(b:Dictionary):
	if b.busy:transfer(C.RECIPES[b.r][2],1)
	b.busy=false
	b.t=0.0
	b.rate=0.0

func remove(p:Vector2i)->String:
	if not sites.has(p):return "这里没有设备"
	var b=sites[p]
	if b.k=="depot" and count_kind("depot")<=1:return "需要保留一座货运站"
	refund_batch(b)
	money+=b.paid
	sites.erase(p)
	network()
	return ""

func retool(p:Vector2i,rid:String)->bool:
	var b=sites.get(p)
	if not b or is_extractor(b.k) or rid not in recipes(b.k):return false
	if b.r==rid:return true
	refund_batch(b)
	b.r=rid
	b.qty=0
	b.limit=0
	b.on=true
	return true

func enhance(b:Dictionary)->bool:
	var price=upgrade_price(b)
	if price.is_empty() or not have(price):return false
	transfer(price,-1)
	b.lv+=1
	return true

func upgrade_price(b:Dictionary)->Dictionary:
	if b.r=="" or b.k=="generator":return {}
	match b.lv:
		0:return {"plate":4,"gear":3}
		1:return {"motor":2,"bearing":4}
		2:return {"controller":2,"alloy":6}
	return {}

func research(i:int)->bool:
	if i in upgrades or not have(UPGRADES[i][2]):return false
	upgrades.append(i)
	transfer(UPGRADES[i][2],-1)
	return true

func count_kind(kind:String)->int:
	var n=0
	for b in sites.values():
		if b.k==kind:n+=1
	return n

func network():
	_index_jobs()
	revision+=1
	paths.clear()
	_line.clear()
	_autos.clear()
	var q=[]
	for p in sites:
		var b=sites[p]
		b.dist=-1
		b.rate=0.0
		if b.k=="depot":
			q.append(p)
			b.dist=0
			paths[p]=p
		elif b.k!="rail":_line.append(b)
	var j=0
	while j<q.size():
		var p=q[j]
		j+=1
		for d in D:
			var v=p+d
			if not sites.has(v) or paths.has(v):continue
			paths[v]=p
			var b=sites[v]
			b.dist=sites[p].dist+1
			if b.k=="rail":q.append(v)
	offline=0
	for b in sites.values():
		if b.dist<0:
			b.status="未接货站"
			offline+=1
		elif b.k=="rail" or b.k=="depot":b.status="已联网"
		else:b.status="就绪"
		if b.dist>=0 and b.r!="" and b.k!="generator":_autos.append(b)

func duration(b:Dictionary)->float:
	var d=float(C.RECIPES[b.r][4])
	if b.k=="generator":return d
	var mult=(1.0+0.5*b.lv)*(1.0+(0.25 if 2 in upgrades else 0.0)+(0.25 if 6 in upgrades else 0.0))
	if 3 in upgrades and is_extractor(b.k):mult*=1.5
	if projects[0]==4 and is_extractor(b.k):mult*=1.25
	var transit=maxi(0,b.dist-1)*(0.11 if 0 in upgrades else 0.2)
	return d/mult+transit*(.5 if projects[1]==4 else 1.0)

func speed_of(b:Dictionary)->float:
	if b.k=="turbine":return 1.0
	if b.r=="":return 0.0
	return float(C.RECIPES[b.r][4])/duration(b)

func advance(seconds:float):
	_time_left+=seconds
	while _time_left>=STEP:
		_time_left-=STEP
		tick()

func tick():
	var old_sec=int(elapsed)
	elapsed+=STEP
	demand=0.0
	supply=0.0
	capacity=0.0
	running=0
	if _dispatch_needed and not order.is_empty():_dispatch()
	# Rotating first claim prevents one workshop from monopolising a scarce stock.
	_cursor=(_cursor+1)%maxi(1,_line.size())
	for pass_id in [true,false]:
		for j in range(_line.size()):
			var b=_line[(_cursor+j)%_line.size()]
			if b.priority!=pass_id:continue
			b.rate=0.0
			if b.dist<0:continue
			if not b.on:
				b.status="停机"
				continue
			if b.k=="turbine":
				supply+=wind_kw()
				b.status="供电"
				b.rate=1.0
				b.age+=STEP
				continue
			if b.k=="battery":
				capacity+=18000
				b.status="并网"
				continue
			if b.r=="":continue
			var r=C.RECIPES[b.r]
			if not b.busy:
				if b.limit>0 and b.qty>=b.limit:
					b.status="定额完成"
					continue
				if not have(r[2]):
					for k in r[2]:
						if stock.get(k,0)<r[2][k]:
							b.status="缺"+name_of(k)
							break
					continue
				transfer(r[2],-1)
				b.busy=true
			if b.k=="generator":supply+=-C.BUILD[b.k][2]
			else:demand+=C.BUILD[b.k][2]*(1.0+0.28*b.lv)*(0.8 if 1 in upgrades else 1.0)*(0.8 if 7 in upgrades else 1.0)
	charge=minf(charge,capacity)
	var diff=(supply-demand)*STEP
	var discharge=minf(charge,maxf(0.0,-diff))
	charge=clampf(charge+diff,0.0,capacity)
	factor=minf(1.0,(supply+discharge/STEP)/demand) if demand>0 else 1.0
	for b in _line:
		if b.dist<0 or not b.on or not b.busy:continue
		b.rate=1.0 if b.k=="generator" else factor
		b.status="运行" if b.rate>=0.999 else ("降载" if b.rate>0 else "缺电")
		if b.rate>0:running+=1
		b.age+=STEP*b.rate
		b.t+=STEP*b.rate
		var d=duration(b)
		if b.t+0.00001>=d:
			var out=C.RECIPES[b.r][3]
			transfer(out,1)
			for k in out:made[k]=made.get(k,0)+out[k]
			b.qty+=1
			b.busy=false
			b.t=0.0
			finished+=1
	if int(elapsed)!=old_sec:
		for k in reserves:
			if stock.get(k,0)>reserves[k]:sell(k,stock[k]-reserves[k])
		if int(elapsed)%10==0:
			history.append([int(elapsed),finished,income,demand,supply,money])
			if history.size()>90:history.pop_front()

func wind_kw()->int:
	return (180 if 5 in upgrades else 120)*(1.5 if projects[3]==4 else 1.0)

func milestone(idx:int)->Array:
	var stages=C.PROJECTS[idx][2]
	return stages[projects[idx]] if projects[idx]<stages.size() else []

func handover(idx:int)->bool:
	if idx<0 or idx>=projects.size():return false
	var stage=milestone(idx)
	if not stage or stage[1]>level() or not have(stage[2]):return false
	transfer(stage[2],-1)
	money+=stage[3]
	projects[idx]+=1
	return true

func unit_price(k:String)->int:
	return ceili(C.GOODS[k][1]*(1.25 if 4 in upgrades else 1.0)*(1.2 if projects[2]==4 else 1.0))

func sell(k:String,n:int)->int:
	n=mini(stock.get(k,0),n)
	if n<=0 or unit_price(k)==0:return 0
	stock[k]-=n
	sold[k]=sold.get(k,0)+n
	var price=n*unit_price(k)
	money+=price
	income+=price
	return price

func deliver()->bool:
	if chapter>=C.CHAPTERS.size() or not have(goal()[2]):return false
	transfer(goal()[2],-1)
	money+=goal()[3]
	chapter+=1
	new_contracts()
	order.clear()
	return true

func new_contracts():
	contracts.clear()
	var rng=RandomNumberGenerator.new()
	rng.seed=seed_id+chapter*1101+deliveries*701
	var choices=[]
	for id in C.RECIPES:
		var r=C.RECIPES[id]
		if r[5]<=level() and r[5]>=level()-2 and not r[2].is_empty():
			for k in r[3]:
				if C.GOODS[k][1]>0 and k not in choices:choices.append(k)
	for i in range(mini(choices.size(),3)):
		var k=choices.pop_at(rng.randi_range(0,choices.size()-1))
		var count=clampi(int((120+level()*70)/maxi(1,C.GOODS[k][1])),1,40)
		contracts.append([k,count,ceili(count*C.GOODS[k][1]*2.5)+100])

func trade(i:int)->bool:
	var c=contracts[i]
	if stock.get(c[0],0)<c[1]:return false
	stock[c[0]]-=c[1]
	money+=c[2]
	income+=c[2]
	deliveries+=1
	new_contracts()
	return true

# A submitted plan queues batches by recipe. Connected idle machines of the
# required type take one batch at a time. A plan never creates ingredients.
func _index_jobs():
	_jobs.clear()
	for id in order:
		var k=C.RECIPES[id][0]
		if not _jobs.has(k):_jobs[k]=[]
		_jobs[k].append(id)
	_dispatch_needed=true

func schedule(batches:Dictionary):
	order.clear()
	for b in _autos:
		if b.on and not is_extractor(b.k):
			b.limit=b.qty+int(b.busy)
			if not b.busy and b.qty==0:b.on=false
	for id in batches:
		var r=C.RECIPES[id]
		if r[5]<=level() and not is_extractor(r[0]) and r[0]!="generator":order[id]=batches[id]
	_index_jobs()
	_dispatch()

func _dispatch():
	_dispatch_needed=false
	for b in _autos:
		if b.busy or not _jobs.has(b.k):continue
		for id in _jobs[b.k]:
			var r=C.RECIPES[id]
			if not order.has(id) or not have(r[2]):continue
			if b.r!=id:retool(b.p,id)
			b.on=true
			b.limit=b.qty+1
			b.busy=true
			transfer(r[2],-1)
			order[id]-=1
			if order[id]==0:order.erase(id)
			break

func export_data()->Dictionary:
	var out={"version":1}
	for key in ["seed_id","projects","sites","stock","made","sold","reserves","upgrades","contracts","order","prints","history","income","chapter","money","elapsed","charge","finished","deliveries","_cursor","_time_left"]:
		out[key]=get(key)
	return out

func save_to(path:String)->bool:
	var f=FileAccess.open(path+".tmp",FileAccess.WRITE)
	if not f:return false
	var payload=var_to_bytes(export_data())
	f.store_buffer(payload)
	f.close()
	if FileAccess.get_file_as_bytes(path+".tmp")!=payload:return false
	var abs_path=ProjectSettings.globalize_path(path)
	if FileAccess.file_exists(path):
		if DirAccess.rename_absolute(abs_path,abs_path+".bak")!=OK:return false
	return DirAccess.rename_absolute(abs_path+".tmp",abs_path)==OK

static func read_from(path:String):
	for file in [path,path+".bak"]:
		if not FileAccess.file_exists(file):continue
		var data=bytes_to_var(FileAccess.get_file_as_bytes(file))
		if typeof(data)!=TYPE_DICTIONARY or data.get("version")!=1:continue
		if not data.get("sites",{}).size() or not data.has("seed_id"):continue
		var sim=load("res://sim/factory.gd").new(data.seed_id)
		for key in sim.export_data():
			if key!="version" and data.has(key):sim.set(key,data[key])
		sim.network()
		return sim
	return null
