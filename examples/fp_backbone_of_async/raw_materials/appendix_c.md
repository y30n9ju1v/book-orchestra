# 부록 C. Lean 4로 따라가는 비동기 안전성 증명

이 부록은 본문의 Python 구현을 Lean이 자동으로 검증했다고 주장하지 않는다. 대신 책에서 사용한 핵심 추상화를 작은 수학적 모델로 옮기고, 그 모델의 대수 법칙과 안전 불변식을 Lean 4 커널이 모든 입력에 대해 검사하도록 만든다. 목표는 형식 검증 전문가가 되는 것이 아니라, “테스트를 많이 했다”와 “명시한 모델에서 반례가 없음을 증명했다”의 차이를 직접 읽어 보는 것이다.

## 학습 목표

- Lean에서 명제, 정리, 증명 항이 어떤 관계인지 설명한다.
- `rfl`, `cases`, `simp_all`, `omega`가 각 증명에서 담당하는 역할을 읽는다.
- `Result`의 Monad·Kleisli 법칙을 예제가 아닌 모든 값에 대해 확인한다.
- 불변 상태 전이, bounded Queue, 구조적 동시성, Transactional Outbox의 안전 불변식을 상태 기계로 표현한다.
- Lean 모델과 CPython·DB·SMTP 구현 사이에 필요한 refinement 근거와 환경 가정을 구분한다.

## C.1 무엇을 증명했고 무엇을 증명하지 않았는가

저장소의 `formal/fp_backbone_of_async/`는 Lean 4.11.0에 고정된 독립 `lake` 프로젝트다. `lake build`를 실행하면 다음 다섯 모듈과 총 22개 정리가 `sorry`/`admit` 없이 컴파일된다.

| 책의 주제 | Lean 모듈 | 검증한 성질 |
|---|---|---|
| `Result`·Monad·Kleisli | `ResultLaws` | 좌·우 항등, 결합법칙, Kleisli 법칙, `mapError` 항등·합성 |
| 불변 상태 전이 | `StateTransition` | 성공한 이체의 총액 보존과 실패 시 잔액 부족 조건 |
| 유한 Queue·백프레셔 | `BoundedQueue` | enqueue/dequeue 뒤 용량 상한 유지와 가득 찬 큐의 생산 중단 |
| 구조적 동시성 | `TaskGroup` | 정리 뒤 실행 중인 자식 부재와 scope 종료 조건 |
| Transactional Outbox | `Outbox` | 원자 기록, lease 보호, retry/DLQ 전이, terminal state, 멱등성 |

여기서 “모든 입력”은 Python의 모든 런타임 상태를 뜻하지 않는다. 각 Lean 파일에 선언한 타입이 표현할 수 있는 모든 값을 뜻한다. 따라서 모델에서 빠진 네트워크 분할, 프로세스 crash, DB 격리 수준은 정리의 대상도 아니다. 형식 검증의 첫 단계는 증명 전술이 아니라 **무엇을 모델에 넣었는지 정확히 읽는 일**이다.

## C.2 Lean 코드를 읽기 위한 최소 문법

Lean에서 명제는 `Prop` 타입의 값이고, 정리는 그 명제를 만족하는 증명 항을 만드는 정의다. 다음 예에서 `Safe state`는 “현재 크기가 용량 이하”라는 명제다.

```lean
structure QueueState where
  size : Nat
  capacity : Nat

def Safe (state : QueueState) : Prop :=
  state.size <= state.capacity

theorem initial_queue_is_safe (capacity : Nat) :
    Safe { size := 0, capacity := capacity } := by
  unfold Safe
  omega
```

콜론 왼쪽은 정리 이름과 입력이고, 오른쪽은 증명할 명제다. `:= by` 뒤에는 그 명제를 구성하는 전술이 온다. 이 부록에서 반복해서 만날 도구는 네 가지뿐이다.

- `rfl`: 양쪽을 계산했을 때 정의상 같은 식이면 증명을 끝낸다.
- `cases x`: `x`가 가질 수 있는 생성자를 각각 나누어 검사한다.
- `simp`/`simp_all`: 정의와 가정을 이용해 식을 단순화한다.
- `omega`: 자연수·정수의 선형 산술과 부등식을 결정한다.

`theorem`이 컴파일된다는 것은 Lean 커널이 최종 증명 항의 타입을 다시 검사했다는 뜻이다. 전술은 증명 항을 만드는 편의 도구일 뿐이고, 신뢰의 중심은 작은 커널이다. 반대로 `sorry`는 아직 증명하지 않은 명제를 임시로 받아들이는 탈출구이므로 출판용 companion에서는 허용하지 않는다.

## C.3 `Result`: 실패를 값으로 만들면 법칙을 말할 수 있다

본문 4--5장은 예외로 흩어진 실패 경로를 `Result[E, A]`라는 값으로 모았다. Lean에서는 표준 `Except E A`를 그대로 사용할 수 있다.

```lean
abbrev Result (E A : Type) := Except E A

def mapError (f : E1 -> E2) : Result E1 A -> Result E2 A
  | .ok value => .ok value
  | .error error => .error (f error)

theorem mapError_identity (result : Result E A) :
    mapError id result = result := by
  cases result <;> rfl

theorem mapError_composition
    (f : E1 -> E2) (g : E2 -> E3)
    (result : Result E1 A) :
    mapError g (mapError f result) =
      mapError (fun error => g (f error)) result := by
  cases result <;> rfl
```

`Result`에는 `.ok value`와 `.error error` 두 경우만 있다. `cases result`는 이 둘을 모두 열고, 각 경우에는 양쪽이 같은 생성자로 계산되므로 `rfl`이 끝낸다. 테스트라면 대표값 몇 개를 골라야 하지만, 이 정리는 임의의 타입 `E`, `A`와 그 타입의 모든 `result`를 다룬다.

Monad 법칙도 같은 구조를 가진다.

```lean
theorem bind_left_identity
    (value : A) (next : A -> Result E B) :
    (Except.ok value >>= next) = next value := by
  rfl

theorem bind_right_identity (result : Result E A) :
    (result >>= Except.ok) = result := by
  cases result <;> rfl

theorem bind_associativity
    (result : Result E A)
    (f : A -> Result E B) (g : B -> Result E C) :
    ((result >>= f) >>= g) =
      (result >>= fun value => f value >>= g) := by
  cases result <;> rfl
```

왼쪽 항등은 성공값을 `next`에 넣는 정의 그 자체라 `rfl` 한 줄이면 충분하다. 오른쪽 항등과 결합법칙은 최초 계산이 성공인지 실패인지에 따라 경로가 달라지므로 `cases`가 필요하다. 실패라면 이후 함수는 실행되지 않고 같은 오류가 전파되며, 성공이라면 양쪽이 같은 함수 호출로 축약된다.

이 증명이 말하지 않는 것도 중요하다. 로깅, 시간 측정, 재시도처럼 관찰 가능한 효과가 `f`와 `g` 내부에 숨어 있다면 “같다”의 관찰 기준을 먼저 정해야 한다. 여기서 증명한 등호는 `Except`라는 순수 데이터의 구조적 등호다.

## C.4 불변 상태 전이: 성공한 이체는 총액을 보존한다

불변 객체를 반환하는 순수 함수는 입력과 출력을 명시하므로 상태 불변식을 쓰기 쉽다. 두 계좌의 잔액과 이체를 다음처럼 모델링한다.

```lean
structure Ledger where
  alice : Nat
  bob : Nat

def total (ledger : Ledger) : Nat :=
  ledger.alice + ledger.bob

def transfer (amount : Nat) (ledger : Ledger) : Option Ledger :=
  if amount <= ledger.alice then
    some {
      alice := ledger.alice - amount
      bob := ledger.bob + amount
    }
  else
    none
```

핵심 정리는 “성공 결과가 존재한다면 전후 총액이 같다”이다.

```lean
theorem transfer_preserves_total
    {amount : Nat} {before after : Ledger}
    (success : transfer amount before = some after) :
    total after = total before := by
  unfold transfer at success
  split at success
  next enough =>
    cases success
    change (before.alice - amount) +
      (before.bob + amount) = before.alice + before.bob
    omega
  next insufficient =>
    contradiction
```

증명은 프로그램의 분기 구조를 그대로 따라간다.

1. `unfold transfer`로 함수 정의를 펼친다.
2. `split`으로 잔액이 충분한 분기와 부족한 분기를 나눈다.
3. 성공 분기에서 `cases success`는 `after`가 실제 계산 결과와 같음을 반영한다.
4. 남은 자연수 식은 `omega`가 해결한다.
5. 부족 분기에서는 `transfer = none`인데 가정은 `some after`이므로 모순이다.

자연수 뺄셈은 0 아래로 내려가지 않기 때문에 `amount <= alice`라는 선행 조건이 특히 중요하다. 이 조건 없이 총액 보존을 주장하면 0에서 잘리는 뺄셈 때문에 정리가 거짓이 될 수 있다. 형식화는 구현에서 암묵적으로 기대하던 전제조건을 정리의 입력으로 끌어낸다.

## C.5 유한 Queue: 백프레셔의 안전성과 활성은 다르다

백프레셔의 최소 안전 모델은 현재 크기와 최대 용량만으로 만들 수 있다.

```lean
structure QueueState where
  size : Nat
  capacity : Nat

def Safe (state : QueueState) : Prop :=
  state.size <= state.capacity

def enqueue (state : QueueState) : QueueState :=
  if state.size < state.capacity then
    { state with size := state.size + 1 }
  else
    state

def dequeue (state : QueueState) : QueueState :=
  if 0 < state.size then
    { state with size := state.size - 1 }
  else
    state
```

`enqueue`는 공간이 있을 때만 크기를 늘리고, 가득 차면 상태를 그대로 돌려준다. 이 작은 모델에서 “생산자가 기다린다”는 시간 동작은 생략하고, “가득 찬 상태에서 더 커지지 않는다”는 관찰만 남겼다.

```lean
theorem enqueue_preserves_capacity
    {state : QueueState} (safe : Safe state) :
    Safe (enqueue state) := by
  unfold Safe enqueue at *
  split
  next room =>
    change state.size + 1 <= state.capacity
    omega
  next full =>
    exact safe

theorem full_queue_applies_backpressure
    {state : QueueState}
    (full : state.size = state.capacity) :
    enqueue state = state := by
  unfold enqueue
  split
  next room => omega
  next noRoom => rfl
```

첫 정리는 안전한 상태에서 한 번 enqueue하면 다시 안전한 상태임을 보인다. 이 정리를 반복 적용하면 임의 횟수의 enqueue에도 용량 상한이 유지된다는 귀납 증명으로 확장할 수 있다. 두 번째 정리는 가득 찬 큐에서 생산 전이가 상태를 바꾸지 않음을 보인다.

하지만 소비자가 언젠가 항목을 꺼내고 생산자가 결국 재개된다는 활성(liveness)은 증명하지 않았다. 그러려면 생산자·소비자 스케줄, 시간, 공정성까지 모델에 추가해야 한다. `size <= capacity`는 메모리 폭주를 막는 안전 속성이고, “요청이 언젠가 처리된다”는 별도의 활성 속성이다.

## C.6 구조적 동시성: scope 종료 뒤 실행 중인 자식은 없다

`TaskGroup`의 핵심을 모든 스케줄링 세부사항이 아니라 자식 생명주기 계약으로 축약한다.

```lean
inductive TaskStatus where
  | running
  | succeeded
  | failed
  | cancelled

def Terminal : TaskStatus -> Prop
  | .running => False
  | .succeeded => True
  | .failed => True
  | .cancelled => True

def settle : TaskStatus -> TaskStatus
  | .running => .cancelled
  | status => status

def settleAll (children : List TaskStatus) : List TaskStatus :=
  children.map settle
```

`Terminal`은 실행 중이 아닌 세 상태를 종료 상태로 분류한다. `settle`은 아직 실행 중인 형제를 취소 완료 상태로 바꾸고 이미 끝난 자식은 보존한다.

```lean
theorem settle_is_terminal (status : TaskStatus) :
    Terminal (settle status) := by
  cases status <;> trivial

theorem no_running_child_after_settlement
    (children : List TaskStatus) :
    List.Mem TaskStatus.running (settleAll children) -> False := by
  intro runningMember
  unfold settleAll at runningMember
  exact Exists.elim (List.mem_map.mp runningMember)
    (fun status evidence => by
      have terminal := settle_is_terminal status
      rw [evidence.2] at terminal
      exact terminal)
```

두 번째 증명은 모순법이다. 정리 후 목록에 `running`이 있다고 가정하고, `List.mem_map`으로 그 값을 만든 원래 상태를 찾는다. 그러나 어떤 원래 상태든 `settle` 결과는 `Terminal`이라는 첫 정리와 충돌한다. 따라서 정리된 목록에는 실행 중인 자식이 없다.

여기서 `settle`은 취소 요청을 보낸 순간이 아니라 자식이 취소를 관찰하고 정리가 완료된 순간을 모델링한다. 실제 `asyncio`에서는 취소가 협력적이므로 자식이 다음 중단점까지 실행될 수 있다. 그러므로 Python 쪽에서는 `cancel()` 뒤 태스크를 반드시 await하여 이 모델의 “정리 완료 상태”에 도달해야 한다.

## C.7 Transactional Outbox: 상태 기계로 실패 창을 좁힌다

Outbox는 이 부록에서 가장 현실적인 상태 기계다. 먼저 지속 상태와 retry 예산을 정의한다.

```lean
inductive DeliveryState where
  | pending
  | claimed (leaseUntil : Nat)
  | sent
  | deadLetter

structure OutboxRow where
  state : DeliveryState
  attempts : Nat
  maxRetries : Nat

def claim (now leaseLength : Nat) (row : OutboxRow) : OutboxRow :=
  match row.state with
  | .pending =>
      { row with
        state := .claimed (now + leaseLength)
        attempts := row.attempts + 1 }
  | .claimed leaseUntil =>
      if leaseUntil <= now then
        { row with
          state := .claimed (now + leaseLength)
          attempts := row.attempts + 1 }
      else row
  | .sent => row
  | .deadLetter => row
```

아직 처리하지 않은 행은 claim할 수 있고, 이미 claim한 행은 lease가 만료된 경우에만 되찾는다. `sent`와 `deadLetter`는 claim으로 바뀌지 않는다. 실패와 성공 전이도 claim 상태에서만 허용한다.

```lean
def failDelivery (row : OutboxRow) : OutboxRow :=
  match row.state with
  | .claimed _ =>
      if row.maxRetries <= row.attempts then
        { row with state := .deadLetter }
      else
        { row with state := .pending }
  | _ => row

def markSent (row : OutboxRow) : OutboxRow :=
  match row.state with
  | .claimed _ => { row with state := .sent }
  | _ => row
```

이 가드는 잘못된 호출도 종단 상태를 되살리지 못하게 한다. 모든 worker 동작을 하나의 합 타입으로 묶으면 종단성 정리를 한 문장으로 쓸 수 있다.

```lean
inductive WorkerAction where
  | claim (now leaseLength : Nat)
  | deliveryFailed
  | delivered

def applyAction : WorkerAction -> OutboxRow -> OutboxRow
  | .claim now leaseLength, row => claim now leaseLength row
  | .deliveryFailed, row => failDelivery row
  | .delivered, row => markSent row

theorem sent_is_terminal
    (action : WorkerAction) (row : OutboxRow)
    (sent : row.state = .sent) :
    (applyAction action row).state = .sent := by
  cases action <;> cases row <;>
    simp_all [applyAction, claim, failDelivery, markSent]
```

`action`의 세 경우와 `row`의 상태를 전부 나눈 뒤 정의를 단순화한다. 정리는 어떤 worker action을 잘못 적용해도 `sent`가 다른 상태로 돌아가지 않는다고 말한다. `deadLetter`에도 같은 정리가 있다.

활성 lease 보호는 시간 부등식으로 표현한다.

```lean
theorem unexpired_lease_is_not_stolen
    (now leaseLength leaseUntil : Nat)
    (row : OutboxRow)
    (claimed : row.state = .claimed leaseUntil)
    (active : now < leaseUntil) :
    claim now leaseLength row = row := by
  cases row
  simp_all [claim]
  omega
```

`active` 가정이 있으면 `leaseUntil <= now` 분기는 불가능하다. 따라서 다른 worker가 행을 다시 claim하지 못한다. 이 정리는 시스템 시계가 단조롭게 전진하며 모든 worker가 같은 시간 의미를 사용한다는 모델 바깥의 전제를 필요로 한다.

DB 원자성과 외부 공급자 멱등성은 서로 다른 두 모델로 분리한다.

```lean
inductive TransactionOutcome where
  | rolledBack
  | committed

structure RegistrationRows where
  userStored : Bool
  outboxStored : Bool

def materialize : TransactionOutcome -> RegistrationRows
  | .rolledBack => ⟨false, false⟩
  | .committed => ⟨true, true⟩

def AtomicRegistration (rows : RegistrationRows) : Prop :=
  rows.userStored = true -> rows.outboxStored = true

theorem transaction_writes_user_and_outbox_together
    (outcome : TransactionOutcome) :
    AtomicRegistration (materialize outcome) := by
  cases outcome <;> simp [AtomicRegistration, materialize]
```

이 정리는 관찰 가능한 DB 결과를 “둘 다 없음”과 “둘 다 있음”으로 제한한다. 그러나 실제 데이터베이스가 이 모델을 따른다는 사실은 트랜잭션 경계, 격리 수준, commit 오류 처리에 대한 별도 근거가 필요하다. 공급자 멱등성도 idempotency key를 보존하고 공급자가 그 계약을 구현해야만 현실에서 성립한다. Outbox는 원자적 DB 기록과 적어도 한 번 전달을 조합할 뿐, 외부 세계 전체에 대한 마법 같은 exactly-once를 제공하지 않는다.

## C.8 Python 구현과 Lean 모델 사이의 다리

Lean 정리가 참이어도 Python 구현이 다른 전이를 수행하면 시스템은 안전하지 않다. 두 세계를 연결하려면 다음 세 층을 구분해야 한다.

| 층 | 확인 대상 | 적합한 검증 방법 |
|---|---|---|
| 추상 모델 | 허용된 모든 상태에서 불변식이 유지되는가 | Lean 정리와 귀납 증명 |
| 구현 대응 | Python의 각 연산이 어떤 Lean 전이와 대응하는가 | 단위 테스트, 속성 기반 테스트, trace 검사 |
| 운영 환경 | DB·브로커·SMTP·시계가 가정을 지키는가 | 통합/장애 주입 테스트, 계측, 운영 계약 |

예를 들어 Python `claim_row()`가 반환한 `before`/`after` 상태를 JSON trace로 기록하고, 그 쌍이 Lean의 `claim` 결과와 같은지 검사할 수 있다. 더 강한 refinement 증명은 Python 의미론 자체, 직렬화 규칙, SQL 트랜잭션의 관찰 모델까지 형식화해야 한다. 현재 companion은 그 거대한 작업 대신 경계가 어디인지 숨기지 않는 쪽을 택한다.

안전성과 활성도 분리해야 한다. “두 worker가 활성 lease를 동시에 소유하지 않는다”는 안전 속성은 유한 상태 전이로 다루기 쉽다. “메시지가 언젠가 전달된다”는 활성 속성은 DB와 외부 서비스가 결국 복구되고, worker가 공정하게 스케줄되며, 시간이 전진한다는 환경 가정을 요구한다.

## C.9 빌드, 검증, 확장 연습

저장소 루트에서 다음 명령을 실행한다.

```bash
cd formal/fp_backbone_of_async
lake clean
lake build
rg -n '\bsorry\b|\badmit\b' BookProofs.lean BookProofs
```

`rg`가 아무 결과도 출력하지 않으면 증명 공백이 없다는 뜻이다. `lake build` 성공은 명시된 모델의 정리가 Lean 커널을 통과했다는 뜻이지, CPython `asyncio`, 운영체제, DB, SMTP 공급자나 p95/p99 성능까지 증명했다는 뜻은 아니다.

다음 연습은 본문과 형식 모델을 연결하는 좋은 출발점이다.

1. `dequeue_preserves_capacity` 증명을 읽고, 빈 큐에서 dequeue가 상태를 보존한다는 별도 정리를 작성한다.
2. `OutboxRow`에 영구 실패 원인을 추가하되 `sent_is_terminal`이 계속 성립하도록 모델과 증명을 수정한다.
3. `settleAll`이 이미 종료된 자식의 상태를 보존한다는 정리를 추가한다.
4. Python 예제가 생성한 상태 trace를 Lean 전이열과 대조하는 JSON bridge를 설계한다.

이 부록의 핵심은 Lean 문법 자체가 아니다. 순수한 값, 명시적인 실패, 제한된 상태 전이, 구조화된 수명처럼 함수형 프로그래밍에서 받아들인 설계 원리가 비동기 시스템을 **증명 가능한 모양**으로 바꾼다는 점이다. 합성 가능성은 코드가 짧아지는 성질을 넘어, 각 단계의 계약을 말하고 검사할 수 있게 되는 성질이다.
