# 포켓카운터

상대 포켓몬 이름을 검색하면, 그 포켓몬에게 강한 포켓몬과 이유를 알려 주는 웹사이트입니다.
포켓몬 챔피언스 싱글 배틀(시즌 M-9, 레귤레이션 M-D)의 288마리를 담았습니다.

만든 사람: 배규현

## 주요 기능

- **카운터 찾기**: 교체로 받아내고 반격하는 하드 카운터, 받아내는 일반 카운터, 1대1에 강한 대면 카운터, 특성 덕분에 유리한 특성 카운터를 나눠 보여 줍니다. 타일을 누르면 받는 배율, 반격 기술, 스피드 비교, 조심할 점이 나옵니다.
- **선출 도우미**: 양쪽 파티를 6마리씩 넣으면 나올 수 있는 대결 400가지를 비교해 내보낼 3마리와 첫 턴 플레이를 추천합니다. AI가 아니라 미리 계산해 둔 1대1 모의전 결과를 씁니다.
- **AI 로토무**: 사이트 자료를 근거로 답하는 상담 창입니다. 포켓몬 배틀과 사이트에 관한 질문에만 답합니다.
- **발표 사이트**: `talk.html`. 방향키로 넘기는 웹 발표자료입니다.

## 실행

파이썬만 있으면 됩니다(추가 설치 없음).

```
python -X utf8 server.py
```

`http://127.0.0.1:8765` 를 열면 됩니다. 로토무를 쓰려면 `.env` 파일에 `GEMINI_API_KEY=...`를 적습니다. 키가 없거나 한도를 넘으면 이 컴퓨터에 설치된 Claude Code로 대신 답합니다.

## 구조

- 화면: `index.html`, `party.html`, `talk.html`, `chat.js`, `tech.js` (라이브러리 없는 HTML·CSS·JavaScript)
- 자료: `data.json`, `cards/`, `extra.json`, `setup.json`, `match.bin`, `tech.json`, `tech.bin`
- 로토무: 내 컴퓨터에서는 `server.py`, 배포 사이트에서는 `api/chat.py`(제미나이만 사용)
- 자료 만들기: `mkdef.py → mksrc.py → extra.py → gen2.py → match.py → tech.py → abil.py`. 처음 두 단계에 필요한 원본 자료는 저장소에 넣지 않았습니다.

## 알아 둘 점

- 추천은 채용률과 계산으로 만든 참고용입니다. 실제 승률이 오르는지는 확인하지 않았습니다.
- 모의전은 가장 많이 쓰는 육성을 가정하고, 급소·빗나감·랭크업은 넣지 않았습니다.
- 로토무에게 보낸 글은 답을 만들기 위해 구글 제미나이로 전송됩니다. 개인정보는 적지 마세요.

## 출처

- 채용률·기록: [배틀 데이터베이스 챔피언스](https://champs.pokedb.tokyo/pokemon/list?season=9&rule=0) (2026-12-23)
- 이름·종족값·도감 이미지: [PokeAPI](https://github.com/PokeAPI/pokeapi)
- 챔피언스 기술 수치: [Serebii](https://serebii.net/pokemonchampions/updatedattacks.shtml)
- 공략 출처는 사이트의 각 카드에 링크로 적었습니다.

수업 발표용으로 만든 비공식·비영리 팬 사이트입니다. 포켓몬과 포켓몬 챔피언스의 이름과 이미지 저작권은 Nintendo, Creatures, GAME FREAK, The Pokémon Company에 있습니다.
