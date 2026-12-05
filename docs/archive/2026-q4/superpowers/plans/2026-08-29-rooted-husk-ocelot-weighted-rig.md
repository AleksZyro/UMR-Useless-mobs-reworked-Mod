# Rooted Husk and Living Ocelot Weighted Rig Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rooted Husk und Living Ocelot erhalten echte, voneinander unabhängige Bone-Ketten, natürliche Lauf- und Angriffsanimationen sowie einen korrekt an der rechten Hand befestigten Gegenstand, ohne Oberfläche, UVs oder Texturen der freigegebenen Tripo-Modelle zu verändern.

**Architecture:** Ein deterministischer Python-Exporter erzeugt aus den aktiven GLB-Quellen ein gewichtetes `UMSKIN1`-Laufzeitmesh, einen Prüfbericht und eine Blockbench-QA-Datei. Eine neue fokussierte Java-Laufzeitkomponente lädt das gewichtete Mesh und verwendet pro Frame vorberechnete Bone-Matrizen; Husk- und Ozelot-Pose, Ohrbewegung, Pfotenkontakt und Angriffsstatus bleiben getrennte Verantwortlichkeiten. Die bisherigen `.mesh`-Ressourcen bleiben erhalten, bis automatische Verträge, Blockbench-Prüfung und der echte Clienttest bestanden sind.

**Tech Stack:** Minecraft Forge 1.20.1, Java 17, Python 3.9, NumPy, Pillow, pytest, UMR Exact-Mesh-Renderer, Blockbench Free Model, Gradle.

**Ausführung:** Gemäss Benutzerwunsch ausschliesslich inline in diesem Chat, ohne Subagenten.

---

## Dateistruktur

- `tools/mob_tripo/weighted_runtime.py`: Bone-Spezifikationen, Pivot-Ermittlung, Gewichte, `UMSKIN1`-Export und QA-Bericht.
- `tools/mob_tripo/weighted_runtime_to_bbmodel.py`: Blockbench-Prüfdatei aus genau demselben Skeleton- und Gewichtsdatensatz.
- `tools/mob_tripo/tests/test_weighted_runtime.py`: Export-, Gewichts-, Naht-, Achsen- und Reproduzierbarkeitsverträge.
- `src/main/java/com/Momik/usless_mobs/client/ExactWeightedMobMesh.java`: Validierter `UMSKIN1`-Loader und allokationsfreies lineares Skinning.
- `src/main/java/com/Momik/usless_mobs/client/ExactWeightedRigPose.java`: Bone-Hierarchie, lokale Posen und vorberechnete Weltmatrizen für Husk und Ozelot.
- `src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java`: Auswahl des gewichteten Pfads nur für `ROOTED_HUSK` und `OCELOT`.
- `src/main/java/com/Momik/usless_mobs/client/ExactHeldItemLayer.java`: Axt-/Gegenstandsanker aus derselben rechten Handmatrix.
- `src/main/java/com/Momik/usless_mobs/entity/LivingOcelotEntity.java`: synchronisierter Biss-/Sprung-/Kratzstatus und kontaktgenauer Schaden.
- `tools/tests/test_weighted_rig_integration.py`: Java-Integration, LOD, Angriffsstatus und Held-Item-Verträge.
- `Modelle/Exports/{rooted_husk_v1,ocelot_v1}/blockbench/* Weighted Rig QA.bbmodel`: visuelle Blockbench-Prüfmodelle.
- `src/main/resources/assets/usless_mobs/meshes/entity/custom3d/weighted/{rooted_husk,ocelot}.skinmesh`: freigegebene Laufzeitressourcen.

### Task 1: Skeleton-Vertrag und Quelltreue testgetrieben festschreiben

**Files:**
- Create: `tools/mob_tripo/tests/test_weighted_runtime.py`
- Create: `tools/mob_tripo/weighted_runtime.py`

- [ ] **Step 1: Fehlende Skeleton-Spezifikationen testen**

```python
from tools.mob_tripo.weighted_runtime import RIG_SPECS


def test_rooted_husk_has_independent_limbs_hands_head_and_axe_anchor():
    names = tuple(b.name for b in RIG_SPECS["rooted_husk"].bones)
    assert names == (
        "root", "pelvis", "spine_lower", "chest", "neck", "head",
        "upper_arm_left", "lower_arm_left", "hand_left",
        "upper_arm_right", "lower_arm_right", "hand_right", "axe_anchor",
        "thigh_left", "shin_left", "foot_left",
        "thigh_right", "shin_right", "foot_right",
    )


def test_ocelot_has_four_independent_leg_chains_and_two_ears():
    names = tuple(b.name for b in RIG_SPECS["ocelot"].bones)
    assert names == (
        "root", "pelvis", "spine_mid", "chest", "neck", "head", "jaw",
        "ear_left", "ear_right",
        "front_upper_left", "front_lower_left", "front_paw_left",
        "front_upper_right", "front_lower_right", "front_paw_right",
        "hind_thigh_left", "hind_shin_left", "hind_paw_left",
        "hind_thigh_right", "hind_shin_right", "hind_paw_right",
        "tail_base", "tail_mid", "tail_tip",
    )
```

- [ ] **Step 2: Tests rot ausführen**

Run: `python -m pytest tools/mob_tripo/tests/test_weighted_runtime.py -q`

Expected: Importfehler für `tools.mob_tripo.weighted_runtime`.

- [ ] **Step 3: Unveränderliche Rig-Datentypen und Hierarchien anlegen**

```python
@dataclass(frozen=True)
class BoneSpec:
    name: str
    parent: str | None
    pivot: tuple[float, float, float]


@dataclass(frozen=True)
class RigSpec:
    source: Path
    front_axis: str
    fit_axis: int
    fit_span: float
    bones: tuple[BoneSpec, ...]


RIG_SPECS = {
    "rooted_husk": RigSpec(
        Path("Modelle/Exports/rooted_husk_v1/tripo_export/rooted_husk_tripo_retopo50k_textured_4k_20260821.glb"),
        "-Z", 1, 31.2, ROOTED_HUSK_BONES,
    ),
    "ocelot": RigSpec(
        Path("Modelle/Exports/ocelot_v1/source/ocelot_runtime_optimized_4k.glb"),
        "-Z", 2, 23.2, OCELOT_BONES,
    ),
}
```

Die vollständigen `ROOTED_HUSK_BONES` und `OCELOT_BONES` werden in exakt der Reihenfolge der Tests definiert. Jeder Parent muss vor seinem Kind stehen; `axe_anchor` besitzt keine Vertices.

- [ ] **Step 4: Skeleton-Tests grün ausführen**

Run: `python -m pytest tools/mob_tripo/tests/test_weighted_runtime.py -q`

Expected: `2 passed`.

- [ ] **Step 5: Commit erstellen**

```powershell
git add tools/mob_tripo/weighted_runtime.py tools/mob_tripo/tests/test_weighted_runtime.py
git commit -m "feat: define weighted husk and ocelot skeletons"
```

### Task 2: Deterministische Vertexgewichte und harte Seitenisolation erzeugen

**Files:**
- Modify: `tools/mob_tripo/weighted_runtime.py`
- Modify: `tools/mob_tripo/tests/test_weighted_runtime.py`

- [ ] **Step 1: Gewichtsverträge ergänzen**

```python
def test_every_vertex_has_normalized_finite_weights():
    rig = build_weighted_rig("ocelot")
    assert rig.weights.shape == (len(rig.positions), 4)
    assert rig.bone_indices.shape == (len(rig.positions), 4)
    assert np.isfinite(rig.weights).all()
    assert (rig.weights >= 0.0).all()
    np.testing.assert_allclose(rig.weights.sum(axis=1), 1.0, atol=1e-6)


def test_ocelot_limbs_ears_and_paws_do_not_cross_ownership():
    rig = build_weighted_rig("ocelot")
    assert_disjoint(rig, "ear_left", "ear_right")
    assert_disjoint(rig, "front_upper_left", "front_upper_right")
    assert_disjoint(rig, "hind_thigh_left", "hind_thigh_right")
    assert_single_owner(rig, "front_paw_left")
    assert_single_owner(rig, "front_paw_right")
    assert_single_owner(rig, "hind_paw_left")
    assert_single_owner(rig, "hind_paw_right")


def test_husk_limbs_hands_and_head_do_not_cross_ownership():
    rig = build_weighted_rig("rooted_husk")
    assert_disjoint(rig, "upper_arm_left", "upper_arm_right")
    assert_disjoint(rig, "thigh_left", "thigh_right")
    assert_single_owner(rig, "hand_left")
    assert_single_owner(rig, "hand_right")
    assert_no_influence(rig, "head", "chest")
```

- [ ] **Step 2: Tests rot ausführen**

Run: `python -m pytest tools/mob_tripo/tests/test_weighted_runtime.py -q`

Expected: Fehler, weil `build_weighted_rig` und die Prüfhelfer fehlen.

- [ ] **Step 3: Anatomische Hüllen und Gewichtung implementieren**

```python
def smoothstep(edge0: float, edge1: float, value: np.ndarray) -> np.ndarray:
    t = np.clip((value - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def normalize_top_four(raw: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    order = np.argsort(raw, axis=1)[:, -4:][:, ::-1]
    weights = np.take_along_axis(raw, order, axis=1)
    weights /= weights.sum(axis=1, keepdims=True)
    return order.astype(np.uint8), weights.astype(np.float32)
```

`build_weighted_rig(name)` lädt Positionen, Dreiecke, UVs und Textur über die bestehenden GLB-Helfer aus `exact_runtime.py`. Anatomische Hüllen verwenden normierte Modellkoordinaten. Vor der Normalisierung werden alle Einflüsse der falschen X-Seite auf `0.0` gesetzt. Pfoten, Hände, Ohren, Kiefer und Axt-Anker erhalten harte Besitzer; nur Hals, Schulter, Ellbogen, Hüfte, Knie, Fussgelenk, Wirbelsäule und Schwanzbasis dürfen weich überblenden.

- [ ] **Step 4: Lagegleiche Vertices auf identische Gewichte vereinigen**

```python
def weld_weight_vectors(positions: np.ndarray, weights: np.ndarray, indices: np.ndarray) -> None:
    groups: dict[tuple[int, int, int], list[int]] = defaultdict(list)
    for vertex, point in enumerate(np.rint(positions * 1_000_000).astype(np.int64)):
        groups[tuple(point)].append(vertex)
    for members in groups.values():
        canonical = min(members)
        weights[members] = weights[canonical]
        indices[members] = indices[canonical]
```

- [ ] **Step 5: Gewichtstests grün ausführen**

Run: `python -m pytest tools/mob_tripo/tests/test_weighted_runtime.py -q`

Expected: alle Skeleton- und Gewichtsverträge PASS.

- [ ] **Step 6: Commit erstellen**

```powershell
git add tools/mob_tripo/weighted_runtime.py tools/mob_tripo/tests/test_weighted_runtime.py
git commit -m "feat: generate isolated weighted mob limbs"
```

### Task 3: `UMSKIN1`, QA-Bericht und Blockbench-Prüfdatei exportieren

**Files:**
- Modify: `tools/mob_tripo/weighted_runtime.py`
- Create: `tools/mob_tripo/weighted_runtime_to_bbmodel.py`
- Modify: `tools/mob_tripo/tests/test_weighted_runtime.py`

- [ ] **Step 1: Binärformat- und Reproduzierbarkeitstest schreiben**

```python
def test_umskin1_round_trip_is_deterministic(tmp_path):
    rig = build_weighted_rig("ocelot")
    first = encode_umskin1(rig)
    second = encode_umskin1(build_weighted_rig("ocelot"))
    assert first == second
    assert first.startswith(b"UMSKIN1\0")
    decoded = decode_umskin1(first)
    assert decoded.triangles.shape == rig.triangles.shape
    np.testing.assert_array_equal(decoded.bone_indices, rig.bone_indices)
    np.testing.assert_allclose(decoded.weights, rig.weights, atol=1e-6)


def test_export_preserves_source_surface_and_uvs():
    rig = build_weighted_rig("rooted_husk")
    assert rig.output_triangles == rig.source_triangles == 95854
    assert sha256(rig.uvs.tobytes()) == rig.report["uv_sha256"]
    assert rig.report["discarded_triangles"] == 0
```

- [ ] **Step 2: Tests rot ausführen**

Run: `python -m pytest tools/mob_tripo/tests/test_weighted_runtime.py -q`

Expected: Fehler für fehlende Encoder-/Decoder-Funktionen.

- [ ] **Step 3: Exaktes `UMSKIN1`-Layout implementieren**

```text
8 bytes magic "UMSKIN1\0"
u16 bone_count
for each bone: u16 name_length, UTF-8 name, i16 parent_index, f32 pivot_x/y/z
u32 vertex_count
for each vertex: f32 x/y/z/u/v, 4 × u8 bone_index, 4 × f32 weight
u32 triangle_count
for each triangle: 3 × u32 vertex_index
```

Alle Ganzzahlen und Floats werden little-endian geschrieben. Der Decoder weist unbekannte Parent-Indizes, mehr als 64 Bones, nicht endliche Werte, Gewichtsummen ausserhalb `1.0 ± 0.0001`, ungültige Vertexindizes und nachlaufende Bytes zurück.

- [ ] **Step 4: QA-Bericht und Blockbench-Datei aus demselben Rig erzeugen**

`weighted_runtime_to_bbmodel.py` schreibt ein Free-Model mit einem unveränderten Mesh-Element für die Oberfläche, einer Outliner-Hierarchie für alle Bones und farbigen, nicht exportierten Gelenkmarkern. `meta.umr_weighted_rig` enthält Quellhash, Skeletonhash, Gewichthash, Dreiecksanzahl und Texturhash. Die Datei dient der Bone-/Pivot-Prüfung; die Laufzeit verwendet ausschliesslich `UMSKIN1`.

- [ ] **Step 5: Exporttests grün ausführen**

Run: `python -m pytest tools/mob_tripo/tests/test_weighted_runtime.py -q`

Expected: alle Tests PASS; zwei identische Läufe liefern bytegleiche Dateien.

- [ ] **Step 6: Commit erstellen**

```powershell
git add tools/mob_tripo/weighted_runtime.py tools/mob_tripo/weighted_runtime_to_bbmodel.py tools/mob_tripo/tests/test_weighted_runtime.py
git commit -m "feat: export deterministic weighted mob rigs"
```

### Task 4: Gewichtetes Mesh sicher und allokationsfrei laden

**Files:**
- Create: `src/main/java/com/Momik/usless_mobs/client/ExactWeightedMobMesh.java`
- Create: `tools/tests/test_weighted_rig_integration.py`

- [ ] **Step 1: Java-Laufzeitvertrag schreiben**

```python
def test_weighted_loader_validates_format_and_has_no_inner_loop_allocations():
    source = JAVA_ROOT.joinpath("ExactWeightedMobMesh.java").read_text()
    assert "new byte[]{'U', 'M', 'S', 'K', 'I', 'N', '1', 0}" in source
    assert "MAX_INFLUENCES = 4" in source
    assert "Math.abs(weightSum - 1.0F) > 0.0001F" in source
    render_loop = source[source.index("for (int triangle = 0;"):]
    assert "new Vector" not in render_loop
    assert "new Matrix" not in render_loop
```

- [ ] **Step 2: Test rot ausführen**

Run: `python -m pytest tools/tests/test_weighted_rig_integration.py -q`

Expected: Datei `ExactWeightedMobMesh.java` fehlt.

- [ ] **Step 3: Loader und flache Laufzeitdaten implementieren**

```java
final class ExactWeightedMobMesh {
    private static final byte[] MAGIC = new byte[]{'U', 'M', 'S', 'K', 'I', 'N', '1', 0};
    private static final int MAX_BONES = 64;
    private static final int MAX_INFLUENCES = 4;
    private final float[] vertices;
    private final byte[] boneIndices;
    private final float[] weights;
    private final int[] triangles;
    private final Bone[] bones;
    private final RenderScratch scratch = new RenderScratch();
}
```

`load(ResourceManager, mobName, expectedBones)` prüft sämtliche Grenzen vor Speicherallokation. `render(...)` transformiert jeden Vertex mit vier vorberechneten Bone-Matrizen, berechnet die Flächennormale aus den drei deformierten Punkten und verwendet nur wiederverwendete Scratch-Vektoren.

- [ ] **Step 4: Vertrag grün ausführen und Java kompilieren**

Run: `python -m pytest tools/tests/test_weighted_rig_integration.py -q`

Run: `.\gradlew.bat compileJava`

Expected: pytest PASS und `BUILD SUCCESSFUL`.

- [ ] **Step 5: Commit erstellen**

```powershell
git add src/main/java/com/Momik/usless_mobs/client/ExactWeightedMobMesh.java tools/tests/test_weighted_rig_integration.py
git commit -m "feat: load exact weighted mob meshes"
```

### Task 5: Getrennte Husk- und Ozelot-Bone-Posen berechnen

**Files:**
- Create: `src/main/java/com/Momik/usless_mobs/client/ExactWeightedRigPose.java`
- Modify: `tools/tests/test_weighted_rig_integration.py`

- [ ] **Step 1: Pose-Vertrag schreiben**

```python
def test_weighted_pose_has_independent_husk_limbs_ocelot_legs_and_ears():
    source = JAVA_ROOT.joinpath("ExactWeightedRigPose.java").read_text()
    for name in (
        "HUSK_UPPER_ARM_LEFT", "HUSK_UPPER_ARM_RIGHT",
        "HUSK_THIGH_LEFT", "HUSK_THIGH_RIGHT",
        "OCELOT_FRONT_UPPER_LEFT", "OCELOT_FRONT_UPPER_RIGHT",
        "OCELOT_HIND_THIGH_LEFT", "OCELOT_HIND_THIGH_RIGHT",
        "OCELOT_EAR_LEFT", "OCELOT_EAR_RIGHT",
    ):
        assert name in source
    assert "void updateRootedHusk(" in source
    assert "void updateOcelot(" in source
    assert "void applyTo(PoseStack poseStack, int boneIndex)" in source
```

- [ ] **Step 2: Test rot ausführen**

Run: `python -m pytest tools/tests/test_weighted_rig_integration.py -q`

Expected: fehlende Poseklasse.

- [ ] **Step 3: Hierarchische Pose ohne Frame-Allokationen implementieren**

```java
final class ExactWeightedRigPose {
    private static final int MAX_BONES = 64;
    private final Matrix4f[] local = new Matrix4f[MAX_BONES];
    private final Matrix4f[] world = new Matrix4f[MAX_BONES];
    private final Matrix3f[] normals = new Matrix3f[MAX_BONES];

    void updateRootedHusk(float limbSwing, float amount, float age,
                          float headYaw, float headPitch, boolean attacking,
                          HumanoidArm mainArm) {
        resetLocalTransforms();
        float phase = limbSwing * 0.6662F;
        setHumanoidLeg(HUSK_THIGH_LEFT, HUSK_SHIN_LEFT, HUSK_FOOT_LEFT,
                Mth.cos(phase) * amount, age);
        setHumanoidLeg(HUSK_THIGH_RIGHT, HUSK_SHIN_RIGHT, HUSK_FOOT_RIGHT,
                Mth.cos(phase + Mth.PI) * amount, age);
        setHuskArm(HUSK_UPPER_ARM_LEFT, HUSK_LOWER_ARM_LEFT, HUSK_HAND_LEFT,
                Mth.cos(phase + Mth.PI) * amount, attacking && mainArm == HumanoidArm.LEFT);
        setHuskArm(HUSK_UPPER_ARM_RIGHT, HUSK_LOWER_ARM_RIGHT, HUSK_HAND_RIGHT,
                Mth.cos(phase) * amount, attacking && mainArm == HumanoidArm.RIGHT);
        rotateHead(HUSK_HEAD, headYaw, headPitch);
        buildWorldMatrices(HUSK_PARENTS);
    }

    void updateOcelot(float limbSwing, float amount, float age,
                      float headYaw, float headPitch, boolean sprinting,
                      boolean airborne, byte attackState, float attackProgress) {
        resetLocalTransforms();
        float phase = limbSwing * (sprinting ? 1.05F : 0.72F);
        setOcelotLeg(OCELOT_FRONT_UPPER_LEFT, OCELOT_FRONT_LOWER_LEFT,
                OCELOT_FRONT_PAW_LEFT, Mth.cos(phase), amount, airborne);
        setOcelotLeg(OCELOT_HIND_THIGH_RIGHT, OCELOT_HIND_SHIN_RIGHT,
                OCELOT_HIND_PAW_RIGHT, Mth.cos(phase), amount, airborne);
        setOcelotLeg(OCELOT_FRONT_UPPER_RIGHT, OCELOT_FRONT_LOWER_RIGHT,
                OCELOT_FRONT_PAW_RIGHT, Mth.cos(phase + Mth.PI), amount, airborne);
        setOcelotLeg(OCELOT_HIND_THIGH_LEFT, OCELOT_HIND_SHIN_LEFT,
                OCELOT_HIND_PAW_LEFT, Mth.cos(phase + Mth.PI), amount, airborne);
        setOcelotAttack(attackState, attackProgress);
        setOcelotEars(age, attackState, attackProgress);
        setOcelotTail(age, amount, sprinting);
        rotateHead(OCELOT_HEAD, headYaw, headPitch);
        buildWorldMatrices(OCELOT_PARENTS);
    }

    private void resetLocalTransforms() {
        for (Matrix4f matrix : this.local) matrix.identity();
    }

    private void setHumanoidLeg(int thigh, int shin, int foot, float phase, float age) {
        float knee = Math.max(0.0F, -phase) * 0.45F;
        this.local[thigh].rotateX(phase * 0.88F);
        this.local[shin].rotateX(knee);
        this.local[foot].rotateX(-phase * 0.22F - knee * 0.65F);
    }

    private void setHuskArm(int upper, int lower, int hand, float phase, boolean attacking) {
        float upperAngle = attacking ? -1.25F : phase * 0.82F;
        float elbowAngle = attacking ? -0.65F : Math.max(0.0F, -phase) * 0.25F;
        this.local[upper].rotateX(upperAngle);
        this.local[lower].rotateX(elbowAngle);
        this.local[hand].rotateX(attacking ? -0.18F : -elbowAngle * 0.35F);
    }

    private void setOcelotLeg(int upper, int lower, int paw,
                              float phase, float amount, boolean airborne) {
        float step = phase * amount;
        float lift = airborne ? 0.35F : Math.max(0.0F, step);
        this.local[upper].rotateX(step * 0.72F);
        this.local[lower].rotateX(lift * 0.58F - step * 0.16F);
        this.local[paw].rotateX(-lift * 0.42F - step * 0.12F);
    }

    private void setOcelotAttack(byte state, float progress) {
        float contact = Mth.sin(Mth.clamp(progress, 0.0F, 1.0F) * Mth.PI);
        if (state == LivingOcelotEntity.ATTACK_POUNCE_BITE) {
            this.local[OCELOT_JAW].rotateX(contact * 0.42F);
            this.local[OCELOT_SPINE_MID].rotateX(-contact * 0.18F);
        } else if (state == LivingOcelotEntity.ATTACK_REAR_SCRATCH) {
            this.local[OCELOT_CHEST].rotateX(-contact * 0.68F);
            this.local[OCELOT_FRONT_UPPER_LEFT].rotateX(-contact * 0.92F);
            this.local[OCELOT_FRONT_UPPER_RIGHT].rotateX(-contact * 0.76F);
        }
    }

    private void setOcelotEars(float age, byte state, float progress) {
        float fold = state == LivingOcelotEntity.ATTACK_NONE ? 0.0F
                : Mth.sin(Mth.clamp(progress, 0.0F, 1.0F) * Mth.PI) * 0.38F;
        this.local[OCELOT_EAR_LEFT].rotateZ(Mth.sin(age * 0.11F) * 0.045F + fold);
        this.local[OCELOT_EAR_RIGHT].rotateZ(Mth.sin(age * 0.11F + 1.7F) * -0.045F - fold);
    }

    private void setOcelotTail(float age, float amount, boolean sprinting) {
        float sway = Mth.sin(age * (sprinting ? 0.22F : 0.12F)) * (0.16F + amount * 0.12F);
        this.local[OCELOT_TAIL_BASE].rotateY(sway);
        this.local[OCELOT_TAIL_MID].rotateY(sway * 0.72F);
        this.local[OCELOT_TAIL_TIP].rotateY(sway * 0.48F);
    }

    private void rotateHead(int head, float yaw, float pitch) {
        this.local[head]
                .rotateY(Mth.clamp(yaw * Mth.DEG_TO_RAD, -0.55F, 0.55F))
                .rotateX(Mth.clamp(pitch * Mth.DEG_TO_RAD, -0.42F, 0.42F));
    }

    private void buildWorldMatrices(int[] parents) {
        for (int bone = 0; bone < parents.length; bone++) {
            int parent = parents[bone];
            if (parent < 0) this.world[bone].set(this.local[bone]);
            else this.world[bone].set(this.world[parent]).mul(this.local[bone]);
            this.normals[bone].set(this.world[bone]);
        }
    }
}
```

Die Matrizen werden einmal im Konstruktor angelegt und danach überschrieben. Linke und rechte Seite verwenden verschiedene Bone-Indizes. Standphasen halten die jeweilige Pfote auf Bodenhöhe; nur die Schwungphase besitzt positiven Lift. Die Ohren erhalten leicht phasenversetztes Zucken und legen sich während `POUNCE_BITE` und `REAR_SCRATCH` zurück.

- [ ] **Step 4: Pose-Verträge und Kompilierung grün ausführen**

Run: `python -m pytest tools/tests/test_weighted_rig_integration.py -q`

Run: `.\gradlew.bat compileJava`

Expected: pytest PASS und `BUILD SUCCESSFUL`.

- [ ] **Step 5: Commit erstellen**

```powershell
git add src/main/java/com/Momik/usless_mobs/client/ExactWeightedRigPose.java tools/tests/test_weighted_rig_integration.py
git commit -m "feat: animate independent husk and ocelot bones"
```

### Task 6: Gewichteten Renderer und rechten Handanker integrieren

**Files:**
- Modify: `src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java`
- Modify: `src/main/java/com/Momik/usless_mobs/client/ExactHeldItemLayer.java`
- Modify: `tools/tests/test_weighted_rig_integration.py`

- [ ] **Step 1: Integrationsvertrag schreiben**

```python
def test_only_husk_and_ocelot_use_weighted_runtime_and_husk_item_uses_hand_matrix():
    layer = JAVA_ROOT.joinpath("ExactMobMeshLayer.java").read_text()
    held = JAVA_ROOT.joinpath("ExactHeldItemLayer.java").read_text()
    assert "ExactWeightedMobMesh weightedMesh" in layer
    assert "case ROOTED_HUSK, OCELOT -> true" in layer
    assert "this.weightedMesh.render(" in layer
    assert "weightedPose.applyHeldItem(poseStack, handBone)" in held
    assert "HUSK_HAND_RIGHT" in held
    assert "HUSK_HAND_LEFT" in held
```

- [ ] **Step 2: Test rot ausführen**

Run: `python -m pytest tools/tests/test_weighted_rig_integration.py -q`

Expected: gewichtete Felder und Handmatrix fehlen.

- [ ] **Step 3: Layer mit sicherem Ressourcenwechsel ergänzen**

Beim Resource-Reload lädt `ExactMobMeshLayer` für `ROOTED_HUSK` und `OCELOT` die `.skinmesh`-Datei und prüft die exakte Bone-Menge. Alle anderen Varianten behalten `ExactMobMesh`. Ein ungültiges gewichtetes Produktionsasset bricht den Reload mit einer klaren Ressourcennachricht ab; es wird nicht still auf eine falsche Pose gewechselt.

- [ ] **Step 4: Held Item an dieselbe Handmatrix binden**

`ExactHeldItemLayer` ruft nach derselben LOD- und Pose-Aktualisierung `applyHeldItem` für `hand_right` oder `hand_left` auf. Danach folgen nur Minecraft-Item-Ausrichtung und Skalierung. Die Axt erhält keine eigene Armformel und kann deshalb nicht aus der Hand driften.

- [ ] **Step 5: Tests und Kompilierung ausführen**

Run: `python -m pytest tools/tests/test_weighted_rig_integration.py tools/tests/test_hybrid_rig_contract.py -q`

Run: `.\gradlew.bat compileJava`

Expected: beide pytest-Dateien PASS und `BUILD SUCCESSFUL`.

- [ ] **Step 6: Commit erstellen**

```powershell
git add src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java src/main/java/com/Momik/usless_mobs/client/ExactHeldItemLayer.java tools/tests/test_weighted_rig_integration.py
git commit -m "feat: render weighted husk and ocelot rigs"
```

### Task 7: Ozelot-Biss, Sprung und Kratzangriff synchronisieren

**Files:**
- Modify: `src/main/java/com/Momik/usless_mobs/entity/LivingOcelotEntity.java`
- Modify: `src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java`
- Modify: `tools/tests/test_weighted_rig_integration.py`

- [ ] **Step 1: Angriffsvertrag schreiben**

```python
def test_ocelot_attack_state_is_synced_and_damage_matches_contact_frame():
    entity = ENTITY_ROOT.joinpath("LivingOcelotEntity.java").read_text()
    assert "ATTACK_NONE" in entity
    assert "ATTACK_POUNCE_BITE" in entity
    assert "ATTACK_REAR_SCRATCH" in entity
    assert "SynchedEntityData.defineId" in entity
    assert "getAttackProgress(float partialTick)" in entity
    assert "if (this.attackTick == 8)" in entity
    assert "if (this.attackTick == 11)" in entity
```

- [ ] **Step 2: Test rot ausführen**

Run: `python -m pytest tools/tests/test_weighted_rig_integration.py -q`

Expected: synchronisierte Angriffsbezeichner fehlen.

- [ ] **Step 3: Status und kontaktgenauen Schaden implementieren**

```java
public static final byte ATTACK_NONE = 0;
public static final byte ATTACK_POUNCE_BITE = 1;
public static final byte ATTACK_REAR_SCRATCH = 2;

public byte getAttackState() { return this.entityData.get(DATA_ATTACK_STATE); }
public float getAttackProgress(float partialTick) {
    return Mth.clamp((this.attackTick + partialTick) / (float) this.attackDuration, 0.0F, 1.0F);
}
```

Kurze Distanz und Bodenkontakt wählen den Biss; mittlere Distanz wählt den Sprung; ein seitlich nahes Ziel kann den Hinterbeinstand mit zwei zeitversetzten Vorderpfoten-Hieben auslösen. Schaden entsteht beim sichtbaren Kontaktframe und nur einmal pro Trefferfenster. Der Client liest nur synchronisierten Status und Fortschritt.

- [ ] **Step 4: Tests und Kompilierung grün ausführen**

Run: `python -m pytest tools/tests/test_weighted_rig_integration.py -q`

Run: `.\gradlew.bat compileJava`

Expected: pytest PASS und `BUILD SUCCESSFUL`.

- [ ] **Step 5: Commit erstellen**

```powershell
git add src/main/java/com/Momik/usless_mobs/entity/LivingOcelotEntity.java src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java tools/tests/test_weighted_rig_integration.py
git commit -m "feat: add synchronized ocelot combat poses"
```

### Task 8: Gewichtete Assets erzeugen und mechanisch prüfen

**Files:**
- Create: `Modelle/Exports/rooted_husk_v1/blockbench/rooted_husk Weighted Rig QA.bbmodel`
- Create: `Modelle/Exports/ocelot_v1/blockbench/ocelot Weighted Rig QA.bbmodel`
- Create: `Modelle/Exports/rooted_husk_v1/review/rooted_husk_weighted.report.json`
- Create: `Modelle/Exports/ocelot_v1/review/ocelot_weighted.report.json`
- Create: `src/main/resources/assets/usless_mobs/meshes/entity/custom3d/weighted/rooted_husk.skinmesh`
- Create: `src/main/resources/assets/usless_mobs/meshes/entity/custom3d/weighted/ocelot.skinmesh`

- [ ] **Step 1: Kandidaten ausserhalb des Produktionspfads erzeugen**

Run: `python tools/mob_tripo/weighted_runtime.py rooted_husk --output Modelle/Exports/rooted_husk_v1/review/rooted_husk.skinmesh --report Modelle/Exports/rooted_husk_v1/review/rooted_husk_weighted.report.json`

Run: `python tools/mob_tripo/weighted_runtime.py ocelot --output Modelle/Exports/ocelot_v1/review/ocelot.skinmesh --report Modelle/Exports/ocelot_v1/review/ocelot_weighted.report.json`

Expected: Husk `95854` und Ozelot `101058` Dreiecke; `discarded_triangles: 0`; Gewichtsummenfehler `0`; Quell- und UV-Hash vorhanden.

- [ ] **Step 2: Blockbench-QA-Dateien erzeugen**

Run: `python tools/mob_tripo/weighted_runtime_to_bbmodel.py rooted_husk Modelle/Exports/rooted_husk_v1/blockbench/rooted_husk\ Weighted\ Rig\ QA.bbmodel`

Run: `python tools/mob_tripo/weighted_runtime_to_bbmodel.py ocelot Modelle/Exports/ocelot_v1/blockbench/ocelot\ Weighted\ Rig\ QA.bbmodel`

Expected: vollständige Outliner-Hierarchie, unveränderte Textur, alle Pivots innerhalb der anatomischen Gelenke.

- [ ] **Step 3: Blockbench vor jeder Animation prüfen**

Rooted Husk: Kopf ohne Nacken-/Brustbesitz; zwei getrennte Arme, Hände und Beine; rechte Hand enthält `axe_anchor`. Ozelot: zwei getrennte Ohren; vier getrennte Beine; jede Pfote geschlossen; Kiefer und drei Schwanzsegmente separat. Vorder-, Seiten-, Rück-, Top- und Perspektivansicht werden gespeichert.

- [ ] **Step 4: Naht- und Gewichtsprüfung ausführen**

Run: `python -m pytest tools/mob_tripo/tests/test_weighted_runtime.py tools/tests/test_weighted_rig_integration.py -q`

Expected: alle Tests PASS; keine fremden Seitengewichte und keine unterschiedlichen Gewichtsvektoren an lagegleichen Vertices.

- [ ] **Step 5: Geprüfte Kandidaten atomar in den Produktionspfad kopieren**

Die beiden Kandidaten werden erst nach bestandener Blockbench-Prüfung über temporäre Dateien und `Path.replace()` als `weighted/rooted_husk.skinmesh` und `weighted/ocelot.skinmesh` veröffentlicht. Die bisherigen `.mesh`-Dateien werden weder gelöscht noch überschrieben.

- [ ] **Step 6: Commit erstellen**

```powershell
git add Modelle/Exports/rooted_husk_v1/blockbench Modelle/Exports/ocelot_v1/blockbench Modelle/Exports/rooted_husk_v1/review/rooted_husk_weighted.report.json Modelle/Exports/ocelot_v1/review/ocelot_weighted.report.json src/main/resources/assets/usless_mobs/meshes/entity/custom3d/weighted
git commit -m "assets: add verified weighted husk and ocelot rigs"
```

### Task 9: Vollprüfung im Build und im echten Minecraft-Client

**Files:**
- Modify: `docs/UMR_ACTIVE_PROJECT_STATE.md`

- [ ] **Step 1: Projektwahrheit und fokussierte Tests ausführen**

Run: `python tools/verify_umr_project_truth.py`

Run: `python -m pytest tools/mob_tripo/tests/test_weighted_runtime.py tools/tests/test_weighted_rig_integration.py tools/tests/test_hybrid_rig_contract.py tools/tests/test_exact_mesh_alignment.py -q`

Expected: `UMR_PROJECT_TRUTH_PASS` und alle Tests PASS.

- [ ] **Step 2: Vollständigen Build ausführen**

Run: `.\gradlew.bat clean build`

Expected: `BUILD SUCCESSFUL`.

- [ ] **Step 3: Client mit der gebauten Mod starten**

Run: `Start-Process -FilePath '.\gradlew.bat' -ArgumentList 'runClient' -WorkingDirectory '.' -WindowStyle Hidden`

Im Client mit `F3+B` Rooted Husk und Living Ocelot auf ebener Fläche spawnen. Geprüft werden Vorderseite, Grösse, Bodenhöhe, horizontale Hitbox, Blickbewegung, Idle, mindestens zwei vollständige Laufzyklen, beide Ozelot-Angriffe, Husk-Axthieb, Hurt und Death.

- [ ] **Step 4: Sichtbare Freigabekriterien abhaken**

Rooted Husk: Kopf bewegt sich ohne Nacken/Brust; Arme, Hände und Beine bleiben geschlossen; Axt bleibt in der rechten Hand. Ozelot: beide Ohren bewegen sich unabhängig; vier Beine wechseln diagonal; jede Pfote bleibt geschlossen und am Boden; Biss und Kratzschlag treffen im sichtbaren Kontaktframe; kein Rückwärtslauf und keine schwebenden Teile.

- [ ] **Step 5: Aktiven Projektstatus mit Belegen aktualisieren**

`docs/UMR_ACTIVE_PROJECT_STATE.md` erhält Quellhash, Skeletonhash, Gewichthash, Dreiecksanzahl, Textureigenschaften, Testkommando, Buildresultat sowie die tatsächlich geprüften Clientansichten. Nicht sichtbar geprüfte Punkte werden ausdrücklich als offen markiert.

- [ ] **Step 6: Abschlusscommit erstellen**

```powershell
git add docs/UMR_ACTIVE_PROJECT_STATE.md
git commit -m "docs: record weighted rig verification"
```
