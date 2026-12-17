# Book Proposal: 비동기 시대의 프로그래머를 위한 함수형 사고 (The FP Backbone of Async)

## Working Title & Subtitle
**비동기 시대의 프로그래머를 위한 함수형 사고**
*파이썬 `asyncio`로 발견하는 순수 함수, Functor, Monad, Result, Applicative, Reactive Stream, 그리고 Effect System*

## Language & Tone Contract
- **Manuscript Language:** Korean (한국어). Every chapter title, heading, prose paragraph, callout box, figure caption, and exercise MUST be written in natural, publication-grade Korean, retaining standard English computer science terms (Functor, Monad, Applicative, Result, Future, Observable, TaskGroup, ContextVars, Backpressure, Continuation, Algebraic Effects 등) exactly where natural for Korean software engineers.
- **Author Voice:** Warm, exploratory, reader-facing ("~합니다" / "~봅시다" conversational yet rigorous Korean engineering prose). Not a dry category-theory lecture or reference manual, but an explorer's field journal written from the perspective of a Python developer discovering why modern async tools share the compositional backbone of functional programming.
- **Code Baseline:** Python 3.12+ (`asyncio`, `TaskGroup`, `ContextVars`, `typing`, `Generic`/`TypeVar`, `pytest-asyncio`, `hypothesis`, `dry-python/returns`), with concise TypeScript and Rust comparisons where they clarify how different languages express values, types, execution timing, and concurrency guarantees.

## Target Audience & Prerequisites
- **Primary Audience:**
  - `async/await`를 기계적으로 사용하고 있지만 내부 원리와 합성 철학이 궁금한 파이썬 개발자
  - 비동기 시스템의 복잡한 상태 관리, 경쟁 조건, 예외 전파에 지친 백엔드·시스템 엔지니어
  - 함수형 프로그래밍을 배우고 싶었지만 난해한 수식 때문에 포기했던 실무 개발자
  - `asyncio.gather`, `TaskGroup`, `ContextVars`, Reactive Stream을 더 깊이 이해하고 안정적인 비동기 아키텍처를 설계하고 싶은 시니어 개발자
- **Prerequisites:** Python 기본 문법(함수, 클래스, 데코레이터), `async/await` 사용 경험, 타입 힌팅 기초(`TypeVar`, `Generic`).

## Core Engineering Thesis
현대 비동기 프로그래밍은 코루틴, 운영체제 I/O 모델, 이벤트 루프, 함수형 언어의 타입과 합성 연구가 서로 영향을 주며 발전했다. 이 책은 범주론을 연역적으로 강의하는 대신, 실제 비동기 코드의 복잡성을 해결하는 과정에서 함수형 추상화를 **발견**하는 여정을 따른다:
- 의존적인 `await` 흐름은 **Monad**의 `flatMap`(Kleisli 합성) 구조와 닮아 있다.
- `asyncio.gather`로 독립적인 작업을 동시에 실행하고 결과를 모으는 방식은 **Applicative Functor**의 철학과 맞닿아 있다.
- Python 3.11+의 `TaskGroup`은 작업의 수명과 실패 전파를 어휘적 범위에 묶는 **구조적 동시성(Structured Concurrency)** 도구다.
- 예상 가능한 도메인 실패를 예외가 아닌 값으로 다루는 **`Result[T, E]`** 타입은 **Algebraic Data Types**와 Railway-Oriented Programming에서 왔다.
- **순수 함수**와 **불변성**은 공유 가변 상태를 제거하여 동시·병렬 프로그램의 추론을 가능하게 한다.

## Proposed Book Structure (4 Parts, 12 Chapters + Appendices A-C)
1. **1부: 기초 — 함수형 사고의 토대**
   - **Chapter 1:** 함수형 사고란 무엇인가 — 시간과 상태 전이, 순수 함수와 참조 투명성, 불변성, 값으로서의 계산.
   - **Chapter 2:** 비동기 프로그래밍이 필요한 이유 — 느린 웹 API 호출, I/O 바운드 vs CPU 바운드, 블로킹과 이벤트 루프, 콜백 지옥에서 비동기를 값(Future/Coroutine)으로 다루기까지.
2. **2부: 핵심 추상화 — 컨텍스트와 합성**
   - **Chapter 3:** Functor — `None` 체크의 반복, `Maybe` 타입, `map` 연산과 Functor 법칙(항등·합성), Python/TypeScript/Rust 비교.
   - **Chapter 4:** Monad — 중첩된 컨텍스트와 `flatten`, `flatMap`으로 의존적 비동기 작업 합성하기, `async/await`와 Monad의 연결, Monad 세 법칙.
   - **Chapter 5:** 에러 처리 — `try-except`의 한계, `Result[T, E]`(`Ok`/`Err`)와 `Either`, Railway-Oriented Programming, 도메인 실패와 인프라 예외의 경계.
   - **Chapter 6:** 동시성과 병렬성 — 순차 실행 vs 동시 실행(의존성 판별), `asyncio.gather`와 Applicative Functor, Python 3.11+ `TaskGroup`과 구조적 동시성, 취소와 자원 수명.
   - **Chapter 7:** Reactive Programming — 시간에 걸친 값들의 스트림, `asyncio.Queue`와 백프레셔(Backpressure), Async Generator, RxPY `Observable`, 시간 기반 연산자(`debounce` 등), Hot vs Cold Observable, 검색 자동완성 실전 예제.
3. **3부: 실전 적용 — 아키텍처와 도구**
   - **Chapter 8:** 실전 패턴 — 클로저와 고차 함수를 활용한 의존성 주입(DI), 명시적 Reader 패턴과 암묵적 `ContextVars` 구분, 함수 합성 기반 미들웨어 패턴.
   - **Chapter 9:** 타입 시스템과 함께하는 함수형 비동기 — `Generic`, `TypeVar`, `Protocol`, `mypy` 정적 분석으로 실행 전 오류 차단하기.
   - **Chapter 10:** 테스팅 — 순수 함수 단위 테스트, `Hypothesis` 기반 속성 기반 테스트(Property-Based Testing)로 Functor/Monad 법칙 검증, `pytest-asyncio`, DI 기반 테스트 가능한 비동기 아키텍처.
   - **Chapter 11:** 성능과 디버깅 — 비동기 코드가 느려지는 근원(이벤트 루프 블로킹 등), 캐싱, `Semaphore` 동시성 제한, 백프레셔와 리소스 제어, 디버깅 전략.
4. **4부: 미래를 향하여 & 부록**
   - **Chapter 12:** `async/await`의 비밀과 Effect System — Continuation 원리, Algebraic Effects와 핸들러, `dry-python/returns`(`IOResult` 등)로 효과를 타입에 드러내기.
   - **Appendix A:** 수학적 표기와 비동기 의미론 — 구조적 동등성 vs 관찰적 동등성, Functor/Applicative/Monad·Kleisli 법칙 정리, 언어별 실행 시점 비교표(Python/JS/Rust), 취소 안전성 체크리스트, 도구 선택표.
   - **Appendix B:** 주요 연습 문제 해답 가이드와 흔한 오답 체크리스트.
   - **Appendix C:** Lean 4로 따라가는 비동기 안전성 증명 — Lean 최소 문법부터 `Result` Monad/Kleisli 법칙, 불변 상태 전이, bounded Queue, TaskGroup 종료 조건, Transactional Outbox 안전 불변식까지 실제 코드와 증명을 단계별로 해설한다. `formal/fp_backbone_of_async/`의 빌드 가능한 프로젝트와 연결하고, Python 구현 자체를 증명했다는 과장을 피하도록 모델·환경 가정·refinement 경계를 명시한다.
