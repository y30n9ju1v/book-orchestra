import Init.Omega

namespace BookProofs.Outbox

/-- The durable states discussed by the Transactional Outbox chapter. -/
inductive DeliveryState where
  | pending
  | claimed (leaseUntil : Nat)
  | sent
  | deadLetter
  deriving DecidableEq, Repr

structure OutboxRow where
  state : DeliveryState
  attempts : Nat
  maxRetries : Nat
  deriving DecidableEq, Repr

/-- Claim pending rows and reclaim only expired leases. -/
def claim (now leaseLength : Nat) (row : OutboxRow) : OutboxRow :=
  match row.state with
  | .pending =>
      { row with
        state := .claimed (now + leaseLength)
        attempts := row.attempts + 1 }
  | .claimed leaseUntil =>
      if leaseUntil ≤ now then
        { row with
          state := .claimed (now + leaseLength)
          attempts := row.attempts + 1 }
      else
        row
  | .sent => row
  | .deadLetter => row

def failDelivery (row : OutboxRow) : OutboxRow :=
  match row.state with
  | .claimed _ =>
      if row.maxRetries ≤ row.attempts then
        { row with state := .deadLetter }
      else
        { row with state := .pending }
  | _ => row

def markSent (row : OutboxRow) : OutboxRow :=
  match row.state with
  | .claimed _ => { row with state := .sent }
  | _ => row

inductive WorkerAction where
  | claim (now leaseLength : Nat)
  | deliveryFailed
  | delivered
  deriving DecidableEq, Repr

def applyAction : WorkerAction → OutboxRow → OutboxRow
  | .claim now leaseLength, row => claim now leaseLength row
  | .deliveryFailed, row => failDelivery row
  | .delivered, row => markSent row

theorem sent_is_terminal
    (action : WorkerAction)
    (row : OutboxRow)
    (sent : row.state = .sent) :
    (applyAction action row).state = .sent := by
  cases action <;> cases row <;> simp_all [applyAction, claim, failDelivery, markSent]

theorem dead_letter_is_terminal
    (action : WorkerAction)
    (row : OutboxRow)
    (dead : row.state = .deadLetter) :
    (applyAction action row).state = .deadLetter := by
  cases action <;> cases row <;> simp_all [applyAction, claim, failDelivery, markSent]

theorem unexpired_lease_is_not_stolen
    (now leaseLength leaseUntil : Nat)
    (row : OutboxRow)
    (claimed : row.state = .claimed leaseUntil)
    (active : now < leaseUntil) :
    claim now leaseLength row = row := by
  cases row
  simp_all [claim]
  omega

theorem exhausted_retry_budget_goes_to_dead_letter
    (row : OutboxRow)
    (leaseUntil : Nat)
    (claimed : row.state = .claimed leaseUntil)
    (exhausted : row.maxRetries ≤ row.attempts) :
    (failDelivery row).state = .deadLetter := by
  cases row
  simp_all [failDelivery]

/-- A key-specific abstraction of an external provider's idempotency record. -/
inductive ProviderDelivery where
  | unseen
  | delivered
  deriving DecidableEq, Repr

def deliver : ProviderDelivery → ProviderDelivery
  | .unseen => .delivered
  | .delivered => .delivered

theorem provider_delivery_is_idempotent (state : ProviderDelivery) :
    deliver (deliver state) = deliver state := by
  cases state <;> rfl

/-- Only these two observable database states can result from the atomic commit. -/
inductive TransactionOutcome where
  | rolledBack
  | committed
  deriving DecidableEq, Repr

structure RegistrationRows where
  userStored : Bool
  outboxStored : Bool
  deriving DecidableEq, Repr

def materialize : TransactionOutcome → RegistrationRows
  | .rolledBack => ⟨false, false⟩
  | .committed => ⟨true, true⟩

def AtomicRegistration (rows : RegistrationRows) : Prop :=
  rows.userStored = true → rows.outboxStored = true

/-- The model has no observable "user committed without outbox" state. -/
theorem transaction_writes_user_and_outbox_together
    (outcome : TransactionOutcome) :
    AtomicRegistration (materialize outcome) := by
  cases outcome <;> simp [AtomicRegistration, materialize]

end BookProofs.Outbox
