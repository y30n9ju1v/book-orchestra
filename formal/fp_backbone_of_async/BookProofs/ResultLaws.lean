namespace BookProofs.ResultLaws

universe u v w x

/-- The book's `Result[E, A]`, represented by Lean's `Except E A`. -/
abbrev Result (ε : Type u) (α : Type v) := Except ε α

/-- Change only the error channel and preserve successful values. -/
def mapError (f : ε₁ → ε₂) : Result ε₁ α → Result ε₂ α
  | .ok value => .ok value
  | .error error => .error (f error)

theorem mapError_identity (result : Result ε α) :
    mapError id result = result := by
  cases result <;> rfl

theorem mapError_composition
    (f : ε₁ → ε₂)
    (g : ε₂ → ε₃)
    (result : Result ε₁ α) :
    mapError g (mapError f result) = mapError (g ∘ f) result := by
  cases result <;> rfl

/-- Monad left identity: `pure a >>= f` is exactly `f a`. -/
theorem bind_left_identity
    (value : α)
    (next : α → Result ε β) :
    (Except.ok value >>= next) = next value := by
  rfl

/-- Monad right identity: binding with `pure` changes nothing. -/
theorem bind_right_identity (result : Result ε α) :
    (result >>= Except.ok) = result := by
  cases result <;> rfl

/-- Monad associativity for success and error paths. -/
theorem bind_associativity
    (result : Result ε α)
    (f : α → Result ε β)
    (g : β → Result ε γ) :
    ((result >>= f) >>= g) =
      (result >>= fun value => f value >>= g) := by
  cases result <;> rfl

/-- Kleisli composition for functions that return `Result`. -/
def kleisli
    (f : α → Result ε β)
    (g : β → Result ε γ) :
    α → Result ε γ :=
  fun value => f value >>= g

theorem kleisli_left_identity
    (f : α → Result ε β)
    (value : α) :
    kleisli Except.ok f value = f value := by
  rfl

theorem kleisli_right_identity
    (f : α → Result ε β)
    (value : α) :
    kleisli f Except.ok value = f value := by
  unfold kleisli
  cases f value <;> rfl

theorem kleisli_associativity
    (f : α → Result ε β)
    (g : β → Result ε γ)
    (h : γ → Result ε δ)
    (value : α) :
    kleisli (kleisli f g) h value =
      kleisli f (kleisli g h) value := by
  unfold kleisli
  cases f value <;> rfl

end BookProofs.ResultLaws
