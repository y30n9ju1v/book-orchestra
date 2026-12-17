import Init.Omega

namespace BookProofs.StateTransition

/-- An immutable two-account ledger used in Chapter 1. -/
structure Ledger where
  alice : Nat
  bob : Nat
  deriving DecidableEq, Repr

def total (ledger : Ledger) : Nat :=
  ledger.alice + ledger.bob

/-- Transfer succeeds only when Alice has enough balance. -/
def transfer (amount : Nat) (ledger : Ledger) : Option Ledger :=
  if amount ≤ ledger.alice then
    some {
      alice := ledger.alice - amount
      bob := ledger.bob + amount
    }
  else
    none

/-- A successful pure state transition preserves the total balance. -/
theorem transfer_preserves_total
    {amount : Nat}
    {before after : Ledger}
    (success : transfer amount before = some after) :
    total after = total before := by
  unfold transfer at success
  split at success
  next enough =>
    cases success
    change (before.alice - amount) + (before.bob + amount) =
      before.alice + before.bob
    omega
  next insufficient =>
    contradiction

/-- Failure occurs exactly on the insufficient-balance branch. -/
theorem transfer_failure_means_insufficient
    {amount : Nat}
    {ledger : Ledger}
    (failed : transfer amount ledger = none) :
    ledger.alice < amount := by
  unfold transfer at failed
  split at failed
  next enough => contradiction
  next insufficient => omega

end BookProofs.StateTransition
