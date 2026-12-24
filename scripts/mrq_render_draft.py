import unreal, traceback
LOG = r"<WORK_DIR>\mrq_render.log"
SEQ = '/Game/02_Seq/LEDdraft/LS_stage_LEDdraft_v04.LS_stage_LEDdraft_v04'
try:
    sub = unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
    src = unreal.load_asset('/Game/00_doc/MRQ_Pipeline_custom01')
    queue = sub.get_queue()
    queue.copy_from(src)
    lines = []
    for j in queue.get_jobs():
        j.sequence = unreal.SoftObjectPath(SEQ)
        j.job_name = 'LS_stage_LEDdraft_v04'
        lines.append("job=%s seq=%s map=%s graph=%s" % (
            j.job_name, str(j.sequence), str(j.map),
            j.get_graph_preset().get_path_name() if j.get_graph_preset() else None))
    if sub.is_rendering():
        lines.append("ALREADY RENDERING")
    else:
        sub.render_queue_with_executor(unreal.MoviePipelinePIEExecutor)
        lines.append("STARTED")
    open(LOG, "w").write("\n".join(lines))
except Exception:
    open(LOG, "w").write(traceback.format_exc())
