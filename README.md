# ontology-practice

Pizza 온톨로지 하나로 온톨로지 생태계의 층을 차례로 실습하는 예제입니다.

| 디렉터리 | 층 | 실행 명령 |
|---|---|---|
| `1_language` | 표준 언어: OWL 파일을 Turtle 로 바꿔 트리플 읽기 | `uv run python 1_language/to_turtle.py` |
| `2_sparql` | 저장과 질의: SPARQL 로 적힌 트리플 조회 | `uv run python 2_sparql/query.py` |
| `3_reasoner` | 추론기: HermiT 으로 분류와 모순 찾기 | `uv run python 3_reasoner/classify.py` |
| `4_app` | 활용: 토핑으로 피자 찾기 | `uv run python 4_app/find_pizza.py MushroomTopping` |
| `5_llm` | LLM 연계: Claude 가 온톨로지를 조회해 답하기 | `uv run python 5_llm/ask.py "채식 피자는?"` |

## 준비

- uv 를 설치합니다.
- 3번부터는 Java 가 필요합니다.
  예제는 macOS 의 `/Applications/Protégé.app/Contents/jre/bin/java` 를 씁니다.
  다른 Java 를 쓰려면 각 파일의 `JAVA` 값을 바꿉니다.
- 5번은 `.env.example` 을 `.env` 로 복사하고 `ANTHROPIC_API_KEY` 를 채웁니다.

## 출처

`pizza.owl` 은 Stanford Protégé 팀이 배포하는 Pizza 온톨로지입니다.
https://protege.stanford.edu/ontologies/pizza/pizza.owl 에서 받았고 라이선스는 CC BY 3.0 입니다.
