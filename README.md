# 패널 테마

TURZX 12.3인치 USB 패널(1CBE:0123)에 AIDA64 센서 값과 기상청 날씨를 띄우는 프로그램입니다.

## 실행

`dist/PanelTheme/PanelTheme.exe`를 실행합니다. 옮길 때는 `PanelTheme` 폴더째 옮깁니다.

1. 테마 중 하나를 고르고 **패널에 표시**를 누릅니다. 켜 둔 채로 테마를 바꿀 수 있습니다.
2. 창을 닫으면 트레이에서 계속 실행됩니다. 완전히 끄려면 트레이 아이콘의 **종료**를 누릅니다.

필요한 것
- Chrome 또는 Edge (화면을 그리는 데 씁니다)
- AIDA64 실행, `Preferences > Hardware Monitoring > External Applications`의 공유 메모리 켜기
- AIDA64의 Turing LCD 출력과 TURZX 앱은 끄기 (패널은 한 프로그램만 쓸 수 있습니다)

## 브랜치

| 브랜치 | 내용 |
|---|---|
| `main` | 프로그램 (이 브랜치) |
| `themes` | 테마 폴더 모음. 프로그램 옆 `themes/` 폴더에 들어갑니다 |

개발 폴더 준비:

```
git clone https://github.com/GRT47/Turzx12_hwmonitor.git
cd Turzx12_hwmonitor
git worktree add themes themes
pip install PySide6 pyusb libusb-package pycryptodome psutil pywin32 websockets pillow pyinstaller
python build_theme.py
python gui.py
```

`themes/` 폴더에서 커밋하면 `themes` 브랜치에, 바깥에서 커밋하면 `main` 브랜치에 들어갑니다.
사진은 저장소에 올리지 않습니다. 사진 테마의 기본 사진은 각자 `themes/<테마>/default_photo.gif` 로 넣어 씁니다.

## 릴리스 (자동 업데이트)

```
python tools/release.py 1.0.1 --notes "바뀐 점"
```

`release/` 에 `PanelTheme-v1.0.1-win64.zip` 과 `SHA256SUMS.txt` 가 생깁니다.
테마는 `themes` 브랜치에 **커밋된 것만** 들어가므로 로컬 사진은 섞이지 않습니다.
GitHub의 Releases에서 태그 `v1.0.1` 로 두 파일을 올리면, 설치된 프로그램이 확인하고 설치합니다.
`version.py` 의 버전이 바뀌므로 커밋해 둡니다.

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
| `tools/` | 실행 파일 만들기, 릴리스, 지역 목록 받기, 속도 측정, AIDA64 파일 내보내기 |
| `updater.py`, `version.py` | 자동 업데이트, 버전 |

## 고칠 때

1. 화면: `src/` 수정 후 `python build_theme.py`
2. 실행 파일: `python tools/build_exe.py`
3. GUI 없이 실행: `python engine.py --theme h6d`
