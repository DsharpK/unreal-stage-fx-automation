import unreal, traceback
LOG = r"<WORK_DIR>\mrq_render.log"
try:
    sub = unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
    src = unreal.load_asset('/Game/00_doc/MRQ_Pipeline_custom01')
    g = unreal.load_asset('/Game/_backup_1128/CustomRenderGraph_test')
    queue = sub.get_queue()
    queue.copy_from(src)
    lines = []
    for j in queue.get_jobs():
        j.set_graph_preset(g)
        lines.append("job=%s graph=%s" % (j.job_name, j.get_graph_preset().get_path_name()))
    if sub.is_rendering():
        lines.append("ALREADY RENDERING")
    else:
        sub.render_queue_with_executor(unreal.MoviePipelinePIEExecutor)
        lines.append("STARTED")
    open(LOG, "w").write("\n".join(lines))
except Exception:
    open(LOG, "w").write(traceback.format_exc())
