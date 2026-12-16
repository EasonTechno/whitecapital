shader_type spatial;
render_mode ambient_light_disabled,specular_disabled;
uniform bool exhibit=false;
uniform bool grid=true;
uniform float width=160.;
varying vec2 coord;
void vertex(){
	coord=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;
}
float random(vec2 p) {
	vec3 u=fract(p.xyx*vec3(.1031,.1030,.0973));
	u+=dot(u,u.yzx+33.33);
	return fract((u.x+u.y)*u.z);
}
float noise(vec2 p){
	vec2 i=floor(p),f=fract(p);
	f=f*f*(3.-2.*f);
	return mix(mix(random(i),random(i+vec2(1.,0.)),f.x),mix(random(i+vec2(0.,1.)),random(i+1.),f.x),f.y);
}
void fragment() {
	vec2 p=coord;
	float g=random(floor(FRAGCOORD.xy));
	float v=0.955+(g-0.5)*0.018;
	if (!exhibit) {
		vec2 q=abs(fract(p*.25)*4.-2.);
		float d=min(q.x,q.y);
		float px=max(fwidth(p.x),.008);
		float edge=1.-smoothstep(0.0,px*1.15,d);
		float plus=(1.-smoothstep(0.0,px*1.6,d))*(1.-smoothstep(.13,.17,max(q.x,q.y)));
		float a=noise(p*.059)+.45*noise(p*.137)+.15*noise(p*.32);
		float h=abs(fract(a*10.)-.5);
		float contour=(1.-smoothstep(0.,max(.025,fwidth(a)*14.),h))*.076;
		float area=step(max(abs(p.x+2.),abs(p.y+2.)),width);
		v=(.903-.016*random(floor((p+2.)*.25))+.057*a-contour+(g-.5)*.032);
		if(grid){v-=edge*.147+plus*.265;}
		v=mix(.48+.1*step(.5,fract((p.x-p.y)*.5)),v,area);
	}
	ALBEDO=vec3(v);
}
void light(){
	DIFFUSE_LIGHT+=vec3(.72+.28*ATTENUATION);
}
