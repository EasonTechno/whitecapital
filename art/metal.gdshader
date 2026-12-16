shader_type spatial;
render_mode ambient_light_disabled, specular_disabled;
void fragment() {
	ALBEDO=COLOR.rgb;
	ROUGHNESS=0.84;
}
void light(){
	float angle=dot(NORMAL,LIGHT);
	float side=clamp(angle*0.58+0.56,0.,1.);
	float lambert=0.47+0.57*side*ATTENUATION;
	float gleam=0.13*pow(max(0.,dot(normalize(VIEW+LIGHT),NORMAL)),22.)*ATTENUATION;
	DIFFUSE_LIGHT += vec3(lambert + gleam);
}
