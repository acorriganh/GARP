import GarpFV.Controls00
import GarpFV.Controls01
import GarpFV.Controls02
import GarpFV.Controls03
import GarpFV.Controls04
import GarpFV.Controls05
import GarpFV.Controls06
import GarpFV.Controls07
import GarpFV.Controls08
import GarpFV.Controls09
import GarpFV.Controls10
import GarpFV.Controls11
import GarpFV.Controls12
import GarpFV.Controls13
import GarpFV.Controls14
import GarpFV.Controls15
import GarpFV.Controls16
import GarpFV.Controls17
import GarpFV.Upper126
import GarpFV.WindowBits

namespace GarpFV.IMP002

def masks126 : List (List ℕ) := masks0 ++ (masks1 ++ (masks2 ++ (masks3 ++ (masks4 ++ (masks5 ++ (masks6 ++ (masks7 ++ (masks8 ++ (masks9 ++ (masks10 ++ (masks11 ++ (masks12 ++ (masks13 ++ (masks14 ++ (masks15 ++ (masks16 ++ (masks17)))))))))))))))))

theorem controls126 : ∀ mask ∈ masks126, Control 126 pool126 mask := by
  intro mask h
  simp only [masks126, List.mem_append] at h
  rcases h with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h
  · exact controls0 mask h
  · exact controls1 mask h
  · exact controls2 mask h
  · exact controls3 mask h
  · exact controls4 mask h
  · exact controls5 mask h
  · exact controls6 mask h
  · exact controls7 mask h
  · exact controls8 mask h
  · exact controls9 mask h
  · exact controls10 mask h
  · exact controls11 mask h
  · exact controls12 mask h
  · exact controls13 mask h
  · exact controls14 mask h
  · exact controls15 mask h
  · exact controls16 mask h
  · exact controls17 mask h

def support126 : ℕ → ℕ
  | 32 => 348449143727040986586495598010130648530942
  | 62 => 348449143727040986586495598010130648530941
  | 74 => 348449143727040986586495598010130648530939
  | 122 => 348449143727040986586495598010130648530935
  | 24 => 113956158776210018658774164857504128204255
  | 25 => 113956158776209999315961047645735456503263
  | 33 => 234479804472058463696376189547727113770767
  | 48 => 125185848002008388059132789104022555062191
  | 49 => 125185848002008388059132789104022555044527
  | 54 => 294965957345990006821830473020431310047
  | 55 => 294965957345990006821830473003251440863
  | 63 => 346406764132188505160347004349955719561215
  | 75 => 174221788762176840307319641149667991846879
  | 84 => 347273691709548537646550974227899186891887
  | 85 => 90648897631420398377300372842087154388335
  | 90 => 261013731261938971326292215357851263234559
  | 91 => 84768743848031992233611568020743975072767
  | 92 => 84810621019963435864904709970622693503999
  | 93 => 63036495479874509108814501923074332144255
  | 114 => 267436185335206401937129347429549243033407
  | 115 => 289214257182912943006158024812207781373887
  | 116 => 283791007041081668333034194794471030149055
  | 117 => 241962854777643345411802672086722622128127
  | 118 => 241621762412412156357927134261772454050559
  | 119 => 219859641624856675136627244544790478830207
  | 120 => 154823191081495074956719525398090599496703
  | 121 => 345726178603598449948247901238063961866207
  | _ => 0

set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem support126_correct :
    ∀ x ∈ pool126, support126 x = encodeMask (fun mask => decide (x ∉ mask)) masks126 := by
  decide +kernel

set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem all_masks_cover :
    fastCover support126 (encodeMask (fun _ => true) masks126) 9 pool126 = true := by
  have active : encodeMask (fun _ => true) masks126 = 348449143727040986586495598010130648530943 := by decide +kernel
  rw [active]
  decide +kernel

set_option maxRecDepth 10000 in
theorem smaller_window_systems_feasible (W : Finset ℕ)
    (hSub : W ⊆ interiorStarts 126 4) (hCard : W.card < 10) :
    ∃ s, admissible 126 4 (primes 126) W s := by
  refine cover_all_windows_bits 126 pool126 masks126 support126 W hSub (by omega) ?_
    support126_correct all_masks_cover controls126
  decide +kernel

theorem globally_minimal_ten_windows : claimedGlobalMinimum := by
  exact ⟨by decide +kernel, by decide +kernel, ten_windows_infeasible, smaller_window_systems_feasible⟩

end GarpFV.IMP002
