s.render.filepath=os.path.abspath('frames/')+'/';s.render.use_overwrite=False
if 'check' in sys.argv:
 s.render.resolution_percentage=55
 for n in [1,56,100,42,76]:
  s.frame_set(n);s.render.filepath='/tmp/mk%d.png'%n;b.ops.render.render(write_still=True)
else:
 b.ops.render.render(animation=True)
