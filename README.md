# PanelTheme 테마

PanelTheme 프로그램(`main` 브랜치)이 읽는 테마 모음입니다. 폴더 하나가 테마 하나입니다.

| 폴더 | 이름 |
|---|---|
| `h5` | 섀도 아머 |
| `h6` | 텔레메트리 |
| `h6d` | 텔레메트리 다크 |
| `f9` | 프로미스나인 (사진 프레임 테마) |
| `apex` | 에이펙스 콕핏 |
| `studio` | 아날로그 하이파이 |
| `radar` | 전술 레이더 |
| `slash` | 키네틱 슬래시 |
| `liquid` | 수랭 리퀴드 챔버 |
| `pixelrpg` | 픽셀 RPG 퀘스트 |
| `splitflap` | 공항 스플릿-플랩 |
| `trainlcd` | 열차 · 신칸센 LCD |
| `nixie` | 닉시관 · 진공관 데스크 |
| `biomonitor` | 생체 심전도 ECG |
| `evcockpit` | EV 배터리 · PC 콕핏 |
| `evcluster` | EV 파노라마 클러스터 |
| `evclusterd` | EV 파노라마 클러스터 다크 |

- 테마 만드는 법: [THEMES_GUIDE.md](THEMES_GUIDE.md)
- 사진은 저장소에 올리지 않습니다. 사진 테마는 프로그램에서 사진을 고르거나, 테마 폴더에 `default_photo.gif`(또는 .png/.jpg)를 넣으면 기본 사진으로 씁니다. 사진이 없으면 기본 그림이 나옵니다.

## 프로그램 개발 폴더에서 쓰기

```
git clone https://github.com/GRT47/Turzx12_hwmonitor.git
cd Turzx12_hwmonitor
git worktree add themes themes
```

`themes/` 폴더가 이 브랜치가 되고, 프로그램을 빌드하면 함께 들어갑니다.
