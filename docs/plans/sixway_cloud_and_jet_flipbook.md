# 6-Way 구름 텍스처 + 무대 화염방사 플립북 제작 플랜

> Claude Code의 plan 모드에서 작성한 계획이다. 공개용으로 개인 PC의 경로만 자리표시로 바꿨다.

## Context

CG 무대 연출(UE 5.5.4, `<UE_PROJECT_DIR>`)에 쓸 VFX 텍스처를 실행 중인 Houdini 22.0.368(Commercial, MCP 연결됨)에서 실사 퀄리티로 만든다.

- 1단계: 공중에 뜬 옅은 덩어리 구름 1종, 6-Way 라이트맵, 1024×1024.
- 2단계: 무대 가장자리에서 수직으로 1회 분사되는 화염, 높이 2m 내외에서 소멸, 60fps 64프레임. 프레임당 256×512 (8×8 시트 = 2048×4096). 시트 합성은 사용자가 직접 한다.
- 3단계: UE 6-Way 머티리얼 (Niagara Fluids 기본 머티리얼로 충분한지 확인 후 결정).

생성형 AI는 6방향 라이팅의 픽셀 정합을 보장하지 못하므로 쓰지 않는다. `Labs Flipbook Textures` ROP는 Viewport/OpenGL 렌더뿐이라 쓰지 않고, Solaris + Karma XPU에서 6방향 라이트를 LPE 태그로 분리한다.

## 현재 상태 (이미 씬에 생성됨, `6waySmoke_v00.hip` 저장됨)

- `/obj/cloud_static`: `base_shape`(sphere) → `shape_noise` → `cloud_spheres`(cloudshapefrompolygon) → `to_fog_vdb` → `billowy` → `wispy`(amplitude 6) → `OUT_cloud`. density VDB 1개, 복셀 0.05, 약 370만 활성 복셀.
- `/stage`: `cloud_import` → `matlib`(`vol_6way` = kma_pyroshader, 불/산란 끔, 흰색) → `assign_vol` → `cam_sprite`(정사영, z=30) → `L_right/left/top/bottom/front/back`(distantlight) → `lpe_tags`(라이트 이름으로 태그) → `karma_settings`(XPU, 512², `beautyperlpe` 켬) → `render_cloud`(usdrender_rop).
- `verify_network(/stage)`: 정상, 머티리얼 바인딩 확인됨.

## 차단 요인: 렌더 라이선스

`render_cloud` 실행 시 husk가 "No licenses could be found to run this application" (exit code 3)로 실패했다. 씬 문제가 아니라 외부 렌더 프로세스(husk)가 라이선스를 못 받는 문제다. 아직 이미지는 한 장도 나오지 않았다.

해결 순서:
1. 뷰포트 Karma XPU(Houdini 세션 내부에서 동작)가 되는지 확인한다. `set_viewport_renderer("Karma XPU")` + `capture_screenshot`.
2. 뷰포트가 되면 husk 쪽 라이선스 설정 문제이므로, 사용자가 License Administrator(hkey)에서 Karma/Render 라이선스와 서버 설정을 확인한다.
3. husk를 끝내 못 쓰면, 뷰포트 Karma로 AOV를 하나씩 표시해 `render_viewport`로 저장하는 우회 방식을 시도한다. 이 방식은 아직 검증되지 않았고 EXR/HDR 출력이 안 될 수 있다.

## 1단계: 구름 6-Way

1. 512² 드래프트 렌더 → `C_right` 등 6개 AOV와 알파가 방향별로 맞게 분리됐는지 이미지로 확인.
2. 옅은 덩어리 느낌으로 조정: `cloudadjustdensityprofile`로 가장자리를 부드럽게, `vol_6way`의 `densityscale` 낮춤. 카메라 프레임(`horizontalAperture`)을 구름에 맞춤.
3. 사용자 승인 후 1024², 샘플 수 올려 최종 렌더 → `$HIP/render/cloud_6way/cloud_6way.0001.exr`.
4. Copernicus로 2장 패킹(RGB+A ×2). 채널 순서는 3단계에서 확인한 UE 머티리얼 규칙을 따른다.

## 2단계: 화염 분사

1. FPS 60, 프레임 범위 1–64로 변경 (현재 24fps / 1–240).
2. `get_workflow_guide("pyro")` 순서대로: 바닥 노즐 소스(지름 약 0.1–0.15m, 위쪽 초기 속도) → `setup_pyro_sim` 스파스 파이로. 약 20프레임 분사 후 차단, 나머지 프레임에서 불꽃이 떨어져 올라가며 소멸. 그을음은 거의 없게.
3. 드래프트: 복셀 약 0.04m로 `cook_frame_range` + 스크린샷 → 높이 2m 이내와 타이밍을 사용자에게 확인받는다.
4. 승인 후 복셀 약 0.015m로 올리고 `filecache`(`write_cache`)로 `$HIP/geo`에 저장. 소요 시간은 실행 전에 알린다.
5. 렌더 세팅: 같은 정사영 카메라 방식, 256×512, kma_pyroshader 불 켬. 출력은 발광 컬러 + 알파, 잔연용 6방향 AOV. 64프레임 EXR 시퀀스 → `$HIP/render/flame_jet/`.

## 3단계: UE 머티리얼

1. `<UE_PROJECT_DIR>\*.uproject`를 읽어 Niagara Fluids 플러그인 활성 여부 확인.
2. UE 5.5 기본 6-Way 머티리얼의 텍스처 채널 규칙을 문서로 확인하고 패킹을 맞춘다.
3. 기본 머티리얼로 충분하면 머티리얼 인스턴스 설정 방법을 안내한다. 부족하면 커스텀 머티리얼이 필요한데, UE 에디터를 직접 조작할 수는 없으므로 노드 구성 안내나 UE Python 스크립트 형태로 제공한다(스크립트 방식은 미검증).

## 검증

- 각 빌드 후 `verify_network`, 볼륨은 `get_volume_info`로 수치 확인.
- 렌더 결과는 디스크의 이미지를 직접 열어 6방향 각각의 명암 방향이 맞는지 확인.
- 시뮬레이션은 `cook_frame_range`로 프레임별 활성 복셀과 최대 높이(2m 이내) 확인.
- 드래프트 → 사용자 승인 → 최종 해상도 순서를 지킨다.
- 노드 위치는 건드리지 않는다 (자동 레이아웃 꺼짐).
