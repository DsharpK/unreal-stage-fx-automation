import unreal
names = ['r.CullInstances', 'r.InstanceCulling.OcclusionCull', 'r.InstanceCulling.FrustumCull', 'r.GPUScene.InstanceCulling', 'r.InstanceCulling.AllowInstanceOrderPreservation',
         'fx.Niagara.MeshRenderer.GPUScene', 'fx.Niagara.GPUScene', 'fx.NiagaraGpuComputeDebug', 'Niagara.GPUCulling', 'Niagara.GPUSorting.CPUToGPUThreshold', 'Niagara.GPUCulling.CPUToGPUThreshold',
         'fx.Niagara.Renderer.Mesh.GPUScene', 'fx.Niagara.MeshRenderer.UseGPUScene', 'r.Niagara.MeshRenderer.GPUScene', 'fx.Niagara.GpuEmitterCheckFloat16Support', 'fx.Niagara.AllowCullProxies',
         'fx.NiagaraAllowGPUParticles', 'fx.Niagara.WarnBoundsWarning', 'fx.Niagara.ForceLastTickGroup', 'fx.Niagara.Emitter.ComputePSOPrecacheMode', 'fx.Niagara.GpuCulling', 'r.AllowOcclusionQueries',
         'r.HZBOcclusion', 'r.InstanceCulling.OcclusionQueries', 'r.Nanite', 'fx.Niagara.MeshRenderer.MotionVector', 'fx.Niagara.CullInstances', 'r.SceneCulling', 'r.SceneCulling.Precomputed',
         'r.Visibility.FrustumCull.Enabled', 'r.Visibility.FrustumCull.UseSphereTestFirst', 'r.Visibility.OcclusionCull']
out = []
for n in names:
    try: out.append("%s = %r" % (n, unreal.SystemLibrary.get_console_variable_string_value(n)))
    except Exception as ex: out.append("%s ERR" % n)
open(r"<WORK_DIR>\cv.log", "w").write("\n".join(out))
