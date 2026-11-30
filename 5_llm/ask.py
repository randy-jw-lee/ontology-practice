"""5층 LLM 연계: Claude 가 온톨로지를 조회해서 답하게 한다.

질문에 필요한 사실을 모델의 기억이 아니라 추론을 마친 온톨로지에서
가져오도록 도구 두 개를 준다.

사용법: uv run python 5_llm/ask.py "채식주의자가 먹을 수 있는 피자는?"
"""

import sys
from pathlib import Path
from typing import Any

import anthropic
import owlready2
from anthropic import beta_tool
from anthropic.lib.tools import BetaFunctionTool
from dotenv import load_dotenv
from owlready2 import get_ontology, sync_reasoner

ROOT = Path(__file__).resolve().parent.parent
PIZZA = "http://www.co-ode.org/ontologies/pizza/pizza.owl#"
JAVA = "/Applications/Protégé.app/Contents/jre/bin/java"

SYSTEM = """\
당신은 피자 가게의 메뉴 안내원입니다.
메뉴에 대한 사실은 반드시 도구로 조회한 결과만 사용합니다.
도구 결과에 없는 피자나 토핑은 메뉴에 없다고 답합니다.
답변 끝에 어떤 분류를 조회했는지 한 줄로 밝힙니다.

조회할 수 있는 피자 분류: {categories}
"""


def toppings_of(pizza: owlready2.ThingClass) -> list[str]:
    """피자 정의의 `hasTopping some X` 에서 X 의 이름을 모은다."""
    return [
        r.value.name
        for r in pizza.is_a
        if isinstance(r, owlready2.Restriction)
        and r.type == owlready2.SOME
        and r.property.name == "hasTopping"
    ]


def build_tools(
    pz: owlready2.Namespace, categories: list[str]
) -> list[BetaFunctionTool[Any]]:
    """추론을 마친 온톨로지를 조회하는 도구를 만든다."""
    named = set(pz.NamedPizza.subclasses())

    @beta_tool
    def list_pizzas(category: str) -> str:
        """분류에 속하는 메뉴 피자 이름을 돌려준다.

        추론기가 토핑 정의를 보고 분류한 결과다.

        Args:
            category: 피자 분류 클래스 이름. 예: VegetarianPizza
        """
        if category not in categories:
            return f"모르는 분류: {category}. 가능한 값: {categories}"
        return ", ".join(
            sorted(c.name for c in pz[category].descendants() & named)
        )

    @beta_tool
    def get_toppings(pizza: str) -> str:
        """메뉴 피자 하나에 들어가는 토핑 이름을 돌려준다.

        Args:
            pizza: 피자 클래스 이름. 예: Margherita
        """
        if pz[pizza] not in named:
            return f"메뉴에 없는 피자: {pizza}"
        return ", ".join(toppings_of(pz[pizza]))

    return [list_pizzas, get_toppings]


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit('사용법: uv run python 5_llm/ask.py "<질문>"')
    load_dotenv(ROOT / ".env")

    owlready2.JAVA_EXE = JAVA
    onto = get_ontology(str(ROOT / "pizza.owl")).load()
    pz = onto.get_namespace(PIZZA)
    with onto:
        sync_reasoner(debug=0)
    categories = sorted(
        c.name for c in pz.Pizza.subclasses() if c is not pz.NamedPizza
    )

    runner = anthropic.Anthropic().beta.messages.tool_runner(
        model="claude-opus-5-5",
        max_tokens=16000,
        system=SYSTEM.format(categories=", ".join(categories)),
        tools=build_tools(pz, categories),
        # 모델이 정책상 거절하면 서버가 대체 모델로 다시 실행한다.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        messages=[{"role": "user", "content": sys.argv[1]}],
    )
    for message in runner:
        for block in message.content:
            if block.type == "tool_use":
                print(f"[온톨로지 조회] {block.name}({block.input})")
            elif block.type == "text":
                print(block.text)
        if message.stop_reason == "refusal":
            sys.exit("모델이 답변을 거절했습니다.")


if __name__ == "__main__":
    main()
