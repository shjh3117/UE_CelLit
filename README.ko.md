# CelLit

[English](README.md) · 한국어

**CelLit은 Unreal Engine 5.7용 툰 셰이딩 플러그인입니다.** 얼굴에 생기는 불필요한 그림자를 줄이고, 빛의 방향에 따라 앞머리 그림자를 얼굴에 드리웁니다. 머리카락과 눈에는 각각 다른 방식으로 하이라이트를 표현합니다.

[UE 5.7 플러그인 보기](https://github.com/shjh3117/UE_CelLit/tree/develop/5.7/CelLit) · [구현 상세](https://github.com/shjh3117/UE_CelLit/blob/develop/5.7/README.ko.md#구현-상세) · [버전별 안내](#버전별-안내)

https://github.com/user-attachments/assets/c5684bb8-bc8e-4f75-a79a-8e4123d7cd17

## 렌더링 예시

| 방향광과 로컬 광원 | 조명 적용 예시 | Lumen 간접광 |
| :---: | :---: | :---: |
| ![방향광과 로컬 광원](https://github.com/user-attachments/assets/077770e0-ea57-47f9-b962-0aaa62f3939f) | ![조명 적용 예시](https://github.com/user-attachments/assets/aad34a84-4583-4663-95b8-fe996ba64eed) | ![Lumen 간접광](https://github.com/user-attachments/assets/9ffe03fd-7709-45d9-a56f-cf544e2c52fa) |

| 얼굴에 투영된 머리카락 그림자 | 머리카락 하이라이트 | 눈 하이라이트 |
| :---: | :---: | :---: |
| ![얼굴에 투영된 머리카락 그림자](https://github.com/user-attachments/assets/bcaa6517-4533-41be-b76a-11cc427843b0) | ![머리카락 하이라이트](https://github.com/user-attachments/assets/d79964ec-bb45-44f2-86ae-02df69b80e8f) | ![눈 하이라이트](https://github.com/user-attachments/assets/d6b29fb0-2329-416f-be9c-d3238663e7d0) |

플러그인은 버추얼 섀도 맵(VSM)을 이용해 얼굴의 자기 그림자를 줄입니다. 깊이 버퍼에서 외곽선을 추출하고, 머티리얼에서 외곽선을 적용할 부분을 선택할 수 있습니다.

## UE 5.7 플러그인 받기

```sh
git clone --single-branch --branch develop/5.7 https://github.com/shjh3117/UE_CelLit.git
```

플러그인은 `CelLit/` 폴더에 있습니다. **프로젝트 설정에서 Substrate Material을 꺼 주세요.**

| 구분 | UE 5.7 플러그인 |
| --- | --- |
| 지원 | 방향광과 로컬 광원, Lumen GI, PBR, VSM |
| 미지원 | Substrate, 패스 트레이싱, MegaLights, Lumen 반사 |
| 테스트 환경 | MacBook Air (M4) |

## 버전별 안내

| Unreal Engine | 브랜치 | 구성 |
| --- | --- | --- |
| **5.7.1** | [develop/5.7](https://github.com/shjh3117/UE_CelLit/tree/develop/5.7) | [툰 셰이딩 플러그인](https://github.com/shjh3117/UE_CelLit/tree/develop/5.7/CelLit) |
| 5.8.4 | [develop/5.8](https://github.com/shjh3117/UE_CelLit/tree/develop/5.8) | 전용 엔진을 소스에서 빌드해 실행하는 [실험용 데스크톱 데모](https://github.com/shjh3117/UE_CelLit/blob/develop/5.8/Demo/README.ko.md) |
| 5.6.0 | [develop/5.6](https://github.com/shjh3117/UE_CelLit/tree/develop/5.6) | [UE 5.6용 플러그인](https://github.com/shjh3117/UE_CelLit/tree/develop/5.6/CelLit) |
