# Lean 4 companion: 비동기는 어떻게 합성 가능해졌는가

이 디렉터리는 책의 Python 런타임을 직접 검증했다고 주장하지 않습니다. 책에서
사용한 핵심 추상화를 작은 수학적 모델로 옮기고, 그 모델의 법칙과 안전 불변식을
Lean 4 커널이 검사하도록 만든 기계 검증 companion입니다.

## 현재 증명 범위

| 책의 주제 | Lean 모듈 | 기계 검증한 성질 |
|---|---|---|
| `Result`, Monad, Kleisli | `ResultLaws.lean` | 좌·우 항등, 결합법칙, Kleisli 결합법칙, `mapError` 합성 |
| 불변 상태 전이 | `StateTransition.lean` | 성공한 계좌 이체의 총액 보존, 실패 조건 |
| 유한 Queue와 백프레셔 | `BoundedQueue.lean` | enqueue/dequeue 후 용량 불변식, 가득 찬 큐의 생산 중단 |
| Transactional Outbox | `Outbox.lean` | 원자적 사용자/Outbox 기록, lease 보호, retry→DLQ, terminal state, 공급자 멱등성 |
| 구조적 동시성 | `TaskGroup.lean` | fail-fast 정리 후 실행 중인 자식 부재, scope 종료 조건 |

## 실행

저장소 루트에서 다음 명령을 실행합니다.

```bash
cd formal/fp_backbone_of_async
lake build
```

성공하면 `BookProofs`와 다섯 개 하위 모듈이 모두 `sorry` 없이 컴파일됩니다.

```bash
rg -n '\bsorry\b|\badmit\b' BookProofs.lean BookProofs
```

위 검색은 설명 주석을 제외하고 증명 공백이 없는지 검토할 때 사용할 수 있습니다.

## 증명의 경계

이 프로젝트가 증명하는 것은 **명시된 모델 아래의 정리**입니다. 다음은 별도 작업입니다.

- CPython `asyncio` 구현과 Lean 상태 모델 사이의 refinement 증명
- 운영체제 selector, 실제 DB, SMTP 공급자의 구현 정확성
- 지연 시간, 처리량, p95/p99 같은 경험적 성능 주장
- 공정한 스케줄링이나 외부 서비스의 최종 복구 같은 liveness 가정

따라서 Python 테스트와 Lean 증명은 대체 관계가 아니라 보완 관계입니다. 테스트는
실제 구현 trace가 모델과 대응하는지 확인하고, Lean은 모델이 허용하는 모든 상태에서
안전 속성이 유지되는지 확인합니다.

## 다음 확장 후보

1. crash-after-send-before-mark trace와 lease recovery의 귀납적 도달 가능성
2. Python 예제가 생성한 JSON trace를 Lean 모델의 transition sequence로 검사하는 bridge
3. CPS 변환과 Effect Handler의 관찰적 동등성
