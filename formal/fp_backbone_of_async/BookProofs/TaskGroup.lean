namespace BookProofs.TaskGroup

/-- An intentionally small model of child-task lifecycle states. -/
inductive TaskStatus where
  | running
  | succeeded
  | failed
  | cancelled
  deriving DecidableEq, Repr

def Terminal : TaskStatus → Prop
  | .running => False
  | .succeeded => True
  | .failed => True
  | .cancelled => True

/-- Fail-fast settlement turns every still-running sibling into `cancelled`. -/
def settle : TaskStatus → TaskStatus
  | .running => .cancelled
  | status => status

def settleAll (children : List TaskStatus) : List TaskStatus :=
  children.map settle

theorem settle_is_terminal (status : TaskStatus) :
    Terminal (settle status) := by
  cases status <;> trivial

/-- After all cancellation requests have been observed, no running child remains. -/
theorem no_running_child_after_settlement (children : List TaskStatus) :
    List.Mem TaskStatus.running (settleAll children) -> False := by
  intro runningMember
  unfold settleAll at runningMember
  exact Exists.elim (List.mem_map.mp runningMember)
    (fun status evidence => by
      have terminal := settle_is_terminal status
      rw [evidence.2] at terminal
      exact terminal)

def CanExitScope (children : List TaskStatus) : Prop :=
  ∀ status ∈ children, Terminal status

/-- The lexical scope cannot satisfy its exit contract while a child is running. -/
theorem scope_exit_implies_no_running
    {children : List TaskStatus}
    (canExit : CanExitScope children) :
    TaskStatus.running ∉ children := by
  intro runningMember
  exact canExit .running runningMember

end BookProofs.TaskGroup
