# StageFlame 퀄리티 시험 (2026-11-27, 단계 C)

모든 캡처: 에디터 뷰포트(같은 카메라, 시퀀스 프레임 200, 36구역 전부 켜짐). 판단은 사용자가 한다.
시험이 끝난 뒤 모든 값을 원래대로 되돌렸다(아래 "복구" 참조).

## C-1. 렌더 설정 비교 (에셋 변경 없음)

| 파일 | 바꾼 값 (원래 → 시험) |
|---|---|
| `00_baseline_f200.png` | 기준 |
| `05_baseline_repeat_f200.png` | 기준 재촬영 (노이즈 바닥 측정용) |
| `01_Downsample1_f200.png` | `r.HeterogeneousVolumes.DownsampleFactor` 2 → 1 |
| `02_Filter0_f200.png` | `r.HeterogeneousVolumes.Filter` 2 → 0 |
| `03_MipBias0_f200.png` | `r.SparseVolumeTexture.Streaming.RequestMipBias` 1 → 0 |
| `04_StepFactor0.5_f200.png` | 36개 액터 `HV_Loop.stepFactor` 1 → 0.5 |
| `compare_crops_f200.png` | 위 5장의 같은 구역 크롭 비교 |

- 기준 대비 평균 픽셀 차이(채널당, 0~255): Downsample1 1.16 / Filter0 0.91 / MipBias0 1.28 / StepFactor0.5 1.26.
- 같은 설정으로 다시 찍은 기준 사진끼리의 차이가 1.28이다. 즉 위 차이는 모두 **촬영마다 생기는 노이즈 수준**이고, 이 시점·이 시야에서는 수치로 구분되지 않았다.
- 크롭 이미지를 눈으로 봤을 때도 뚜렷한 차이는 못 찾았다. 차이가 있다면 더 가까운 카메라나 렌더 결과(무비 렌더 큐)에서 확인해야 할 것이다(확인하지 않음).
- CVar 값은 `SearchCVars`로 변경 직후와 복구 후 모두 읽어서 확인했다.

## C-2/C-3. 고해상도(복셀 0.4cm) 타입 1

- 후디니: `StageFlameSpread_v06_cleanupTest.hip`(v05는 그대로), `voxelsize` 0.016, 캐시/출력 이름 `SF_sim_on_hi`, `SF_all_hi`.
- 결과: `...\vdb\StageFlame15\SF_all_hi\v1\` (270프레임, 약 834MB. 기존 표준은 타입당 약 210MB).
- 언리얼: `/Game/04_FX/vdb/SF_all_hi_v1`(그리드 193×336×330, 기존 타입 1은 약 109×189×177), `MI_SF_all_hi_v1`. 스트리밍 풀 64.
- `06_id01_hi_f200.png` / `compare_id01_hi_vs_base_f200.png`: id01만 hi로 바꾼 캡처. 눈에 띄는 차이는 크지 않았다(선택 외곽선이 달라 완전한 1:1 비교는 아님).
- 36구역 전부 hi, `stat unit`(RenderRes 74.4%, 1484×731, 뷰포트 상태):

| | Frame | GPU | Game | VRAM(사용/예산) | 파일 |
|---|---|---|---|---|---|
| 표준(타입 1~12) | 34.38ms | 33.16ms | 13.46ms | 9.00 / 8.65GB | `08_all36_std_statunit_f200.png` |
| 36구역 전부 hi | 37.35ms | 36.12ms | 12.45ms | 9.00 / 8.71GB | `07b_all36_hi_statunit_f200.png` |

- 해석: hi로 바꿔도 GPU가 약 +3ms 늘었을 뿐이다. 다만 **표준 에셋만으로도 이미 "Video memory has been exhausted (약 300MB over budget)" 경고가 떠 있다**(VRAM 9.00GB / 예산 8.65GB). hi 때문에 생긴 문제가 아니다. 뷰포트 한 프레임 수치이므로 재생 중이나 최종 렌더에서는 다를 수 있다.
- 12타입 고해상도 재굽기는 하지 않았다.

## 복구
- CVar 3개 원래 값, `stepFactor` 1.0(36개), 36구역 `FlameMaterial`(타입별 `MI_SF_all_vN`) 모두 되돌림. `bThrottleCPUWhenNotForeground` true. `stat unit` 끔.
- 그대로 둔 것: `SF_all_hi_v1`, `MI_SF_all_hi_v1` 에셋과 hi VDB 파일(삭제하지 않음).
