import Std

/-!
Local identities for *Tight Space Bounds for Graph Connectivity in
Random-Order Streams*. These results do not formalize the graph
construction, the probabilistic estimates, or the streaming theorems.
-/

namespace GraphCore

def flip : Bool → Bool
  | false => true
  | true => false

def addBit (x y : Bool) : Bool := if x then flip y else y

def parity {ι : Type} (f : ι → Bool) : List ι → Bool
  | [] => false
  | i :: rest => addBit (f i) (parity f rest)

-- Lemma 4. The two bits name the pair and the position within it.
-- The lanes 1,2,3,4 are 00,01,10,11. Row i stores (X_i, Y_{π(i)}).
abbrev Lane := Bool × Bool
abbrev Row := Bool × Bool

def swapPairs (x : Bool) (l : Lane) : Lane := (addBit x l.1, l.2)

def swaps (first second : Bool) (l : Lane) : Lane :=
  (l.1, addBit (if l.1 then second else first) l.2)

-- A^x B^y A^x, with A = (13)(24) and B = (12).
def stage (z : Row) (l : Lane) : Lane :=
  swapPairs z.1 (swaps z.2 false (swapPairs z.1 l))

def walk : List Row → Lane → Lane
  | [], l => l
  | z :: zs, l => walk zs (stage z l)

def yBit (z : Row) : Bool := z.2
def productBit (z : Row) : Bool := z.1 && z.2

private theorem prepend (z : Row) (l : Lane) (p b : Bool) :
    swaps (addBit p b) b (stage z l) =
    swaps (addBit (addBit (yBit z) p) (addBit (productBit z) b))
      (addBit (productBit z) b) l := by
  rcases z with ⟨x, y⟩
  rcases l with ⟨i, j⟩
  cases x <;> cases y <;> cases i <;> cases j <;> cases p <;> cases b <;> rfl

theorem walk_formula (zs : List Row) (l : Lane) :
    walk zs l =
    swaps (addBit (parity yBit zs) (parity productBit zs))
      (parity productBit zs) l := by
  induction zs generalizing l with
  | nil =>
    rcases l with ⟨i, j⟩
    cases i <;> rfl
  | cons z zs ih =>
    rw [walk, ih]
    exact prepend z l (parity yBit zs) (parity productBit zs)

theorem even_lanes (zs : List Row) (l : Lane) (h : parity yBit zs = false) :
    walk zs l = swaps (parity productBit zs) (parity productBit zs) l := by
  rw [walk_formula, h] <;> rfl

-- Lemma 6. Complementing every coordinate exchanges the two parity
-- slices for odd length and leaves the kernel predicate unchanged.
theorem flip_flip (b : Bool) : flip (flip b) = b := by
  cases b <;> rfl

theorem parity_complement {ι : Type} (y : ι → Bool) (xs : List ι) :
    parity (fun i => flip (y i)) xs =
      if xs.length % 2 = 1 then flip (parity y xs) else parity y xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    change addBit (flip (y x)) (parity (fun i => flip (y i)) xs) =
      if (xs.length + 1) % 2 = 1 then flip (addBit (y x) (parity y xs))
      else addBit (y x) (parity y xs)
    rw [ih]
    by_cases h : xs.length % 2 = 1
    · have h' : (xs.length + 1) % 2 ≠ 1 := by omega
      rw [if_pos h, if_neg h']
      cases y x <;> cases parity y xs <;> rfl
    · have h' : (xs.length + 1) % 2 = 1 := by omega
      rw [if_neg h, if_pos h']
      cases y x <;> cases parity y xs <;> rfl

theorem odd_flip {ι : Type} (y : ι → Bool) (xs : List ι)
    (h : xs.length % 2 = 1) :
    parity (fun i => flip (y i)) xs = flip (parity y xs) := by
  rw [parity_complement, if_pos h]

theorem kernel_complement {ι κ : Type} (σ τ : ι → κ) (y : κ → Bool) :
    (∀ i, flip (y (σ i)) = flip (y (τ i))) ↔
    (∀ i, y (σ i) = y (τ i)) := by
  constructor
  · intro h i
    have hi := congrArg flip (h i)
    rw [flip_flip, flip_flip] at hi
    exact hi
  · intro h i
    exact congrArg flip (h i)

-- Lemma 15. The old incoming cuts a,b and the new cuts a',b' have
-- a common offset. For local distances u,v to the next cuts, both
-- outgoing offsets and the equal-length terminal condition agree.
theorem offset_step (a b a' b' u v : Nat)
    (ha : a ≤ b) (ha' : a' ≤ b') (h : b - a = b' - a') :
    (a + u < b + v ↔ a' + u < b' + v) ∧
    (b + v - (a + u) = b' + v - (a' + u)) ∧
    (a + u = b + v ↔ a' + u = b' + v) := by
  omega

-- The pointer after retries is j = b+1+r. The candidates a+u, b+v
-- must lie in [j,j+W) and (a+u,a+u+W] respectively.
def inWindows (a b r u v W : Nat) : Prop :=
  b + 1 + r ≤ a + u ∧ a + u < b + 1 + r + W ∧
  a + u < b + v ∧ b + v ≤ a + u + W

theorem translate_windows (a b a' b' r u v W : Nat)
    (ha : a ≤ b) (ha' : a' ≤ b') (h : b - a = b' - a') :
    inWindows a b r u v W ↔ inWindows a' b' r u v W := by
  unfold inWindows
  omega

#print axioms GraphCore.walk_formula
#print axioms GraphCore.even_lanes
#print axioms GraphCore.flip_flip
#print axioms GraphCore.parity_complement
#print axioms GraphCore.odd_flip
#print axioms GraphCore.kernel_complement
#print axioms GraphCore.offset_step
#print axioms GraphCore.translate_windows

end GraphCore
