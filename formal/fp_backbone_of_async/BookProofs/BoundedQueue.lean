import Init.Omega

namespace BookProofs.BoundedQueue

/-- A small state model of a bounded asynchronous queue. -/
structure QueueState where
  size : Nat
  capacity : Nat
  deriving DecidableEq, Repr

def Safe (state : QueueState) : Prop :=
  state.size ≤ state.capacity

/-- Enqueue increases the size only while capacity remains. -/
def enqueue (state : QueueState) : QueueState :=
  if state.size < state.capacity then
    { state with size := state.size + 1 }
  else
    state

/-- Dequeue never makes the natural-number size negative. -/
def dequeue (state : QueueState) : QueueState :=
  if 0 < state.size then
    { state with size := state.size - 1 }
  else
    state

theorem enqueue_preserves_capacity
    {state : QueueState}
    (safe : Safe state) :
    Safe (enqueue state) := by
  unfold Safe enqueue at *
  split
  next room =>
    change state.size + 1 ≤ state.capacity
    omega
  next full =>
    exact safe

theorem dequeue_preserves_capacity
    {state : QueueState}
    (safe : Safe state) :
    Safe (dequeue state) := by
  unfold Safe dequeue at *
  split
  next nonempty =>
    change state.size - 1 ≤ state.capacity
    omega
  next empty =>
    exact safe

theorem full_queue_applies_backpressure
    {state : QueueState}
    (full : state.size = state.capacity) :
    enqueue state = state := by
  unfold enqueue
  split
  next room => omega
  next noRoom => rfl

end BookProofs.BoundedQueue
