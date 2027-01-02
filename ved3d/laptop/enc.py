import bpy,sys,os,glob
src,pre,out=sys.argv[sys.argv.index("--")+1:]; S=bpy.context.scene; r=S.render
fs=sorted(os.path.basename(x) for x in glob.glob(os.path.join(src,pre+"_???.jpg")))
se=S.sequence_editor_create(); q=se.strips if hasattr(se,"strips") else se.sequences
s=q.new_image("a",os.path.join(src,fs[0]),1,1)
for x in fs[1:]: s.elements.append(x)
s.frame_final_duration=len(fs); S.frame_start,S.frame_end=1,len(fs); r.fps=30; r.resolution_x,r.resolution_y=1080,1920; r.resolution_percentage=100; S.view_settings.view_transform="Standard"
r.image_settings.media_type="VIDEO"; r.image_settings.file_format="FFMPEG"; f=r.ffmpeg; f.format="MPEG4"; f.codec="H264"; f.constant_rate_factor="PERC_LOSSLESS"; f.ffmpeg_preset="GOOD"; f.gopsize=10; r.use_file_extension=False; r.filepath=out; bpy.ops.render.render(animation=True)
