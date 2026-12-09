# CelLit

실시간 스타일라이즈드 렌더링을 목표로 개인 개발 중인 프로젝트입니다.

[English](README.md) | 한국어

## CelLit — Experimental Demo (WIP)

새로운 CelLit은 기존 머티리얼·셰이더 플러그인과 달리, 소스 빌드한 Unreal Engine에 통합된 독립 렌더러입니다. 초기 데스크톱 데모에서는 방향별 광원 그룹, Ray Query 그림자, 결정론적 반사·굴절, Mesh GI 및 실시간 에디터 작업 흐름을 체험할 수 있습니다.

![CelLit Gallery 실제 게임 뷰포트](Demo/Screenshots/gallery.png)

[데모 프로젝트, 엔진 요구 사항, 조작법, 스크린샷 및 검증 결과](Demo/README.ko.md)

현재 개발 결과를 공유하고 렌더러를 직접 체험할 수 있도록 임시 공개하는 실험적 데모입니다. Developer Preview, 정식 버전 릴리스 또는 패키징된 게임이 아닙니다. 기능과 호환성은 개발 과정에서 변경될 수 있습니다.

지정된 CelLit UE 5.8.4 엔진 포크의 develop 브랜치를 사용합니다. Epic Games Launcher의 기본 에디터와 호환되지 않습니다. 수정된 엔진 소스는 별도 저장소에서 관리합니다.

### 플랫폼 검증 현황

| 플랫폼 | 상태 |
|---|---|
| Windows / D3D12 SM6 | 데모 실행 검증 완료 |
| Meta Quest 3 / Vulkan | 핵심 렌더링 알고리즘 실기기 검증 완료 |
| Quest 3 / Unreal Engine Android | 엔진 통합 예정 |
| OpenXR | 개발 예정 |

Meta Quest 3의 Adreno 740 GPU에서 네이티브 Vulkan을 이용해 CelLit의 투톤 셰이딩, 하드웨어 레이트레이싱, 반사·굴절 및 Mesh GI의 동작을 검증했습니다. Unreal Engine Android 및 OpenXR 통합은 후속 개발 예정입니다.

[Quest 3 실제 GPU 렌더링 이미지 및 상세 검증 결과](Demo/README.ko.md#quest-3-native-vulkan-검증)

---

## 이전 플러그인 (UE 5.7.x)

아래 내용은 소스 엔진 기반 데모와 구분되는 이전 플러그인의 설명입니다.

**Unreal Engine 5.7.x용 커스텀 스타일라이즈드 셰이더 플러그인**

https://github.com/user-attachments/assets/c5684bb8-bc8e-4f75-a79a-8e4123d7cd17

### 지원 기능

- Lumen GI
- PBR
- VSM

### 미지원 기능

- Substrate
- Path Tracing
- Mega Light
- Lumen Reflection

### 주요 특징

- Directional Light 및 Local Light 지원

  <img width="513" height="513" alt="방향광과 로컬 광원" src="https://github.com/user-attachments/assets/077770e0-ea57-47f9-b962-0aaa62f3939f" />
  <img width="513" height="513" alt="렌더링 화면" src="https://github.com/user-attachments/assets/aad34a84-4583-4663-95b8-fe996ba64eed" />

- Lumen GI 지원

  <img width="513" height="513" alt="Lumen GI" src="https://github.com/user-attachments/assets/9ffe03fd-7709-45d9-a56f-cf544e2c52fa" />

- 투영 방식의 머리카락 그림자

  <img width="513" height="513" alt="머리카락 그림자" src="https://github.com/user-attachments/assets/bcaa6517-4533-41be-b76a-11cc427843b0" />

- 툰 스타일 머리카락 하이라이트

  <img width="513" height="513" alt="머리카락 하이라이트" src="https://github.com/user-attachments/assets/d79964ec-bb45-44f2-86ae-02df69b80e8f" />

- 툰 스타일 눈 하이라이트

  <img width="513" height="513" alt="눈 하이라이트" src="https://github.com/user-attachments/assets/d6b29fb0-2329-416f-be9c-d3238663e7d0" />

- VSM 기반 셀프 오클루전 억제

### 변경 이력

투영 방식의 머리카락 그림자를 구현했습니다. 기존 불투명도 재주입 방식은 캡처 중 프레임 저하를 일으켜 제거했습니다.

### 참고 사항

- Project Settings에서 Substrate Material을 비활성화해야 합니다.
- MacBook Air(M4)에서 테스트했습니다.

### 구현 상세

#### NPR 캐릭터 렌더링의 그림자 제어

NPR 캐릭터 렌더링에서는 물리적으로 정확한 그림자가 항상 바람직한 것은 아닙니다.

노멀 기반 N·L 셰이딩도 의도한 2D 캐릭터 디자인을 방해할 수 있습니다. 따라서 NPR 셰이더는 SDF 얼굴 그림자 맵, 라이트 맵, 편집된 노멀 등 아티스트가 제어하는 데이터를 이용해 N·L 응답을 대체하거나 조정하기도 합니다.

투사 그림자 역시 문제가 될 수 있습니다. 원치 않는 셀프 섀도는 줄이면서 의도한 투사 그림자만 남기기 위해, 일부 캐릭터 렌더링 파이프라인은 캐릭터 전용 그림자·가시성 패스 또는 별도의 스타일라이즈드 그림자 마스크를 사용합니다.

UE_CelLit은 얼굴의 투사 그림자를 억제하기 위해 별도 그림자 패스를 추가하는 대신 Unreal Engine 내부의 Transmission 동작을 활용합니다.

Unreal Engine에서 Transmission 관련 그림자 동작은 섀도 맵에서 첫 번째 차폐체까지의 거리를 머티리얼 불투명도로 스케일링하는 것으로 해석할 수 있습니다. 여러 외부 차폐체가 존재하는 경우 등 모든 상황에서 물리적으로 정확하지는 않지만, 가까운 거리의 셀프 섀도를 억제하는 데 효과적입니다.

개념적으로는 셰이딩 지점 주위에 가상의 껍질을 두는 것과 비슷합니다. 이 국소 범위에 있는 차폐체의 영향을 약화하거나 무시해 얼굴의 원치 않는 셀프 섀도를 줄입니다. 얼굴이 대체로 볼록하고 구에 가까운 형태이므로 이러한 근사가 스타일라이즈드 얼굴 셰이딩에 잘 맞습니다.

하지만 얼굴에는 의도적인 머리카락 그림자가 필요합니다. NPR 캐릭터 렌더링에서 머리카락 투사 그림자는 생략하거나 별도로 스타일라이즈하는 경우가 많습니다. UE_CelLit은 광원 방향에 따라 머리카락 차폐를 동적으로 투영하는 후자의 방법을 사용합니다.

머리카락 픽셀은 `GBuffer.CustomData`에 표시하고, 셰이더는 광원 벡터에 기반해 투영된 화면 공간 위치를 샘플링합니다. 투영된 샘플이 머리카락이면 그 결과와 Unreal Engine의 그림자 항을 결합해 얼굴에 제어된 머리카락 투사 그림자를 만듭니다. 의도하지 않은 그림자를 줄이기 위한 추가 로직도 적용합니다.

#### 머리카락 하이라이트

간소화된 Kajiya-Kay 방식의 탄젠트 하이라이트를 기반으로 합니다.

탄젠트와 유사한 방향을 옥타헤드럴 인코딩으로 `GBuffer.CustomData.yz`에 저장합니다. 조명 계산 시 이를 디코딩해 스타일라이즈드 이방성 하이라이트를 계산하고, 결과를 이산화해 툰 스타일의 머리카락 하이라이트를 만듭니다.

#### 눈 하이라이트

VRoid 스타일 캐릭터의 실제 눈 표면은 이상적인 구형 표면과 차이가 커서 원하는 스페큘러 하이라이트를 만들기 어려울 수 있습니다.

이를 해결하기 위해 UE_CelLit은 가상의 안구 구면 노멀을 생성하고 눈 하이라이트 계산에 사용합니다. 원래 메시 노멀과 독립적으로 툰 스타일 눈 하이라이트를 제어할 수 있습니다.

#### 외곽선

깊이 버퍼에 Sobel 필터를 적용하는 후처리 패스에서 외곽선을 계산합니다.

`GBuffer.CustomData.x`에 저장된 제어 비트로 외곽선 계산에 포함할 픽셀을 선택할 수 있습니다.

#### Custom Data 패킹

UE_CelLit은 `GBuffer.CustomData.x`를 압축된 제어 버퍼로 사용합니다.

하나의 3D 벡터를 옥타헤드럴 인코딩해 `GBuffer.CustomData.yz`에 저장하며, 활성화된 제어 비트에 따라 그 의미가 달라집니다.

| 비트 | 이름 | 설명 |
|---:|---|---|
| 0 | `UseLambertShadow` | 노멀 기반 N·L 셰이딩을 활성화합니다. |
| 1 | `UseDiscreteSurfaceShadow` | 투사 그림자를 단계적인 툰 스타일 그림자로 양자화합니다. |
| 2 | `UseEyeHighlight` | `CustomData.yz`를 툰 눈 하이라이트용 눈 또는 홍채 중심의 뷰포트 UV로 해석합니다. |
| 3 | `UseHairHighlight` | `CustomData.yz`를 머리카락 하이라이트용 탄젠트와 유사한 방향으로 해석합니다. |
| 4 | `UseSubLambertShadow` | `CustomData.yz`를 스타일라이즈드 N·L 셰이딩의 대체 노멀로 해석합니다. 여러 렌더링 기능에서 공유하는 Unreal Engine의 기본 월드 노멀을 수정하지 않습니다. |
| 5 | `UseOutline` | 후처리 외곽선 패스에서 픽셀을 외곽선 대상으로 표시합니다. |
| 6 | 예약 | 이전에 제거된 기능에서 사용하던 비트입니다. |
| 7 | `IsHair` | 투영 방식의 머리카락 그림자와 관련 효과를 위해 픽셀을 머리카락으로 표시합니다. |
