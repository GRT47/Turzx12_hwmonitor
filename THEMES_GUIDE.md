# PanelTheme 외부 테마 제작 가이드

`PanelTheme.exe` 옆의 `themes/` 폴더에 하위 폴더를 넣으면 **프로그램을 다시 빌드하지 않고** 테마를 추가하거나 수정할 수 있습니다.

1. GUI에서 **테마 폴더 열기**를 눌러 `themes/` 폴더를 엽니다.
2. 새 폴더(예: `themes/my_theme/`)를 만들고 테마 파일을 작성합니다.
3. GUI에서 **테마 새로고침**을 누르면 목록과 트레이 메뉴에 즉시 반영됩니다.
   - 이미 패널에 표시 중일 때 파일을 수정한 뒤 **테마 새로고침**을 누르면 재시작 없이 화면이 바로 갱신됩니다.

---

## 폴더 구조

```text
themes/
├─ my_theme/
│  ├─ theme.json     (선택, 권장: 테마 이름·진입 파일·미리보기 지정)
│  ├─ theme.js       (방법 A: 내장 위젯/부품 재사용)
│  ├─ index.html     (방법 B: 완전 독립 HTML/CSS/Canvas/SVG)
│  ├─ preview.png    (선택: 1920×720 또는 16:6 비율 미리보기 이미지)
│  └─ assets/        (선택: 배경 이미지, 폰트, CSS 등 로컬 파일)
```

- 이름이 `.` 또는 `_`로 시작하는 폴더는 무시됩니다.
- `theme.json`이 없어도 폴더 안에 `index.html` 또는 `theme.js`가 있으면 자동 인식합니다.

---

## `theme.json` 설정 항목

```json
{
  "name": "내 커스텀 테마",
  "entry": "theme.js",
  "preview": "preview.png",
  "order": 100,
  "photo": false,
  "description": "테마 설명(툴팁 표시)"
}
```

| 키 | 설명 | 기본값 |
|---|---|---|
| `name` | GUI와 트레이에 표시될 테마 이름 | 폴더명 |
| `entry` | 진입 파일 (`theme.js` 또는 `index.html`) | `index.html` 우선, 없으면 `theme.js` |
| `preview` | GUI 카드 미리보기 이미지 경로 | `preview.png` / `.jpg` / `.webp` 자동 탐색, 없으면 기본 카드 |
| `order` | 목록 정렬 순서 (숫자가 작을수록 앞) | `100` |
| `photo` | 포토 프레임(`CFG.photos`) 사용 여부 | `false` |
| `description` | 테마 카드에 보이는 설명 | `""` |
| `default_photo` | 사진을 고르지 않았을 때 쓸 테마 폴더 안의 사진 (예: `default_photo.gif`). 저장소에는 올리지 않습니다 | 없음 |
| `min_app` | 이 테마가 필요로 하는 최소 프로그램 버전 (예: `"1.1.0"`). 더 낮은 프로그램은 테마 업데이트 때 이 테마를 건너뜁니다 | 없음 |

---

## 방법 A: `theme.js` (내장 부품 활용, 빠르고 간결함)

내장된 `core.js`, `parts.js`, `fx.js` 위젯(`stage`, `plate`, `seg`, `reactor`, `rotor`, `equalizer`, `cells`, `netgraph`, `drives`, `weather` 등)을 그대로 사용할 수 있습니다.

```javascript
registerTheme('my_theme', function () {
  const s = stage('MY');
  s.raw(`<rect width="1920" height="720" fill="#10131a"/>`);

  // 테마 폴더 안의 로컬 파일 경로는 asset()으로 참조합니다.
  // 예: s.el('image', { href: asset('assets/bg.png'), width: 1920, height: 720 });

  s.txt(60, 110, 'CPU LOAD', 32, '#8b95a5', CN);
  s.data(60, 210, 'CPULOAD', 110, '#ffffff', B());
  seg(s, 60, 240, 420, 28, 'CPULOAD', { c: '#4ef2b8', c2: '#58dcff', bg: '#202636', n: 24 });

  if (WX_ON) {
    weather(s, 60, 620, '#ffffff', '#8b95a5', {
      sun: '#ffd480', moon: '#d9dcff', cloud: '#aab0c8', rain: '#58dcff', snow: '#ffffff', max: 190
    });
  }
  return s;
});
```

- `registerTheme(id, fn)`의 `id`는 **폴더 이름**과 같아야 합니다.
- `theme.js`에서는 `<base>`가 설정되지 않으므로 로컬 이미지·폰트는 `asset('상대경로')`를 사용하세요.
- `CFG.photos`를 사용하는 경우 각 항목의 `photo.src`에는 이미 완전한 `file:///` 경로가 들어 있습니다.

---

## 방법 B: `index.html` (완전 독립 웹 페이지)

원하는 HTML, CSS, Canvas, WebGL, Lottie, Three.js, SVG를 자유롭게 사용할 수 있습니다.
브라우저가 해당 폴더의 `index.html`을 직접 열기 때문에 `assets/bg.png`, `style.css` 같은 **상대 경로**가 그대로 동작합니다.

### 뷰포트와 회전 규칙 (12.3인치 패널)

- 패널 물리 해상도는 세로 `720 × 1920`이며, 논리 디자인 기준은 가로 `1920 × 720`입니다.
- `window.CFG.rotate` 값(`90` 또는 `270`)에 맞춰 루트 컨테이너를 회전시키면 GUI의 **화면 180° 뒤집기** 옵션과 일치합니다.

```html
<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { width: 100%; height: 100%; overflow: hidden; background: #0b0e14; color: #f4f6fb; font-family: Bahnschrift, "Malgun Gothic", sans-serif; }
  #root { position: absolute; left: 0; top: 0; width: 1920px; height: 720px; transform-origin: 0 0; padding: 48px; }
</style>
</head>
<body>
<div id="root">
  <h1 id="cpu">--%</h1>
  <p id="wx">날씨 대기 중</p>
</div>
<script>
  const cfg = window.CFG || {};
  const root = document.getElementById('root');
  if (cfg.rotate === 270) root.style.transform = 'translate(0,1920px) rotate(-90deg)';
  else if (cfg.rotate === 90) root.style.transform = 'translate(720px,0) rotate(90deg)';

  window.feed = function (d) {
    document.getElementById('cpu').textContent =
      Number.isFinite(d.CPULOAD) ? Math.round(d.CPULOAD) + '%' : '--%';
  };

  window.setWeather = function (w) {
    if (!w) return;
    document.getElementById('wx').textContent =
      (w.city || '') + ' ' + (w.temp != null ? Math.round(w.temp) + '° ' : '') + (w.text || '');
  };
</script>
</body>
</html>
```

---

## 파이썬 엔진이 전달하는 API

### 1. 초기 설정 `window.CFG`

- `theme`: 선택된 테마 ID
- `fps`: 목표 FPS (기본 30)
- `rotate`: `90` 또는 `270` (화면 180° 뒤집기)
- `animate`: `true` / `false`
- `weather`: 날씨 표시 여부 (`true` / `false`)
- `vram`, `ram`: VRAM / RAM 총 용량 (MB)
- `number_interval`, `smooth`: GUI 설정값
- `photos`: 포토 프레임 목록 `[{ src, pal, name, anim, align }, ...]`
- `photo_interval`: 사진 전환 간격(초)
- `base`: 테마 폴더의 `file:///` 기준 URL

### 2. 센서 데이터 `window.feed(d)` (약 1초마다 호출)

- CPU: `CPULOAD`(%), `CPUTEMP`(°C), `CPUCLOCK`(MHz), `CPUPWR`(W), `CPUV`(V), `CPUFAN`(RPM)
- GPU: `GPULOAD`(%), `GPUTEMP`(°C), `HOT`(°C), `GPUCLOCK`(MHz), `GPUPWR`(W), `GPUV`(V), `GPUFAN`(RPM), `TDP`(%)
- VRAM: `VLOAD`(%), `VTEMP`(°C), `VUSED`(MB), `VTOTAL`(MB), `GPUMCLK`(MHz)
- RAM: `RAMLOAD`(%), `RUSED`(MB), `RFREE`(MB), `RTOTAL`(MB), `RTEMP`(°C), `MEMCLK`(MHz), `DIMMV`(V)
- 시스템/디스크/네트워크: `FAN1`, `FAN2`, `VRM`, `BOARD`, `HDDTEMP`, `DRVLOAD`, `DREAD`, `DWRITE`, `DOWN`(KB/s), `UP`(KB/s)
- 배열/문자: `cores` (스레드별 사용률 숫자 배열, 예: `[35.2, 12.0, ...]`), `drives` (`[[드라이브 문자, 사용률], ...]`, 예: `[["C", 73.0], ["D", 99.4]]`), `uptime` (예: `"4일 2시간"`)

### 3. 날씨 `window.setWeather(w)`

- `temp`(°C), `code`(기상 코드), `day`(낮 여부), `text`(날씨 설명), `sub`(보조 문구), `city`(지역명)

---

## 성능 권장 사항

- 12.3인치 패널은 헤드리스 브라우저의 화면을 JPEG로 캡처해 USB로 전송합니다.
- **반투명(`backdrop-filter`, `rgba` 큰 면적 오버레이)**이나 **`clip-path` 내부의 매 프레임 `opacity` 변화**는 화면 전체 재합성을 유발해 프레임 드랍이 생길 수 있습니다. 가급적 불투명 카드와 고정 레이어를 권장합니다.

---

## 테마 배포와 업데이트

- 이 폴더는 GitHub 저장소의 `themes` 브랜치입니다. 여기에 커밋하고 올리면, 설치된 프로그램의 **설정 > 프로그램 > 테마 업데이트**로 받을 수 있습니다(프로그램을 다시 설치할 필요 없음).
- 업데이트는 받은 파일로 덮어쓰기만 합니다. 사용자가 직접 만든 테마 폴더와 `default_photo` 같은 로컬 파일은 지워지지 않습니다. 내장 테마를 직접 고쳤다면 덮어써집니다.
- 새 부품이나 엔진 기능이 필요한 테마는 `theme.json`에 `min_app`을 적어 두세요. 구버전 프로그램이 망가진 화면을 받지 않습니다.

