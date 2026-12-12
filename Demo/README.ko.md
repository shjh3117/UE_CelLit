# CelLit — Experimental Demo (WIP)

[English](README.md) | 한국어

**Light / Optics / Radiance**

독립 CelLit 렌더러를 체험하고 직접 편집할 수 있는 소규모 데스크톱 Unreal Engine 쇼케이스입니다. 이전 UE 5.7 머티리얼·셰이더 플러그인이 아니라 현재 개발 중인 소스 엔진 기반 임시 공개 데모입니다.

현재 정식 CelLit 버전, Developer Preview 릴리스 또는 패키징된 게임은 제공하지 않습니다. 개발 결과를 공유하고 관심 있는 개발자가 직접 실행해 보는 것이 목적이며, 기능과 호환성은 개발 과정에서 변경될 수 있습니다.

![Gallery — CelLit 실제 게임 뷰포트](Screenshots/gallery.png)

## 요구 사항 및 설치

- Windows, D3D12 SM6, 하드웨어 레이트레이싱과 인라인 삼각형 충돌 처리를 지원하는 GPU 및 드라이버. GeForce RTX 5060 Ti에서 검증했습니다.
- UE 5.8.4 기반 CelLit 소스 엔진: **develop** 브랜치의 [ca019b62322db28da9b1cc3cd19d7536bb853e8b](https://github.com/shjh3117/UnrealEngine/commit/ca019b62322db28da9b1cc3cd19d7536bb853e8b) 커밋.
- 엔진 빌드에 필요한 Visual Studio 2022 C++ 빌드 도구 및 Windows SDK.

이 데모 저장소에는 수정된 Unreal Engine 소스나 에디터 바이너리가 포함되어 있지 않습니다. Unreal Engine 소스 접근 방법은 [Epic Games 공식 GitHub 소스 접근 안내](https://www.unrealengine.com/ue-on-github)를 참고하세요.

### 소스 엔진 빌드

지정된 CelLit 엔진 커밋을 엔진 README에 따라 빌드합니다. 새 엔진 체크아웃에서 실행하는 예시는 다음과 같습니다.

```powershell
git clone --branch develop --single-branch https://github.com/shjh3117/UnrealEngine.git
Set-Location UnrealEngine
git checkout ca019b62322db28da9b1cc3cd19d7536bb853e8b
.\Setup.bat
.\GenerateProjectFiles.bat
.\Engine\Build\BatchFiles\Build.bat UnrealEditor Win64 Development -WaitMutex
.\Engine\Build\BatchFiles\Build.bat ShaderCompileWorker Win64 Development -WaitMutex
```

### 데모 실행

기본 Launcher 에디터가 아닌 위에서 빌드한 CelLit 엔진을 사용합니다. `Demo` 폴더에서 다음 명령을 실행하세요.

```powershell
# 에디터
.\Launch-Demo.ps1 -EngineRoot "C:\Path\To\UnrealEngine"

# 게임 모드
.\Launch-Demo.ps1 -EngineRoot "C:\Path\To\UnrealEngine" -Mode Game -Scene Gallery
```

또는 소스 빌드한 `UnrealEditor.exe`에 `CelLitDemo.uproject`, `-d3d12 -sm6` 옵션을 전달하여 직접 실행합니다. 게임 모드는 `-game`을 추가합니다.

프로젝트에는 CelLit 사용 설정이 이미 적용되어 있습니다. 별도의 프로젝트 C++ 모듈이나 외부 에셋 플러그인을 컴파일할 필요는 없습니다. 엔진에 포함된 CelLitTools 플러그인이 필요합니다.

## 데모 장면

| 맵 | 전시 내용 |
|---|---|
| L_Gallery | 거울 구체, 투명 유전체 구체, 투톤 조각, 컬러 조명, 건축 구조물의 반사를 보여주는 야외 갤러리 |
| L_LightLab | 서로 다른 방향의 따뜻한 광원과 차가운 광원, 슬랫 차폐체, 동일한 도자기 재질 구체 4개를 이용한 조명 비교 |
| L_OpticsLab | 거울·새틴 금속 비교, 굴절률 1.46·1.82 비교, 거친 금속 및 확산광 수광체, 발광·컬러 패널 |

![Light Lab — 조명 및 그림자](Screenshots/light-lab.png)

![Optics Lab — 반사·굴절 및 간접광](Screenshots/optics-lab.png)

에디터의 `Content/CelLitDemo/Maps`에서 원하는 맵을 열고 일반적인 Lit 원근 투영 뷰포트를 사용합니다. 각 맵에는 Overview 카메라와 Player Start가 있습니다. 기본 에디터 카메라 구도가 다르다면 Overview 카메라를 Pilot하여 전시 구도를 확인할 수 있습니다.

`Project Settings > Engine > CelLit`에서 렌더러 활성화 여부를 설정합니다. 설정 변경 후에는 에디터를 재시작해야 합니다.

전시물은 Outliner 폴더로 분류되어 있습니다. 광학 전시물을 선택하고 Details 패널에서 **CelLit Optical Material** 컴포넌트를 수정하면 보조 광선에 사용하는 균일 재질 데이터를 편집할 수 있습니다. 카메라에서 직접 보이는 표면의 속성은 실제 UE 머티리얼을 할당하고 수정합니다.

Custom Primitive Data의 20~32번 슬롯은 CelLit용으로 예약되어 있으므로 다른 데이터와 중복해서 사용하지 마세요. 유리는 UE의 기본 Translucent 머티리얼 패스 대신 불투명 캐리어 메시를 이용해 표현합니다.

## 게임 조작법 (Development)

| 키 | 동작 |
|---|---|
| W / A / S / D, 마우스 | UE DefaultPawn으로 이동 및 시점 변경 |
| E / Q | 상승 / 하강 |
| 1 | 최종 셰이딩 |
| 2 | Base Color |
| 3 | World Normal |
| 4 | Metallic / Roughness / AO |
| 5 | 광선 가시성(그림자) |
| 6 | Ray Hit ID |
| 7 | Mesh GI |
| 8 | 광학 기여도 |
| G | Mesh GI 켜기 / 끄기 |
| O | 반사·굴절 경로 켜기 / 끄기 |
| P | FPS 표시 전환 |
| J / K / L | Gallery / Light Lab / Optics Lab 이동 |
| Home | 현재 레벨 재시작 |
| ~ | UE 콘솔 |

단축키는 프로젝트의 Development DebugExecBindings를 사용하며 Shipping용 UI는 아닙니다. 버퍼 시각화 후 1번 키를 누르면 최종 셰이딩으로 돌아옵니다. 테스트에서 1, 5, G, O, J, K, L 키와 Gallery 복귀를 실제로 검증했습니다.

## 검증 결과

세 맵 및 다섯 개의 추가 기능 분리 시각화에서 1280 × 720 Standalone 화면 캡처 8회가 통과했습니다. 에디터에서는 저장된 프로젝트 설정, 실제 액터 선택, 투과율 자동 반영, PIE 시작·종료, 세 맵 열기를 포함해 21개의 검사 로그가 통과했습니다. 모든 테스트 프로세스가 정상 종료했습니다.

| 비교 항목 | 변경된 픽셀 수 (최대 RGB 채널 차이 > 3) |
|---|---:|
| 광학 효과 활성 / 비활성 | 229,131 |
| Mesh GI 시각화 활성 / 비활성 | 414,596 |
| 에디터에서 투과율 실시간 변경 | 106,270 |
| PIE 종료 후 원래 에디터 뷰 복귀 | 0 |
| 맵 이동 후 Gallery 복귀 | 0 |

Light Lab의 광선 가시성 시각화에서는 검은색 픽셀 134,709개와 흰색 픽셀 318,655개를 확인했습니다. 이는 기능 동작을 확인하는 픽셀 검사이며, 재현 가능한 최대 FPS 벤치마크는 아닙니다. 캡처 테스트는 60 FPS로 제한했지만 데모 프로젝트 자체에는 프레임 제한을 설정하지 않았습니다.

![광선 가시성](Screenshots/shadow-visibility.png)

![Mesh GI](Screenshots/mesh-gi.png)

![광학 기여도](Screenshots/optical-contribution.png)

![에디터 액터 선택](Screenshots/editor-selected.png)

[상세 검증 결과 JSON](Scripts/results.json)

## Quest 3 Native Vulkan 검증

| 플랫폼 | 상태 |
|---|---|
| Windows / D3D12 SM6 | Unreal Engine 데모 실행 검증 완료 |
| Meta Quest 3 / Vulkan | 핵심 렌더링 알고리즘 실기기 검증 완료 |
| Quest 3 / Unreal Engine Android | 별도 실험 빌드에서 양안 렌더링 확인 |
| OpenXR | 네이티브 멀티뷰 실험 중 |

Meta Quest 3의 Adreno 740 GPU에서 네이티브 Vulkan을 이용해 CelLit의 투톤 셰이딩, 하드웨어 레이트레이싱, 반사·굴절 및 Mesh GI의 동작을 검증했습니다.

![Quest 3 실제 GPU 출력: 최종 셰이딩, 광학 효과 비활성화, Mesh GI, 광선 가시성](Screenshots/quest3-native-comparison.png)

*Quest 3(Android 14)에서 GPU 출력 데이터를 직접 읽어온 이미지입니다. 각 화면의 원본 해상도는 256 × 144이며 비교를 위해 확대했습니다. 지정된 CelLit 엔진의 표면 셰이더 계산을 네이티브 Vulkan에 연결하고, 7개 메시 인스턴스로 구성한 작은 장면을 렌더링했습니다. Unreal Engine APK 실행 화면이나 헤드셋 화면 캡처는 아닙니다.*

| 실기기 검증 항목 | 결과 |
|---|---|
| BLAS / TLAS, 지정 광선 hit 및 miss | PASS |
| 방향별 광원 그룹, Fresnel 및 전반사 | PASS |
| 유효한 Mesh GI 계산 결과 | 7 / 7 |
| 광학 효과 ON/OFF (최대 RGB 채널 차이 > 3) | 22,617개 픽셀 변경 |
| Mesh GI ON/OFF (최대 RGB 채널 차이 > 3) | 22,818개 픽셀 변경 |
| 광선 가시성 | 차폐된 검은색 6,513개 / 보이는 흰색 16,305개 픽셀 |
| 동일 프레임의 float4 출력 버퍼 반복 비교 | 비트 단위 일치 |

[Quest 3 네이티브 검증 결과 JSON](Scripts/quest3-native-results.json). 이 결과는 해당 GPU에서 셰이더 계산의 이식 가능성을 검증한 것이며, 전체 Unreal Engine Android 지원이나 FPS 벤치마크를 의미하지 않습니다.

### Quest 3에서 진행한 별도 엔진 실험

2026년 12월 12일 기준 [실험용 엔진 커밋](https://github.com/shjh3117/UnrealEngine/commit/879643942c188b21facfb59392eb85b8f2d42472)으로 Android APK를 빌드했습니다. Quest 3에서 양안 표면 ID 기록과 네이티브 멀티뷰 후처리 실행을 확인했습니다. 위의 Windows 데모는 설치 안내에 명시한 엔진 커밋을 사용합니다.

- 고정 포비티드 렌더링(FFR)을 끈 상태에서 1×1, 4×4, 적응형 설정은 표본의 표면 ID가 일치했습니다. 2×2에서는 래스터에만 기록된 표본이 1개 있었습니다.
- FFR Medium에서는 ID가 다른 표본 3개와 래스터에만 기록된 표본 65개가 발견됐습니다.
- 협력형 셰이딩은 빌드까지 확인했습니다. Quest에서 양안 HDR 결과와 성능은 아직 검증하지 않았습니다.

## 재현 및 에셋 재생성

`.umap`, `.uasset` 파일이 포함되어 있으므로 실행하기 위해 에셋을 다시 생성할 필요는 없습니다. 자체 제작한 간단한 머티리얼 그래프, 비트맵 표지판과 엔진 BasicShapes 참조로 구성했습니다. 엔진 메시 파일을 복사하거나 이전 플러그인의 캐릭터 에셋을 사용할 필요는 없습니다.

`Scripts/CreateDemo.py`는 이 데모와 동일하게 구성한 **새 빈 프로젝트**에서 세 레벨, 머티리얼, 표지판을 생성합니다. CelLitTools 및 PythonScriptPlugin이 활성화되어 있어야 합니다. 기존 데모 에셋이 존재하면 덮어쓰지 않고 실행을 중단합니다.

```powershell
& "C:\Path\To\UnrealEngine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "C:\EmptyDemo\CelLitDemo.uproject" -run=pythonscript -script="C:\Path\To\CreateDemo.py" -NullRHI -unattended
```

생성기가 만든 원본 표지판 텍스처는 Git에서 제외되는 Saved 폴더에 저장됩니다.

`ValidateDemoEditor.py`는 테스트 수정 사항을 저장하지 않고 기존 맵을 검증합니다. 임시 프로젝트 복사본에서 `-ExecutePythonScript=<스크립트 절대 경로> -unattended -d3d12 -sm6` 옵션으로 실행합니다.

`CaptureDemo.py`와 `ValidateKeys.py`는 게임 뷰 캡처 및 지정된 키 입력을 검사하는 Windows용 Python 스크립트입니다. 캡처 스크립트에는 Pillow가 필요합니다. 두 스크립트 모두 `--editor`, `--project`, `--output` 인수를 받습니다.

```powershell
python Scripts\CaptureDemo.py --editor "C:\Path\To\UnrealEngine\Engine\Binaries\Win64\UnrealEditor.exe" --output C:\CelLitCaptures --map OpticsLab --tag optics --mode 0
```

## 현재 제한 사항

이 데모는 Composition과 모바일 단계 이전에 개발 현황을 공유하기 위한 실험적 임시 공개본입니다.

완전한 톤 매핑, 색 관리, AA, 대기 산란, 안개, HDR 표시 및 UE 전체 후처리 체인이 적용되지 않은 실험적 CelLit 출력을 사용합니다. 일부 광학 경계, 보조 광선의 노멀, Roughness 추정에는 근사가 사용됩니다.

GI는 매 프레임 샘플링하며, 보조 광선 재질은 메시마다 균일한 데이터를 사용합니다. 보조 광선 충돌 지점에서의 전체 머티리얼 그래프 평가는 아직 구현하지 않았습니다.

UE 기본 투명 재질, Nanite, Substrate, 복잡한 동적 메시, Android/Quest 3 엔진 런타임과 XR은 이번 데모의 지원 범위에 포함되지 않습니다. 미리보기와 캡처의 대체 경로에서는 기존 UE 렌더러가 사용될 수 있으며, 모든 에디터 조작 도구의 호환성을 검증한 것은 아닙니다. 게임 패키징 및 다른 사용자 환경에서의 독립 실행 검증은 아직 진행하지 않았습니다.

Unreal Engine 라이선스가 허용하는 범위 밖에서 엔진 소스와 에디터 바이너리를 재배포하지 마세요. 원래 프로젝트의 라이선스는 저장소 루트에 있으며, 엔진 에셋과 런타임에는 각각의 이용 조건이 적용됩니다.
