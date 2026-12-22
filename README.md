# 실버 사건 (PS1) 비공식 한글패치

PS1 일본판 **シルバー事件 (The Silver Case, SLPS-02320)** 비공식 한국어 패치입니다. 이 저장소에는 제작 도구와 기술 문서만 있고, 패치 파일(xdelta)은 [Releases](../../releases)에서 받을 수 있습니다. 게임 원본·일본어 원문·번역 대본은 포함하지 않습니다.

![사건 선택](docs/images/01_menu.png)

## 게임 소개

『실버 사건』은 ASCII가 1999년에 내고 grasshopper manufacture(스다 고이치)가 만든 PS1용 어드벤처 게임입니다. 가상의 도시 「24구」를 무대로, 20년 전 「실버 사건」을 일으킨 전설의 살인자 **카무이 우에하라**가 다시 나타나면서 흉악범죄과 형사들이 사건을 쫓는 **Transmitter** 편과, 르포라이터 **모리시마 토키오**의 시점으로 사건 뒤편을 따라가는 **Placebo** 편이 번갈아 펼쳐집니다. 창 여러 개를 겹쳐 보여 주는 독특한 「필름 윈도」 연출과 하드보일드한 문체가 특징입니다.

## 적용 방법
1. 아래 해시와 일치하는 **원본 `.bin`/`.cue`** (데이터 트랙 1개, MODE2/2352)를 준비합니다. (CHD·PBP·ECM 등으로 변환한 이미지에는 적용할 수 없습니다.)
   - PowerShell: `Get-FileHash -Algorithm MD5 -LiteralPath '.\Silver Jiken - The Silver (Japan).bin'`
2. xdeltaUI 같은 도구로 xdelta를 적용합니다. (Patch = xdelta, Source File = 원본 BIN, Output File = 새 파일명)
   - 명령줄:
     ```
     xdelta3 -d -s "Silver Jiken - The Silver (Japan).bin" SilverJiken_KO_v1.4.xdelta "Silver Jiken - The Silver (Korean).bin"
     ```
3. 원본 `.cue` 를 복사해 이름을 바꾸고 `FILE "..."` 줄을 새 `.bin` 파일명으로 고칩니다.
4. 만들어진 `.cue` 를 DuckStation 등 PS1 에뮬레이터나 ODE 장치에서 실행합니다.

| 항목 | 값 |
| --- | --- |
| 원본 BIN 크기 | 746,409,552 바이트 |
| 원본 BIN MD5 | `567326f593e510d07baa44c2abea8115` |
| 원본 BIN SHA-1 | `a52f73b7c41ee6ac7121868914581413460fceeb` |
| xdelta 크기 | 71,881,993 바이트 |
| xdelta SHA-256 | `cc1b30a0e2c30cb33f616b1fc22d38972d1b3a60022ce8c6f2407bc73c98986b` |
| 결과 BIN MD5 | `37cdb5cd0bd3c80e56f4bda001c8ab95` |
| 결과 BIN SHA-256 | `091e51100dc5eb537076bdda3a8f26d3797c745daf1d842723b46ddcb1b785de` |

## 주의
- 원본에서 만든 **상태저장(세이브 스테이트)** 은 불러오지 마세요. 글꼴과 문자열 배치가 달라 글자가 깨집니다. 메모리 카드 세이브는 그대로 쓸 수 있습니다.
- xdelta는 압축하지 않은 형식이라 파일이 큽니다.

## 한글화 내용
- Transmitter·Placebo 전체 대사, PC 메일·메모 약 1,300페이지(약 2만 줄) 직접 번역
- 메뉴·커맨드(이동/접촉/아이템/저장), 이름 입력, 사건 선택, PC 화면 등 그림 글자
- PC 메일 목록 147줄, 간판·웹 페이지·포스터·신문 콜라주·퍼즐 제목 등 배경 그림 속 일본어 약 200장
- 초상화 이름표, 저장·메모리 카드 안내 문구
- 부팅 고지 화면, 동영상 6편 한글 자막, 타이틀 로고 아래 작은 「실버 사건」 표기
- 그림 글자는 원본 글자의 위치·높이·폭을 픽셀 단위로 재서 그 자리에 맞춰 다시 그렸습니다.
- 글꼴: 나눔스퀘어 네오(대사·메뉴·자막), 서울한강체(명조 계열 그림 글자·고지 화면), 갈무리(아주 작은 글자)

## 그대로 둔 것
- 원래 영문인 그래픽(사건 제목 카드, 날짜·시각 표시, 메뉴 장식 문구 등)
- 지명 캡션·스태프 롤과 일부 메모리 카드 안내는 글꼴 칸이 모자라 영문 표기로 바꿨습니다.
- 음성·음악

## 검증 범위
mednafen PSX 코어에서 부팅 고지, 타이틀, 사건 선택, #0 오프닝부터 세이브 지점, #1 도입부(카무이 보고서·병원 도착까지), #2·#3·#4·#5 도입부, Placebo 1화의 PC·메일과 2화의 바, 5화 도입부를 직접 확인했습니다. 메모리 카드 세이브를 고쳐 모든 사건을 연 뒤 도입부 위주로 확인했으며, 어느 사건도 끝까지 플레이하지는 않았습니다. 문제를 발견하면 Issues에 알려 주세요.

## 스크린샷
| | |
| --- | --- |
| ![고지](docs/images/02_disclaimer.png) | ![사건 카드](docs/images/03_case.png) |
| ![오프닝](docs/images/04_opening.png) | ![차량](docs/images/05_car.png) |
| ![대사](docs/images/06_dialogue.png) | ![대사](docs/images/07_dialogue2.png) |
| ![Placebo](docs/images/08_placebo.png) | ![#5](docs/images/09_lifecut.png) |
| ![#5](docs/images/10_lifecut2.png) | ![동영상 자막](docs/images/11_movie_sub.png) |
| ![이름표](docs/images/12_name.png) | |

## 문서
- [CHANGELOG.md](CHANGELOG.md) — 변경 기록
- [docs/TECHNICAL.md](docs/TECHNICAL.md) — 파일 형식과 한글화 방법
- [docs/BUILD.md](docs/BUILD.md) — 직접 빌드하는 방법
- [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md) — 글꼴
- [RIGHTS.md](RIGHTS.md) — 권리 및 외부 자료
