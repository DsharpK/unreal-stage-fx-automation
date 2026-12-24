# Houdini 22 ↔ Claude Code MCP 연결 계획

> Claude Code의 plan 모드에서 작성한 계획이다. 공개용으로 개인 PC의 경로만 자리표시로 바꿨다.

## Context

사용자는 현재 **Houdini 22.0.368 FX**(PID 18508)를 실행 중이며, Claude Code와 병행 작업을 위해 MCP 연결이 필요하다. 현재 이 PC에는 Houdini용 MCP 서버가 전혀 등록되어 있지 않다(`claude mcp list` → 없음).

목표는 Claude Code에서 Houdini 씬을 직접 조회·편집하는 것이다: 노드 생성/연결, 파라미터 설정, 지오메트리 통계 확인, USD/LOP, 렌더, 필요 시 Python 실행.

사용자 결정:
- **fxhoudinimcp 2.31.0** 사용 (2026-11-20 릴리스, MIT, Houdini 20.5–22.0 테스트 완료)
- **사용자 전역(user scope)** 등록
- `execute_python` / `execute_hscript` **허용** (deny 규칙 없음)

## 검증된 환경 사실

| 항목 | 값 |
|---|---|
| Houdini | 22.0.368 FX, `C:\Program Files\Side Effects Software\Houdini 22.0.368` |
| Houdini 내장 Python | **3.13** (`hython3.13.exe`) — 플러그인은 이 환경에서 실행 |
| 외부 Python | 3.12.10 `<PYTHON_EXE>`, pip 25.0.1 |
| Houdini prefs | `<HOUDINI_PREFS_DIR>` (OneDrive 리디렉션 **없음**) |
| packages 디렉터리 | `...\Documents\houdini22.0\packages` 존재, **비어 있음** |
| 포트 8100–8115 | **전부 비어 있음** |
| 현재 셸 권한 | **비관리자** → `C:\Program Files\...\sidefx_packages` 쓰기 불가 가능성 |
| 기존 MCP | 없음 |

Python 3.13은 PyPI 분류상 fxhoudinimcp 지원 목록에 없으므로, **외부 MCP 프로세스는 반드시 Python 3.12로 실행**한다. Houdini 측 플러그인은 `houdini/python3.13libs` 디렉터리를 실제로 포함하고 있어 Houdini 22(Python 3.13) 로딩이 지원됨을 소스 구조로 확인했다.

## 아키텍처

```
Claude Code ──stdio──> python3.12 -m fxhoudinimcp ──HTTP 127.0.0.1:8100──> Houdini 플러그인
                                                                          (hwebserver)
                                                                                │
                                                                    hdefereval → 메인 스레드
                                                                          hou.* 실행
```

- 패키지 파일이 Houdini 시작 시 플러그인 경로를 주입한다.
- 플러그인은 UI 준비 완료 시 자동 시작(`uiready.py`), Houdini 메뉴에 **MCP** 메뉴 추가.
- 모든 `hou` 호출은 메인 스레드로 위임되므로 씬 편집이 안전하다. 대신 호출당 ~50 ms, 노드 10개 개별 생성 ~800 ms → **배치 도구(`build_network`) 사용**이 중요.

## 구현 단계

### 0. Pre-flight
1. 실행 중인 Houdini가 1개인지 확인(`Get-Process houdini*`). 2개 이상이면 포트 스캔이 엉뚱한 세션에 붙을 수 있음.
2. **사용자에게 현재 씬 저장 여부 확인** — 패키지 파일은 Houdini 시작 시에만 로드되므로 재시작이 필수다.
3. `python --version` = 3.12.10, `fxhoudinimcp` 미설치 확인.

### 1. 패키지 설치 (Python 3.12)
```powershell
$py = "<PYTHON_EXE>"
& $py -m pip install fxhoudinimcp==2.31.0
& $py -c "import importlib.metadata as m; print(m.version('fxhoudinimcp'))"
```
예상: `2.31.0`

### 2. Houdini 패키지 파일 생성
먼저 dry-run으로 기록 대상 경로를 확인한다.
```powershell
& $py -m fxhoudinimcp install --dry-run
& $py -m fxhoudinimcp install
```
- `install`은 발견한 모든 packages 디렉터리에 JSON을 쓰고, 감지된 MCP 클라이언트를 등록한다.
- **비관리자 셸**이므로 Program Files 쪽 쓰기가 실패하면, 사용자 prefs에 명시적으로 기록:
```powershell
& $py -m fxhoudinimcp houdini-package --write "$env:USERPROFILE\Documents\houdini22.0\packages"
```
- 생성 파일 검증 (BOM 금지 — PowerShell `Set-Content -Encoding UTF8`이 BOM을 넣어 플러그인 로딩이 깨지는 알려진 문제):
```powershell
$f = Get-ChildItem "$env:USERPROFILE\Documents\houdini22.0\packages\*fxhoudinimcp*" | Select-Object -First 1
$bytes = [IO.File]::ReadAllBytes($f.FullName)
"{0:X2} {1:X2} {2:X2}" -f $bytes[0],$bytes[1],$bytes[2]   # EF BB BF 이면 BOM → 제거 필요
Get-Content $f.FullName -Raw
```
- 기대 JSON 형태(수동 예시):
```json
{ "env": [{ "FXHOUDINIMCP": "<...>/houdini" }], "path": "$FXHOUDINIMCP" }
```

### 3. Claude Code 등록
```powershell
& claude mcp add --scope user fxhoudini -- "<PYTHON_EXE>" -m fxhoudinimcp
& claude mcp list
& claude mcp get fxhoudini
```
- **반드시 절대 경로** 사용(클라이언트는 셸 PATH를 상속하지 않아 bare `python`은 disconnected로 표시됨).
- `install`이 이미 등록했다면 중복 등록하지 말고 `claude mcp get`으로 확인만 한다. 기존 항목의 인터프리터가 다르면 제거 후 재등록.
- 등록은 즉시 설정에 기록되지만 **도구 목록은 다음 Claude Code 세션 시작 시 로드**된다.

### 4. 재시작 순서 (사용자 수동 작업)
1. Houdini 완전 종료 → 재실행. 메뉴바에 **MCP** 메뉴가 보이는지 확인.
2. Claude Code 세션 재시작 → `/mcp` 에서 `fxhoudini` **connected** 확인.
3. 순서 중요: Houdini가 먼저 리스닝해야 클라이언트 연결이 성공한다.

### 5. 검증 사다리 (소스에서 확인한 실제 도구명)
1. `get_houdini_connection_status` → Houdini 22.0.368, 포트 8100 세션 1개. 실패해도 예외 대신 진단 정보를 반환한다.
2. `get_scene_info` → 현재 `.hip` 경로/씬 요약.
3. `build_network(dry_run=true)` → 검증만 수행(씬 변경 없음). 이어서 `build_network`로 `/obj/geo1` 아래 `box` → `transform`을 **한 호출(원자적)** 로 생성.
4. `get_node_info` → 배선/에러/쿡 상태 확인.
5. `get_geometry_info` → 포인트/프리미티브 수, bbox 확인.
6. `undo` → 도구 호출 1건이 1 undo 단위인지 확인(툴 호출로 되돌리기).
7. `execute_python`으로 `hou.applicationVersion()` 반환 확인.

> `build_network`는 `dry_run`과 원자적 생성을 지원한다. 개별 `create_node` 반복은 호출당 ~50 ms(10개 ~800 ms)이므로 가능한 한 배치로 호출한다. `connect_nodes_batch`도 존재한다.

### 6. 실패 매트릭스

| 증상 | 원인 | 해결 |
|---|---|---|
| MCP 메뉴 없음 | 패키지 미로드 | `HOUDINI_PACKAGE_VERBOSE=1`로 Houdini 실행 후 로그 확인; 경로/BOM/버전별 packages 누락 점검 |
| 클라이언트 disconnected | bare `python` 또는 패키지 미설치 인터프리터 | `claude mcp get fxhoudini`로 절대 경로 확인, 3.12 인터프리터로 재등록 |
| 엉뚱한 Houdini에 연결 | 8100–8115 스캔이 다른 인스턴스 선택 | `HOUDINI_PORT=8100` 고정, `get_houdini_connection_status`로 세션 확인 |
| 업그레이드 후 플러그인 안 뜸 | 구 경로를 가리키는 패키지 파일 | `pip install -U` 후 `houdini-package --write` 재실행 |
| Houdini 22에서 플러그인 오류 | 3.13 비호환(가능성 낮음, 22.0 테스트됨) | Houdini Script Editor에서 traceback 확인 → 필요 시 이슈 보고 |
| 무거운 cook 타임아웃 | 기본 120 s | `FXHOUDINIMCP_TIMEOUT` 상향; `write_cache`/`start_render`는 자체 데드라인 없음 |
| 권한 프롬프트 과다 | MCP 도구별 승인 | `.claude/settings.local.json` allow 규칙 추가(선택) |

### 7. 선택적 마무리(과설계 금지)
- 단일 사용자 워크스테이션이므로 `HOUDINI_PORT`는 스캔 기본값 유지 가능. 다중 인스턴스를 자주 쓰면 8100 고정.
- 작업 파일을 특정 폴더로 제한하려면 `FXHOUDINIMCP_PROJECT_ROOT` 설정(단, 노드 파라미터에 쓰는 경로는 검증하지 않음).
- 반복 프롬프트가 거슬리면 `.claude/settings.local.json`에 `mcp__fxhoudini__*` allow 규칙 추가(형식은 Claude Code 문서로 확인 후).

## 보안 고지 (정직하게)

이 구성은 **Houdini 세션 안에서 임의 Python 실행**을 허용하며 인증이 없다. 127.0.0.1에만 바인딩되고 Origin/비-loopback Host 요청은 거부하지만, 같은 PC의 다른 프로세스는 접근 가능하다. 신뢰된 1인 워크스테이션 전제이며, 원격/공유 PC에서는 사용하지 않는다.

## 예상 소요

- 설치·등록·검증: **10~15분** + Houdini/Claude Code 재시작 시간
- 사용자 수동 개입 지점: ① 씬 저장 확인 ② Houdini 재시작 ③ Claude Code 세션 재시작

## 변경되는 파일

- `%USERPROFILE%\Documents\houdini22.0\packages\fxhoudinimcp.json` (신규)
- `%USERPROFILE%\.claude.json` (user-scope MCP 등록 항목 추가, `claude mcp add`가 기록)
- Python 3.12 site-packages에 `fxhoudinimcp` 설치
- (선택) `<CLAUDE_WORKSPACE>\.claude\settings.local.json` 권한 규칙
