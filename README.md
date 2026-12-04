# 패널 테마

TURZX 12.3인치 USB 패널(1CBE:0123)에 AIDA64 센서 값과 기상청 날씨를 띄우는 프로그램입니다.

## 실행

`dist/PanelTheme/PanelTheme.exe`를 실행합니다. 옮길 때는 `PanelTheme` 폴더째 옮깁니다.

1. 테마 세 개 중 하나를 고르고 **패널에 표시**를 누릅니다. 켜 둔 채로 테마를 바꿀 수 있습니다.
2. 창을 닫으면 트레이에서 계속 실행됩니다. 완전히 끄려면 트레이 아이콘의 **종료**를 누릅니다.

필요한 것
- Chrome 또는 Edge (화면을 그리는 데 씁니다)
- AIDA64 실행, `Preferences > Hardware Monitoring > External Applications`의 공유 메모리 켜기
- AIDA64의 Turing LCD 출력과 TURZX 앱은 끄기 (패널은 한 프로그램만 쓸 수 있습니다)

## 날씨

- 지역은 검색하거나 시도, 시군구, 동 순서로 고릅니다. 전국 목록은 프로그램에 들어 있어 검색어가 외부로 나가지 않습니다.
- **인증키가 있으면** 기상청 단기예보 조회서비스를 씁니다. 공공데이터포털이나 기상청 API허브에서 무료로 발급받습니다.
- **인증키가 없으면** 날씨누리 동네예보 RSS를 씁니다. 2025년 3월 중단 공지된 서비스라 언제든 끊길 수 있습니다.
- 인증키는 Windows 계정으로 암호화해 `%APPDATA%\PanelTheme\weather.key`에 저장합니다.
- 10분마다 갱신합니다.

## 폴더

| 경로 | 내용 |
|---|---|
| `dist/PanelTheme/` | 실행 프로그램 |
| `gui.py`, `engine.py` | 설정 창, 화면 생성과 전송 |
| `panel.py`, `sensors.py`, `kma.py`, `settings.py` | 패널 통신, 센서, 날씨, 설정 |
| `src/` | 화면 원본. `themes.js`(배치), `fx.js`(움직이는 부품) |
| `theme.html` | 화면. `build_theme.py`가 `src/`를 묶어 만듭니다 |
| `regions.json` | 전국 지역 목록 |
| `preview/` | 테마 미리보기 |
| `tools/` | 실행 파일 만들기, 지역 목록 받기, 속도 측정, AIDA64 파일 내보내기 |
| `aida64/` | AIDA64 단독용 파일. 애니메이션과 날씨가 없는 이전 배치이고 불러오기는 미확인 |
| `../mockups/` | 예전 시안 (지금 화면과는 별개) |

## 고칠 때

1. 화면: `src/` 수정 후 `python build_theme.py`
2. 실행 파일: `python tools/build_exe.py`
3. GUI 없이 실행: `python engine.py --theme h6d`
