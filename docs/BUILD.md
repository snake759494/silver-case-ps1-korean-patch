# 직접 빌드하기

## 준비물
- 원본 디스크 이미지 (README의 해시와 일치), 저장소 폴더에 `Silver Jiken - The Silver (Japan).bin` / `.cue`
- Python 3.12 이상, `pip install pillow numpy scipy fonttools`
- 글꼴: `docs/FONT_CREDITS.md` 참고
- 번역 대본 `work/tr/out/*.json`, `work/tr/fix/*.json`, `work/tr/captions.json` (저장소 미포함)
- 원문 복원 자료 `work/labels`, `work/glyphs.pkl`, `work/order.json`, `work/glba.json`, `work/movies.json` (저장소 미포함)

## 순서
1. 파일 추출: `python tools/dump_all.py` — `work/orig`, `work/files` 생성
2. 빌드: `python tools/build_all.py "Silver Jiken - The Silver (Korean).bin"`
   - 대사 페이지 재구성, 글꼴 생성, 실행 파일·캡션 문자열, 메뉴·PC·이름 입력 그림, 배경 그림 속 일본어(`imgko.py`·`mailrows.py`·`imgedits.py`), 부팅 고지(`disclaimer.py`), 동영상 자막(`movies_ko.py`)을 차례로 처리합니다.
3. xdelta: `xdelta3 -e -f -s 원본.bin 결과.bin 패치.xdelta`

## 검수 도구
- `tools/host.py` — 헤드리스 libretro(mednafen PSX) 호스트. `GAME`·`PORT` 환경 변수
- `tools/emu.py`, `tools/emustart.py`, `tools/seq.py` — 버튼 입력·스크린샷·상태저장
- `tools/cardload.py`, `tools/casego.py` — 메모리 카드 세이브의 해금 값을 고쳐 모든 사건을 열고 자동 진행
- `tools/tim.py`, `tools/timrgb.py`, `tools/sheet.py`, `tools/zoom.py` — 이미지 추출·전수 검사
