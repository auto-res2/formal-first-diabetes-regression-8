import Spec
import Values
open Spec Values
open Lean Elab Term in
elab "proved% " theoremName:ident : term => do
  let name ← realizeGlobalConstNoOverloadWithInfo theoremName
  if (← collectAxioms name).contains ``sorryAx then throwError "{name} は証明されていない"
  return mkConst name
/-! 各命題の判定。parse_claims.py が生成する。手で編集しない。 -/
axiom R01_axiom : R01 artifact
axiom R02_axiom : R02 artifact verifiedCommit
axiom R05_axiom : R05
axiom R06_axiom : R06 C03.value
axiom R08_axiom : R08 artifact
axiom R09_axiom : R09 artifact downloaded downloadedFileColumnChecksums
axiom R13_axiom : R13 artifact
axiom R14_axiom : R14 artifact loadCall loadedFileChecksum loadedShape loadedColumnChecksums observedFeatureColumns observedTargetColumn
axiom R15_axiom : R15 C04.value
axiom R16_axiom : R16 C04.value
axiom R22_axiom : R22 artifact
axiom R23_axiom : R23 artifact splitCall splitInputColumnChecksums splitInputSampleCount observedTrainIndex observedTestIndex splitSeed splitRandomGenerators splitTrainChecksums splitTestFeatureChecksum splitTestTargetChecksum
axiom R24_axiom : R24 C05.value
axiom R25_axiom : R25 C05.value
axiom R32_axiom : R32
axiom R35_axiom : R35 artifact
axiom R36_axiom : R36 artifact fitCall fitModel fitInputChecksums fitInputIndex fittedModelChecksum
axiom R37_axiom : R37 C06.value
axiom R38_axiom : R38 C06.value
axiom R43_axiom : R43 artifact
axiom R44_axiom : R44 artifact predictCall predictModelChecksum predictInputChecksum predictInputColumnChecksums predictOutputChecksum
axiom R45_axiom : R45 C07.value
axiom R46_axiom : R46 C07.value
axiom R51_axiom : R51 artifact
axiom R52_axiom : R52 artifact metricCall metricPredictionChecksum metricTargetChecksum metricTargetSampleCount metricPredictionSampleCount verifiedTestMse outputTestMse
axiom R53_axiom : R53 C08.value
axiom R54_axiom : R54 C08.value
axiom R60_axiom : R60 artifact
axiom R61_axiom : R61 artifact
axiom R62_axiom : R62 artifact
axiom R63_axiom : R63 artifact
axiom R64_axiom : R64 artifact observedEnvironment configuredParallelism sampledUsage finalMaxMemoryMebibytes
axiom R70_axiom : R70 artifact
axiom R71_axiom : R71 artifact
axiom R72_axiom : R72 artifact observedLanguage observedDependencies observedSetupCommand observedCommand observedEnvironmentVariables
theorem R03_holds : R03 L01.value verifiedCommit := by decide +kernel
theorem R04_holds : R04 declarationChecksumAtExperimentRunCommit declarationChecksumAtVerification := by decide +kernel
theorem R07_holds : R07 C03.value := by native_decide
theorem R10_holds : R10 C03.value downloaded := by decide +kernel
theorem R11_holds : R11 C03.value downloaded := by decide +kernel
theorem R12_holds : R12 C03.value downloaded := by decide +kernel
theorem R17_holds : R17 C04.value loadCall := by decide +kernel
theorem R18_holds : R18 downloaded loadedFileChecksum := by decide +kernel
theorem R19_holds : R19 downloaded loadedShape := by decide +kernel
theorem R20_holds : R20 downloadedFileColumnChecksums loadedColumnChecksums := by decide +kernel
theorem R21_holds : R21 C04.value observedFeatureColumns observedTargetColumn := by decide +kernel
theorem R26_holds : R26 C05.value splitCall := by decide +kernel
theorem R27_holds : R27 loadedColumnChecksums splitInputColumnChecksums := by decide +kernel
theorem R28_holds : R28 splitInputSampleCount observedTrainIndex observedTestIndex := by decide +kernel
theorem R29_holds : R29 observedTrainIndex observedTestIndex := by decide +kernel
theorem R30_holds : R30 splitInputSampleCount observedTrainIndex observedTestIndex := by decide +kernel
theorem R31_holds : R31 C05.value splitInputSampleCount observedTestIndex := by decide +kernel
theorem R33_holds : R33 C05.value splitSeed := by decide +kernel
theorem R34_holds : R34 C05.value splitRandomGenerators := by decide +kernel
theorem R39_holds : R39 C06.value fitCall := by decide +kernel
theorem R40_holds : R40 C06.model fitModel := by decide +kernel
theorem R41_holds : R41 splitTrainChecksums fitInputChecksums := by decide +kernel
theorem R42_holds : R42 fitInputIndex observedTestIndex := by decide +kernel
theorem R47_holds : R47 C07.value predictCall := by decide +kernel
theorem R48_holds : R48 fittedModelChecksum predictModelChecksum := by decide +kernel
theorem R49_holds : R49 splitTestFeatureChecksum predictInputChecksum := by decide +kernel
theorem R50_holds : R50 splitTestTargetChecksum predictInputColumnChecksums := by decide +kernel
theorem R55_holds : R55 C08.value metricCall := by decide +kernel
theorem R56_holds : R56 predictOutputChecksum metricPredictionChecksum := by decide +kernel
theorem R57_holds : R57 splitTestTargetChecksum metricTargetChecksum := by decide +kernel
theorem R58_holds : R58 metricTargetSampleCount metricPredictionSampleCount := by decide +kernel
theorem R59_holds : R59 verifiedTestMse outputTestMse := by decide +kernel
theorem R65_fails : ¬ (R65 C09.value observedEnvironment) := by decide +kernel
theorem R66_holds : R66 C09.value configuredParallelism := by decide +kernel
theorem R67_holds : R67 sampledUsage configuredParallelism := by decide +kernel
theorem R68_holds : R68 sampledUsage finalMaxMemoryMebibytes := by decide +kernel
theorem R69_holds : R69 C09.value finalMaxMemoryMebibytes := by decide +kernel
theorem R73_holds : R73 C10.value observedLanguage observedDependencies := by decide +kernel
theorem R74_holds : R74 C10.value observedSetupCommand observedCommand observedEnvironmentVariables := by decide +kernel
theorem L01_holds : L01 artifact verifiedCommit declarationChecksumAtExperimentRunCommit declarationChecksumAtVerification := ⟨R01_axiom, R02_axiom, R03_holds, R04_holds, R05_axiom⟩
theorem C03_holds : C03 artifact verifiedCommit declarationChecksumAtExperimentRunCommit declarationChecksumAtVerification downloaded downloadedFileColumnChecksums := ⟨L01_holds, R06_axiom, R07_holds, R08_axiom, R09_axiom, R10_holds, R11_holds, R12_holds⟩
theorem C04_holds : C04 artifact verifiedCommit declarationChecksumAtExperimentRunCommit declarationChecksumAtVerification loadCall loadedFileChecksum loadedShape loadedColumnChecksums observedFeatureColumns observedTargetColumn downloadedFileColumnChecksums downloaded := ⟨L01_holds, R13_axiom, R14_axiom, R15_axiom, R16_axiom, R17_holds, R18_holds, R19_holds, R20_holds, R21_holds⟩
theorem C05_holds : C05 artifact verifiedCommit declarationChecksumAtExperimentRunCommit declarationChecksumAtVerification splitCall splitInputColumnChecksums splitInputSampleCount observedTrainIndex observedTestIndex splitSeed splitRandomGenerators splitTrainChecksums splitTestFeatureChecksum splitTestTargetChecksum loadedColumnChecksums := ⟨L01_holds, R22_axiom, R23_axiom, R24_axiom, R25_axiom, R26_holds, R27_holds, R28_holds, R29_holds, R30_holds, R31_holds, R32_axiom, R33_holds, R34_holds⟩
theorem C06_holds : C06 artifact verifiedCommit declarationChecksumAtExperimentRunCommit declarationChecksumAtVerification fitCall fitModel fitInputChecksums fitInputIndex fittedModelChecksum observedTestIndex splitTrainChecksums := ⟨L01_holds, R35_axiom, R36_axiom, R37_axiom, R38_axiom, R39_holds, R40_holds, R41_holds, R42_holds⟩
theorem C07_holds : C07 artifact verifiedCommit declarationChecksumAtExperimentRunCommit declarationChecksumAtVerification predictCall predictModelChecksum predictInputChecksum predictInputColumnChecksums predictOutputChecksum splitTestTargetChecksum fittedModelChecksum splitTestFeatureChecksum := ⟨L01_holds, R43_axiom, R44_axiom, R45_axiom, R46_axiom, R47_holds, R48_holds, R49_holds, R50_holds⟩
theorem C08_holds : C08 artifact verifiedCommit declarationChecksumAtExperimentRunCommit declarationChecksumAtVerification metricCall metricPredictionChecksum metricTargetChecksum metricTargetSampleCount metricPredictionSampleCount verifiedTestMse outputTestMse predictOutputChecksum splitTestTargetChecksum := ⟨L01_holds, R51_axiom, R52_axiom, R53_axiom, R54_axiom, R55_holds, R56_holds, R57_holds, R58_holds, R59_holds⟩
theorem C09_fails : ¬ (C09 artifact verifiedCommit declarationChecksumAtExperimentRunCommit declarationChecksumAtVerification observedEnvironment configuredParallelism sampledUsage finalMaxMemoryMebibytes) := fun h => by first | exact (proved% L01_fails) h.1 | exact (proved% R60_fails) h.2.1 | exact (proved% R61_fails) h.2.2.1 | exact (proved% R62_fails) h.2.2.2.1 | exact (proved% R63_fails) h.2.2.2.2.1 | exact (proved% R64_fails) h.2.2.2.2.2.1 | exact (proved% R65_fails) h.2.2.2.2.2.2.1 | exact (proved% R66_fails) h.2.2.2.2.2.2.2.1 | exact (proved% R67_fails) h.2.2.2.2.2.2.2.2.1 | exact (proved% R68_fails) h.2.2.2.2.2.2.2.2.2.1 | exact (proved% R69_fails) h.2.2.2.2.2.2.2.2.2.2
theorem C10_holds : C10 artifact verifiedCommit declarationChecksumAtExperimentRunCommit declarationChecksumAtVerification observedLanguage observedDependencies observedSetupCommand observedCommand observedEnvironmentVariables := ⟨L01_holds, R70_axiom, R71_axiom, R72_axiom, R73_holds, R74_holds⟩
theorem C01_fails : ¬ (C01 artifact verifiedCommit declarationChecksumAtExperimentRunCommit declarationChecksumAtVerification downloaded downloadedFileColumnChecksums loadCall loadedFileChecksum loadedShape loadedColumnChecksums observedFeatureColumns observedTargetColumn splitCall splitInputColumnChecksums splitInputSampleCount observedTrainIndex observedTestIndex splitSeed splitRandomGenerators splitTrainChecksums splitTestFeatureChecksum splitTestTargetChecksum fitCall fitModel fitInputChecksums fitInputIndex fittedModelChecksum predictCall predictModelChecksum predictInputChecksum predictInputColumnChecksums predictOutputChecksum metricCall metricPredictionChecksum metricTargetChecksum metricTargetSampleCount metricPredictionSampleCount verifiedTestMse outputTestMse observedEnvironment configuredParallelism sampledUsage finalMaxMemoryMebibytes observedLanguage observedDependencies observedSetupCommand observedCommand observedEnvironmentVariables) := fun h => by first | exact (proved% C03_fails) h.1 | exact (proved% C04_fails) h.2.1 | exact (proved% C05_fails) h.2.2.1 | exact (proved% C06_fails) h.2.2.2.1 | exact (proved% C07_fails) h.2.2.2.2.1 | exact (proved% C08_fails) h.2.2.2.2.2.1 | exact (proved% C09_fails) h.2.2.2.2.2.2.1 | exact (proved% C10_fails) h.2.2.2.2.2.2.2.1 | exact absurd h.2.2.2.2.2.2.2.2 (by decide +kernel)
theorem main_claim : ¬ (C01 artifact verifiedCommit declarationChecksumAtExperimentRunCommit declarationChecksumAtVerification downloaded downloadedFileColumnChecksums loadCall loadedFileChecksum loadedShape loadedColumnChecksums observedFeatureColumns observedTargetColumn splitCall splitInputColumnChecksums splitInputSampleCount observedTrainIndex observedTestIndex splitSeed splitRandomGenerators splitTrainChecksums splitTestFeatureChecksum splitTestTargetChecksum fitCall fitModel fitInputChecksums fitInputIndex fittedModelChecksum predictCall predictModelChecksum predictInputChecksum predictInputColumnChecksums predictOutputChecksum metricCall metricPredictionChecksum metricTargetChecksum metricTargetSampleCount metricPredictionSampleCount verifiedTestMse outputTestMse observedEnvironment configuredParallelism sampledUsage finalMaxMemoryMebibytes observedLanguage observedDependencies observedSetupCommand observedCommand observedEnvironmentVariables) := C01_fails
