# 무대 가장자리 불(StageFlame) 자동화 작업 플랜

작성: 2026-11-27. 이 문서 하나만 읽고 작업을 이어받을 수 있게 정리했다.
사용자는 자는 동안 자동으로 돌아가길 원한다. 질문으로 멈추지 말고, 막히면 그 단계를 건너뛰어 다음으로 가고 마지막 보고에 적는다.

## 0. 절대 규칙

- 응답은 한국어. 능력 과장 금지, 확인하지 않은 것은 확인했다고 쓰지 않는다.
- `LS_stage`(메인 시퀀스), 사용자가 직접 잡은 키·배치·머티리얼 기본값은 건드리지 않는다. 이 문서에 "바꾼다"고 적힌 것만 바꾼다.
- `M_StageFlameVolRamp`의 파라미터 기본값은 사용자가 조정했다. 값을 덮어쓰지 않는다.
- 배치가 규칙과 달라 보여도 규칙을 추측해 일반화하지 말 것(이미 한 번 틀렸다). 이 문서의 규칙만 따른다.
- 후디니 기존 노드 위치를 옮기지 말 것(자동 레이아웃 금지). 내가 만든 노드는 이름이 `SF_`로 시작한다.
- 언리얼이 플레이/시뮬레이트 중이면 에디터 도구가 실패한다. 작업 전 `IsPIERunning` 확인. 켜져 있으면 `StopPIE` 후 진행.
- 마우스 조작이 끝날 때마다 반드시 `focus_console.ps1`을 실행해 터미널 창을 다시 띄운다(사용자가 진행 여부를 이 창으로 본다).
- 타입 하나가 끝날 때마다 에셋·레벨·시퀀스를 저장한다.

## 1. 현재 상태 (2026-11-27 기준)

### 후디니
- 파일: `<HOUDINI_SOURCE_DIR>\hip\StageFlameSpread_v05.hip` (60fps)
- 컨테이너: `/obj/Pyro_Smokeless_Flame`
- 타입 전환: `CTRL_variants`의 `variant`(1~12). 시드 파라미터 `burn_offsetN`, `temp_offsetN`, `turb_seedN`이 12까지 있다.
- 내보내기 가지(전부 내가 만든 노드):
  `Target_pyrobakevolume` → `SF_keep_flame`(flame, temperature만) → `SF_only_flame` / `SF_only_Ce`(지금은 temperature) → `SF_Ce_mask`(flame 영역으로 자름) → `SF_flame_Ce`(merge) → `SF_sim_on`(filecache, bgeo) → `SF_fix_origin`(전 프레임 그리드 원점 통일) → `SF_all_blend`/`SF_all_sw`(루프 끝 30프레임 블렌딩) → `SF_ue_cm_all`(×100, cm) → `SF_vdb_all`(filecache, .vdb)
- 출력: `<HOUDINI_SOURCE_DIR>\hip\vdb\StageFlame15\SF_all\v<N>\SF_all_v<N>.####.vdb` (270프레임: 1~90 발화, 91~270 루프)
- 타입 1~4는 내보내기 완료. 복셀 0.75cm, 타입당 약 215MB.
- `SF_pyrosolver_off` 등 "소강용 사본" 가지는 폐기됨. 건드릴 필요 없다.

### 언리얼 (`<UE_PROJECT_DIR>`, 레벨 `/Game/01_LEVEL/LV_workSpace_v00`)
- 볼륨 텍스처: `/Game/04_FX/vdb/SF_all_v1`~`v4` (PF_G16R16F, 270프레임, R=flame, G=temperature)
- 머티리얼: `/Game/04_FX/vdb/M_StageFlameVolRamp` (마스터), 인스턴스 `MI_SF_all_v1`~`v4`
- BP: `/Game/04_FX/BP_StageFlame` — 변수 `FlameTime`, `Extinguish`(둘 다 시네마틱 노출), `Delay`, `HazeStrength`, `FlameMaterial`(타입 선택)
- 테스트 시퀀스: `/Game/02_Seq/SQ_test_StageFlame` (30fps, 범위 0~390)
- 레벨 아웃라이너 폴더 `_TEST_StageFlame`에 액터 24개. 높이 z=50.
  - 0°/10°/20°/30°에 `SF15_00_t1`~`SF15_03_t4` (시퀀스에 연결됨, 사용자가 키를 잡음)
  - 나머지 20개는 60°~345°에 15° 간격, 타입 1~3, 시퀀스 미연결
- VDB 소스 복사 위치: `<UE_PROJECT_DIR>\Asset\vdb\StageFlame15\SF_all\v<N>\`

## 2. 확정된 규칙

- 구역 36개, 10° 간격. id n(1~36)의 yaw = 10 × (n − 1). 위치 (0,0,50), 스케일 1.
- 타입 12종을 세 번 반복: type = ((id − 1) mod 12) + 1.
- 액터 라벨: `StageFlame_typeNN_idNN` (예: `StageFlame_type05_id17`).
- `FlameMaterial` = `/Game/04_FX/vdb/MI_SF_all_v<type>.MI_SF_all_v<type>`
- 시퀀스 키 (B안, 구역당 2프레임 시차):
  - `FlameTime`: 프레임 2×(id−1)에 값 0, 프레임 2×(id−1)+360에 값 10, 선형
  - `Extinguish`: 프레임 329에 0, 프레임 350에 1, 선형 (전 구역 공통)
  - id01~04의 기존 `FlameTime` 키도 이 규칙(0, 2, 4, 6 시작)으로 다시 넣는다(사용자 승인).
  - 트랙마다 섹션은 반드시 하나. 빈 섹션이 겹치면 값이 반반 섞인다.
- 시퀀스 재생 범위(0~390)는 바꾸지 않는다.

## 3. 작업 순서

### 단계 A — 36구역 배치와 타입 1~4 구역 (약 10분)
1. `IsPIERunning` 확인.
2. `_TEST_StageFlame`의 액터 24개를 읽는다. 0°/10°/20°/30°의 네 액터는 라벨만 `StageFlame_type01_id01`~`type04_id04`로 바꾼다.
3. 나머지 20개를 id05~id24 자리로 옮기고(yaw, 라벨), 12개를 새로 놓아 id25~36을 만든다(`add_to_scene_from_asset`, `/Game/04_FX/BP_StageFlame`, 폴더 지정).
4. 타입이 아직 없는 구역(type05~12)은 임시로 `MI_SF_all_v1`~`v4` 중 하나를 넣고, 라벨에는 최종 타입 번호를 쓴다. 해당 타입이 만들어지면 `FlameMaterial`만 바꾼다.
5. 36개 전부를 `SQ_test_StageFlame`에 연결하고 2절 규칙대로 키를 넣는다. id01~04는 기존 트랙의 키를 지우고 다시 넣는다.
6. 프레임 0, 40, 200, 340에서 id01, id18, id36의 `FlameTime`과 `HV_Loop`의 `bVisible`, `frame`을 읽어 규칙대로 평가되는지 확인.
7. 레벨·시퀀스 저장.

### 단계 B — 타입 5~12 만들기 (타입당 약 13분, 합계 약 1시간 45분)
타입 N마다 4절의 절차를 그대로 수행한다. 한 타입이 끝나면 해당 세 구역(id N, N+12, N+24)의 `FlameMaterial`을 `MI_SF_all_vN`으로 바꾸고 저장한다.

### 단계 C — 퀄리티 시험 (B가 끝난 뒤, 약 1시간~1시간 반)
결과를 덮어쓰지 않고 비교 자료만 만든다. 5절 참조.

### 마지막
- `bThrottleCPUWhenNotForeground`를 true로 복구, 터미널 창 띄우기, 결과 보고 작성(된 것 / 안 된 것 / 확인 못 한 것을 구분).
- 메모리 파일 `<CLAUDE_PROJECT_DIR>\memory\project_luminess_stage_fx.md`에 결과 한 단락 추가.

## 4. 타입 하나를 만드는 절차 (검증됨: 타입 4)

### 4-1. 후디니 굽기
1. `mcp__fxhoudini__execute_python`으로 (justification 인자 필수):
   ```python
   import hou
   n=hou.node('/obj/Pyro_Smokeless_Flame')
   n.parm('CTRL_variants/variant').set(N)
   n.node('SF_sim_on').parm('loadfromdisk').set(0)
   hou.setFrame(1)
   ```
2. `mcp__fxhoudini__reset_simulation` node_path=`/obj/Pyro_Smokeless_Flame/pyrosolver1`
3. `mcp__fxhoudini__write_cache` node_path=`/obj/Pyro_Smokeless_Flame/SF_sim_on`, frame_range=[1,270]
   - 8~9분 걸린다. 120초 뒤 백그라운드로 넘어가고 완료 알림이 온다. 알림을 기다린다. 그동안 후디니에 다른 호출을 보내지 않는다(대기열에 걸림).
4. `mcp__fxhoudini__write_cache` node_path=`/obj/Pyro_Smokeless_Flame/SF_vdb_all`, frame_range=[1,270] (1분 이내)
5. 확인: `v<N>` 폴더에 .vdb 270개, 그리드 이름이 (flame, temperature).

주의: 후디니 안에서 12타입을 한 번에 도는 파이썬 루프는 도구가 실패로 끊긴 적이 있다. 반드시 타입 하나씩 한다.

### 4-2. 복사 (Bash)
```bash
SRC="<HOUDINI_SOURCE_DIR>/hip/vdb/StageFlame15/SF_all"; DST="<UE_PROJECT_DIR>/Asset/vdb/StageFlame15/SF_all"
mkdir -p "$DST/vN" && cp -f "$SRC/vN/"*.vdb "$DST/vN/" && diff -rq "$SRC/vN" "$DST/vN" | wc -l   # 0이어야 함
```

### 4-3. 언리얼 에셋 만들기·임포트 (화면 조작 포함)
MCP에는 VDB 임포트 도구가 없다. 아래 방법이 검증됐다.

1. `AssetTools.duplicate` path=`/Game/04_FX/vdb/SF_all_v1`, new_path=`/Game/04_FX/vdb/SF_all_vN`
2. 터미널 최소화(PowerShell로 WindowsTerminal 창에 `ShowWindow(h, 6)`). 터미널이 언리얼 창을 가리면 클릭이 터미널에 떨어진다.
3. `EditorAppToolset.OpenEditorForAsset` assetPath=`/Game/04_FX/vdb/SF_all_vN`
4. `SlateInspectorToolset.Observe` ref="" maxDepth=80 후 `Snapshot`. 스냅샷은 매우 크므로 `ProgrammaticToolset.execute_tool_script` 안에서 호출해 필요한 줄만 걸러 받는다.
   - 창 제목이 `SF_all_vN`인 window 블록 안에서 `button "..."`(소스 파일 선택)과 `button "에셋"`의 `pos=x,y size=w,h`를 찾는다.
   - **스냅샷의 pos는 물리 픽셀, size는 슬레이트 단위(×1.5가 물리 픽셀)**. 클릭 좌표 = (x + w×0.75, y + h×0.75).
   - 에셋 편집기 창 위치는 매번 달라진다. 좌표를 재사용하지 말고 매번 읽는다.
5. `...` 버튼을 OS 클릭: `<WORK_DIR>\click.ps1 -x X -y Y -wait 4`
   - 이 버튼과 리임포트 메뉴를 MCP `Click`으로 누르면 모달 창 때문에 호출이 멈춘다. 반드시 OS 클릭.
6. 윈도우 파일 창이 뜬다. 화면을 캡처해 확인(`scr.ps1`). 경로는 타이핑하지 말고 클립보드로 붙여 넣는다(한글 입력기 문제 회피):
   ```powershell
   Add-Type -AssemblyName System.Windows.Forms
   [System.Windows.Forms.Clipboard]::SetText("<UE_PROJECT_DIR>\Asset\vdb\StageFlame15\SF_all\vN\SF_all_vN.0001.vdb")
   # 파일 이름 입력칸 클릭(캡처에서 위치 확인) 후
   [System.Windows.Forms.SendKeys]::SendWait("^a"); [System.Windows.Forms.SendKeys]::SendWait("^v"); [System.Windows.Forms.SendKeys]::SendWait("{ENTER}")
   ```
   이 단계는 소스 경로만 바꾼다. 데이터는 아직 예전 것이다.
7. MCP `Click`으로 `에셋` 메뉴 버튼을 누르고(이건 멈추지 않는다) 다시 스냅샷에서 `SF_all_vN 리임포트...` 항목의 pos를 읽어 OS 클릭.
8. 화면 캡처로 'OpenVDB 임포트 옵션' 창 확인: 어트리뷰트 A가 16bit float, R = `0. flame`, G = `1. temperature`, "Found 270 File(s)". 맞으면 파란 `임포트` 버튼을 OS 클릭(지금까지 물리 좌표 약 (1922,1320)이었으나 캡처로 확인할 것). `-wait 20`.
9. `AssetTools.get_asset_tags`로 확인: `NumFrames` 270, `FormatA` PF_G16R16F, `AssetImportData`에 `v<N>` 경로와 새 타임스탬프. (임포트가 끝날 때까지 이 호출이 기다린다.)
10. `ObjectTools.set_properties`로 `streamingPoolSizeFactor` 64 (임포트·리임포트 때마다 3으로 초기화된다. 3이면 불이 뭉개진다).
11. `MaterialInstanceTools.create` (folder `/Game/04_FX/vdb`, name `MI_SF_all_vN`, parent `M_StageFlameVolRamp`) 후 `set_properties`:
    `{"sparseVolumeTextureParameterValues":[{"parameterInfo":{"name":"SVT","association":"GlobalParameter","index":-1},"parameterValue":{"refPath":"/Game/04_FX/vdb/SF_all_vN.SF_all_vN"}}]}`
12. 에셋 편집기 창 닫기(`Windows` action=close), 에셋 저장.
13. 세 구역 액터의 `FlameMaterial`을 새 MI로 설정(액터에 `set_properties`). 컴포넌트의 `overrideMaterials`를 직접 바꾸는 것은 먹지 않는다.
14. 풀 값을 바꾼 직후에는 불이 타일로 깨져 보일 수 있다. 시퀀스 playhead를 한 번 옮기면 돌아온다.
15. 레벨 저장, `focus_console.ps1` 실행.

### 화면 조작 도우미 (이미 있음)
- `<WORK_DIR>\scr.ps1 [-x -y -w -h] [-scale 0.5]` → `scr.png` 저장 (Read 도구로 본다)
- `<WORK_DIR>\click.ps1 -x X -y Y [-button right] [-wait 초]`
- `<WORK_DIR>\focus_console.ps1` → 터미널 복원 + 제목줄 클릭
- 화면은 3840×2160, 모니터 1대. 세 스크립트 모두 `SetProcessDPIAware`를 쓰므로 좌표는 물리 픽셀.

## 5. 단계 C — 퀄리티 시험

### C-1. 렌더 설정 비교 (에셋 변경 없음)
- 같은 카메라, 같은 시퀀스 프레임(예: 200)에서 설정을 하나씩 바꿔 캡처한다. 캡처는 `<DOCS_DIR>\stageflame_quality\`에 설정 이름으로 저장.
- 바꿔 볼 값(읽었을 때의 현재값):
  - `r.HeterogeneousVolumes.DownsampleFactor` 2 → 1
  - `r.HeterogeneousVolumes.Filter` 2 → 0
  - `r.SparseVolumeTexture.Streaming.RequestMipBias` 1 → 0
  - 볼륨 컴포넌트 `stepFactor` 1 → 0.5
- 콘솔 변수를 설정하는 MCP 도구는 없다. 에디터 하단 Cmd 입력칸에 OS 클릭 후 클립보드 붙여넣기 + Enter로 넣는다. `EditorAppToolset.SearchCVars`로 값이 바뀌었는지 확인한다(결과가 크니 스크립트 안에서 걸러 읽을 것).
- 끝나면 원래 값으로 되돌린다.
- 화면 캡처를 볼 때는 `ConfigSettingsToolset.SetSectionProperties`(container `Editor`, category `General`, section `EditorPerformanceSettings`)로 `bThrottleCPUWhenNotForeground`를 false로, 끝나면 true로.

### C-2. 고해상도 시험 굽기 (타입 1만, 복셀 0.4cm)
- 먼저 hip을 `StageFlameSpread_v06_cleanupTest.hip`으로 다른 이름 저장한다. v05는 건드리지 않는다.
- `volumerasterizeattributes1`의 `voxelsize`: 지금 0.03(스케일 0.25 적용 후 0.75cm). 0.4cm를 만들려면 0.016으로.
- 캐시·출력 이름을 분리한다: `SF_sim_on`의 basename을 `SF_sim_on_hi`, `SF_vdb_all`의 basename을 `SF_all_hi`로(기존 캐시를 덮어쓰지 않게).
- variant 1로 굽고, `Asset\vdb\StageFlame15\SF_all_hi\v1\`로 복사, `SF_all_hi_v1` 에셋으로 임포트(4-3 절차, 복제 원본은 `SF_all_v1`), `MI_SF_all_hi_v1` 생성.
- 시뮬이 30분~1시간 걸릴 수 있다. 2시간이 넘어가면 중단하고 보고에 적는다.

### C-3. 비교와 부하 확인
- id01 구역만 임시로 `MI_SF_all_hi_v1`로 바꿔 기존 타입 1과 같은 카메라로 캡처. 끝나면 원래대로.
- 가능하면 36구역 전부를 임시로 hi로 바꾼 상태에서 `stat unit` 표시를 캡처(콘솔 입력 방식은 C-1과 같음. 이전에 Slate `Type`으로 넣었을 때는 표시가 안 떴다). 끝나면 원래대로.
- `<DOCS_DIR>\stageflame_quality\README.md`에 캡처별 설정과 눈에 띈 차이를 적는다. 판단은 사용자가 한다. 12타입 고해상도 재굽기는 하지 않는다.

## 6. 언리얼 MCP 사용 요령

- 호출 형식: `mcp__unreal-mcp__call_tool`(toolset_name, tool_name, arguments). 여러 호출은 `editor_toolset.toolsets.programmatic.ProgrammaticToolset` / `execute_tool_script`에 `def run(): ... return {...}` 스크립트로 묶는다. 스크립트 안에서는 `execute_tool("<toolset>.<tool>", json.dumps(args))`.
  - 반환 dict의 키는 문자열이어야 한다. `.get(key, default)`는 쓸 수 없다(직접 인덱싱).
  - 도구 에러는 try로 잡아도 최종 결과가 에러로 표시될 수 있다. 다시 돌리기 전에 이미 만들어진 것이 있는지 확인.
- `list_toolsets`와 전체 `describe_toolset`은 출력이 매우 크다. 호출하지 말 것. 도구 스키마가 필요하면 빈 인자로 호출해 에러 메시지에서 읽는다.
- 자주 쓰는 도구:
  - `EditorToolset.EditorAppToolset`: `IsPIERunning`, `StopPIE`, `OpenEditorForAsset`, `SetCameraTransform`, `SearchCVars`
  - `editor_toolset.toolsets.asset.AssetTools`: `duplicate`, `exists`, `get_asset_tags`, `save_assets`
  - `editor_toolset.toolsets.object.ObjectTools`: `get_properties`, `set_properties`(values는 JSON 문자열)
  - `editor_toolset.toolsets.scene.SceneTools`: `get_actors_in_folder`(folder_path), `add_to_scene_from_asset`(asset_path, name, xform), `set_actor_folder`(actor, folder_path), `remove_from_scene`(actor)
  - `editor_toolset.toolsets.actor.ActorTools`: `get_actor_transform`, `set_actor_transform`(actor, xform, worldspace), `get_label`, `set_label`
  - `animation_toolset.toolsets.sequencer.SequencerTools`: `open_sequence`, `get_bindings`, `add_actors`(actors) → 바인딩 목록, `get_tracks_on_binding`, `remove_track`(binding, track), `add_track_to_binding`(binding, track_type), `set_property_name_and_path`(track, display_name, property_path), `get_sections`, `add_section`, `remove_section`, `set_section_range`, `set_playhead_frame`
  - `animation_toolset.toolsets.keyframing.SequencerKeyframingTools`: `get_channel_names`(section), `get_keys`(section, channel_name; 문자열로 올 수 있으니 json.loads), `add_key_float`(section, channel_name, frame, value, interpolation="linear"), `remove_key_at_frame`
  - `SlateInspectorToolset.SlateInspectorToolset`: `Windows`(action list/select/close, index), `Observe`, `Unobserve`, `Snapshot`, `Click`, `Type`
- 시퀀스에 액터 넣기(검증된 순서): `add_actors` → 자동으로 붙은 트랙을 `remove_track`으로 전부 제거 → 변수마다 `add_track_to_binding`(track_type `/Script/MovieSceneTracks.MovieSceneDoubleTrack`) → `set_property_name_and_path` → `get_sections`가 비면 `add_section` → `set_section_range`(0, 420) → 채널 이름(`get_channel_names`의 첫 항목, "None"으로 나옴)으로 `add_key_float`.
- BP 인스턴스의 컴포넌트 속성을 직접 바꾸는 것은 잘 먹지 않는다. 액터 변수(`FlameMaterial`, `FlameTime` 등)를 쓴다.

## 7. 알려진 함정

- 스트리밍 풀: `streamingPoolSizeFactor`가 3이면 여러 구역이 같은 에셋을 쓸 때 뭉개진다. 항상 64.
- 그리드 원점: 솔버가 원점을 16복셀씩 옮기는 프레임이 있어 `SF_fix_origin`으로 통일한다. 이 노드를 우회하지 말 것.
- 후디니 VDB는 언리얼에서 단위·축이 변환되지 않는다. 그래서 내보낼 때 ×100(cm)을 하고, BP 컴포넌트에 roll −90이 들어 있다.
- 머티리얼의 높이 기준: 볼륨 머티리얼에서 액터 위치 노드는 0을 준다. BP가 `BaseZ`(액터 z)를 머티리얼에 넘긴다. 액터 z를 바꾸면 자동으로 따라간다.
- 에디터를 재시작하면 "이전에 열려 있던 에셋 편집기를 다시 열까요?" 알림이 오른쪽 아래에 뜬다. 무시해도 된다.
- 임포트 옵션 창이 떠 있는 동안에는 모든 언리얼 MCP 호출이 멈춘다. 호출이 타임아웃되면 화면을 캡처해 모달 창이 있는지부터 본다.
- 절전·화면 잠금에 들어가면 캡처와 클릭이 실패한다. 캡처가 검은 화면이면 중단하고 보고에 적는다.

## 8. 보고 형식

마지막에 한국어로 짧게:
- 완료된 타입과 구역, 실패한 단계와 이유
- 확인한 방법(수치로 읽은 것 / 화면으로 본 것)과 확인하지 못한 것
- 퀄리티 시험 자료의 위치
- 되돌려 놓은 설정과 그대로 둔 변경
