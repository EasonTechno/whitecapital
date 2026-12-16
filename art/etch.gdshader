shader_type spatial;
render_mode unshaded, fog_disabled, depth_draw_never, depth_test_disabled, cull_disabled;
uniform sampler2D scene:hint_screen_texture,filter_nearest,repeat_disable;
uniform sampler2D depth:hint_depth_texture,filter_nearest,repeat_disable;
uniform float strength = 0.57;
uniform float threshold = 0.00062;
void vertex() {
	POSITION=vec4(VERTEX.xy,1.,1.);
}
void fragment(){
	vec2 pixel=1./VIEWPORT_SIZE;
	vec2 uv=SCREEN_UV;
	float center=texture(depth,uv).r;
	float ink=0.;
	float ao=0.;
	for(int i=0;i<8;i++) {
		float a=float(i)*.78539816;
		vec2 dv=vec2(cos(a),sin(a))*pixel;
		float de=texture(depth,uv+dv).r-center;
		ink+=smoothstep(threshold*.43,threshold*1.35,de);
		float far_d=texture(depth,uv+dv*4.2).r-center;
		ao+=smoothstep(threshold*.85,threshold*3.6,far_d)*(1.-smoothstep(.005,.034,far_d));
	}
	vec3 c=texture(scene,uv).rgb;
	c*=1.-strength*clamp(.30*ink+ao*.058,0.,1.);
	ALBEDO=c;
}
